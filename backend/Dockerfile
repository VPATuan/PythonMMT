# syntax=docker/dockerfile:1
FROM python:3.11-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app \
    YOLO_MODEL=/opt/models/yolo11n.pt \
    YOLO_CONFIG_DIR=/home/yolo/.config \
    YOLO_AUTOINSTALL=False \
    PORT=8000 \
    UVICORN_HOST=0.0.0.0

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 libgomp1 iproute2 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 --shell /usr/sbin/nologin yolo

COPY backend/requirements.txt /app/requirements.txt
RUN --mount=type=cache,target=/root/.cache/pip \
    python -m pip install -r /app/requirements.txt

ADD --checksum=sha256:0ebbc80d4a7680d14987a577cd21342b65ecfd94632bd9a8da63ae6417644ee1 \
    --chmod=0444 https://huggingface.co/Ultralytics/YOLO11/resolve/main/yolo11n.pt /opt/models/yolo11n.pt
RUN chmod 0755 /opt/models
COPY backend/main.py /app/backend/main.py

USER yolo
WORKDIR /home/yolo
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=8s --start-period=60s --retries=3 \
    CMD ["python", "-S", "-c", "import os; from http.client import HTTPConnection; conn = HTTPConnection('127.0.0.1', int(os.environ['PORT']), timeout=3); conn.request('GET', '/health'); raise SystemExit(conn.getresponse().status != 200)"]

CMD ["sh", "-c", "exec python -m uvicorn backend.main:app --host \"$UVICORN_HOST\" --port \"$PORT\""]

