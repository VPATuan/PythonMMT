import base64
import io
from pathlib import Path

import cv2
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from backend import main


@pytest.fixture(scope="module")
def client():
    with TestClient(main.app) as api:
        yield api


def test_health_and_openapi(client):
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/docs").status_code == 200
    assert "/api/detect/video" in client.get("/openapi.json").json()["paths"]


def test_valid_image(client):
    image = io.BytesIO()
    Image.new("RGB", (64, 64), "white").save(image, "PNG")
    response = client.post("/api/detect/image", files={"file": ("test.png", image.getvalue(), "image/png")},
                           data={"confidence": "0.4"})
    assert response.status_code == 200
    result = response.json()
    assert result["count"] == len(result["detections"])
    assert base64.b64decode(result["image"]["base64"]).startswith(b"\xff\xd8")


def test_fake_jpeg(client, monkeypatch):
    def unavailable_optional_decoder(*args, **kwargs):
        raise ModuleNotFoundError("Optional HEIF decoder unavailable", name="pi_heif")

    monkeypatch.setattr(Image, "open", unavailable_optional_decoder)
    response = client.post("/api/detect/image", files={"file": ("fake.jpg", b"text", "image/jpeg")})
    assert response.status_code == 415
    assert client.get("/health").status_code == 200


def test_upload_limit(client, monkeypatch):
    monkeypatch.setattr(main, "MAX_UPLOAD", 128)
    response = client.post("/api/detect/image", files={"file": ("large.jpg", bytes(129), "image/jpeg")})
    assert response.status_code == 413


def test_invalid_confidence(client):
    response = client.post("/api/detect/image", files={"file": ("test.jpg", b"test")},
                           data={"confidence": "1.1"})
    assert response.status_code == 422


def test_real_video(client, tmp_path):
    photo = Path("results/20233703_test.jpg")
    if not photo.is_file():
        pytest.skip("Download the Ultralytics sample photo to results/20233703_test.jpg")
    frame = cv2.resize(cv2.imread(str(photo)), (384, 512))
    path = tmp_path / "input.mp4"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 4, (384, 512))
    assert writer.isOpened()
    try:
        for _ in range(4):
            writer.write(frame)
    finally:
        writer.release()
    with path.open("rb") as file:
        response = client.post("/api/detect/video", files={"file": ("test.mp4", file, "video/mp4")})
    assert response.status_code == 200
    result = response.json()
    assert result["frames"] == 4
    assert result["count"] > 0
    path = tmp_path / "output.mp4"
    path.write_bytes(base64.b64decode(result["video"]["base64"]))
    capture = cv2.VideoCapture(str(path))
    try:
        assert sum(capture.grab() for _ in range(5)) == 4
    finally:
        capture.release()

