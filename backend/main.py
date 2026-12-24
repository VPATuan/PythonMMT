import base64
import io
import math
import os
import subprocess
import tempfile
import threading
from collections import Counter
from contextlib import asynccontextmanager
from pathlib import Path
from time import perf_counter
from typing import Annotated

import cv2
import imageio_ffmpeg
import numpy as np
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, UnidentifiedImageError
from PIL.Image import open as open_image
from starlette.responses import JSONResponse

MAX_UPLOAD = int(os.getenv("MAX_UPLOAD_BYTES", 8 * 1024 * 1024))
MAX_OUTPUT = int(os.getenv("MAX_OUTPUT_BYTES", 12 * 1024 * 1024))
MAX_SECONDS = float(os.getenv("MAX_VIDEO_SECONDS", 5))
MAX_VIDEO_PIXELS = int(os.getenv("MAX_VIDEO_PIXELS", 1280 * 720))
MAX_IMAGE_PIXELS = int(os.getenv("MAX_IMAGE_PIXELS", 4000000))
MAX_FRAMES = int(os.getenv("MAX_VIDEO_FRAMES", 150))
DEFAULT_CONF = float(os.getenv("DEFAULT_CONFIDENCE", 0.25))
MODEL_PATH = os.getenv("YOLO_MODEL", "yolo11n.pt")
ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
Confidence = Annotated[float, Form(ge=0, le=1)]
IMAGE_TYPES = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG"}


class UploadLimit:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "POST" or not scope["path"].startswith("/api/detect/"):
            await self.app(scope, receive, send)
            return
        limit = MAX_UPLOAD + 65536
        headers = dict(scope["headers"])
        length = headers.get(b"content-length")
        if length and length.isdigit() and int(length) > limit:
            await JSONResponse({"detail": "Request vượt giới hạn upload."}, 413)(scope, receive, send)
            return
        seen = 0

        async def limited_receive():
            nonlocal seen
            message = await receive()
            seen += len(message.get("body", b""))
            if seen > limit:
                raise HTTPException(413, "Request vượt giới hạn upload.")
            return message

        await self.app(scope, limited_receive, send)


@asynccontextmanager
async def lifespan(app):
    os.environ.setdefault("YOLO_AUTOINSTALL", "False")
    os.environ.setdefault("YOLO_CONFIG_DIR", str(Path(".runtime").resolve()))
    import torch
    from ultralytics import YOLO

    torch.set_num_threads(int(os.getenv("YOLO_CPU_THREADS", 2)))
    app.state.model = YOLO(MODEL_PATH)
    yield


app = FastAPI(title="YOLO Web Detection", lifespan=lifespan)
app.add_middleware(UploadLimit)
if ORIGIN and "*" not in ORIGIN:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[ORIGIN],
        allow_methods=["GET", "POST"],
    )


@app.get("/health")
def health():
    return {"status": "ok"}


def file_bytes(file, allowed):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in allowed:
        raise HTTPException(415, "Phần mở rộng tệp không được hỗ trợ.")
    data = file.file.read(MAX_UPLOAD + 1)
    if len(data) > MAX_UPLOAD:
        raise HTTPException(413, "Tệp vượt giới hạn kích thước.")
    if not data:
        raise HTTPException(400, "Tệp rỗng.")
    return data, suffix


def detect(frame, confidence):
    result = app.state.model.predict(
        frame, conf=confidence, device="cpu", imgsz=640, verbose=False, max_det=100
    )[0]
    detections = [
        {"class_id": int(cls), "label": result.names[int(cls)],
         "confidence": score, "bbox_xyxy": coords}
        for cls, score, coords in zip(
            result.boxes.cls.tolist(), result.boxes.conf.tolist(), result.boxes.xyxy.tolist()
        )
    ]
    return result.plot(), detections


def media(data, mime):
    if len(data) > MAX_OUTPUT:
        raise HTTPException(413, "Tệp kết quả vượt giới hạn kích thước.")
    return {"mime_type": mime, "base64": base64.b64encode(data).decode("ascii")}


inference_slot = threading.Lock()


def run_inference(operation, *args):
    if not inference_slot.acquire(blocking=False):
        raise HTTPException(503, "Dịch vụ đang xử lý một tệp khác.")
    try:
        start = perf_counter()
        result = operation(*args)
        return {**result, "processing_ms": round((perf_counter() - start) * 1000, 2)}
    except HTTPException:
        raise
    except Exception as exc:
        import logging

        logging.getLogger("uvicorn.error").exception("Detection failed")
        raise HTTPException(500, "Không thể xử lý yêu cầu nhận diện.") from exc
    finally:
        inference_slot.release()


def process_image(file, confidence):
    data, suffix = file_bytes(file, IMAGE_TYPES)
    try:
        # Ultralytics patches Image.open at startup to try optional HEIF decoders.
        with open_image(io.BytesIO(data)) as image:
            if image.format != IMAGE_TYPES[suffix]:
                raise HTTPException(415, "Nội dung ảnh không khớp phần mở rộng.")
            if image.width * image.height > MAX_IMAGE_PIXELS:
                raise HTTPException(413, "Ảnh vượt giới hạn số pixel.")
            frame = cv2.cvtColor(np.asarray(image.convert("RGB")), cv2.COLOR_RGB2BGR)
    except Image.DecompressionBombError as exc:
        raise HTTPException(413, "Ảnh vượt giới hạn số pixel.") from exc
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise HTTPException(415, "Nội dung không phải ảnh hợp lệ.") from exc
    annotated, detections = detect(frame, confidence)
    ok, encoded = cv2.imencode(".jpg", annotated)
    if not ok:
        raise RuntimeError("JPEG encoding failed")
    return {"detections": detections, "count": len(detections),
            "counts": Counter(item["label"] for item in detections),
            "image": media(encoded.tobytes(), "image/jpeg")}


@app.post("/api/detect/image")
def image(file: Annotated[UploadFile, File()], confidence: Confidence = DEFAULT_CONF):
    return run_inference(process_image, file, confidence)


def process_video(file, confidence):
    data, _ = file_bytes(file, {".mp4"})
    if len(data) < 16 or data[4:8] != b"ftyp":
        raise HTTPException(415, "Nội dung không phải MP4 hợp lệ.")

    with tempfile.TemporaryDirectory(prefix="yolo-") as directory:
        source = Path(directory) / "input.mp4"
        output = Path(directory) / "output.mp4"
        source.write_bytes(data)
        del data
        capture = cv2.VideoCapture(str(source))
        writer = None
        frames = 0
        counts = Counter()
        try:
            if not capture.isOpened():
                raise HTTPException(415, "Không mở được video MP4.")
            fps = capture.get(cv2.CAP_PROP_FPS)
            total = capture.get(cv2.CAP_PROP_FRAME_COUNT)
            width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
            if not math.isfinite(fps) or not math.isfinite(total) or fps <= 0 or total <= 0 or min(width, height) <= 0:
                raise HTTPException(400, "Thông tin khung hình của video không hợp lệ.")
            if total / fps > MAX_SECONDS or total > MAX_FRAMES or width * height > MAX_VIDEO_PIXELS:
                raise HTTPException(413, "Video vượt giới hạn thời lượng, khung hình hoặc độ phân giải.")
            writer = cv2.VideoWriter(str(output), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
            if not writer.isOpened():
                raise RuntimeError("MP4 encoder unavailable")
            while True:
                ok, frame = capture.read()
                if not ok:
                    break
                frames += 1
                if frames > MAX_FRAMES or frames / fps > MAX_SECONDS:
                    raise HTTPException(413, "Video vượt giới hạn thời lượng hoặc số khung.")
                if frame.shape[:2] != (height, width):
                    raise HTTPException(400, "Kích thước khung hình thay đổi trong video.")
                annotated, detections = detect(frame, confidence)
                writer.write(annotated)
                counts.update(item["label"] for item in detections)
                if output.stat().st_size > MAX_OUTPUT:
                    raise HTTPException(413, "Video kết quả vượt giới hạn kích thước.")
            if frames != int(total):
                raise HTTPException(400, "Không giải mã đủ khung hình của video.")
        finally:
            capture.release()
            if writer is not None:
                writer.release()

        browser_output = Path(directory) / "browser.mp4"
        subprocess.run(
            [imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-loglevel", "error",
             "-filter_threads", "1", "-i", str(output), "-an", "-c:v", "libx264",
             "-threads", "1", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", str(browser_output)],
            check=True, capture_output=True, timeout=60,
        )
        with browser_output.open("rb") as result:
            video = media(result.read(MAX_OUTPUT + 1), "video/mp4")
        return {"frames": frames, "fps": fps, "duration_seconds": frames / fps,
                "counts": counts, "count": sum(counts.values()), "video": video}


@app.post("/api/detect/video")
def video(file: Annotated[UploadFile, File()], confidence: Confidence = DEFAULT_CONF):
    return run_inference(process_video, file, confidence)

