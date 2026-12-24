# Mini Project YOLO Web Detection

**Sinh viên:** Vũ Phú Anh Tuấn · **MSSV:** 20233703 · **Nghiệm thu:** Local, Docker và hai URL Cloud đã được kiểm thử. Các mục còn mở được ghi trong [bảng nghiệm thu](docs/FINAL_REVIEW.md).

Ứng dụng nhận ảnh hoặc video qua HTTP, chạy YOLO11n đã huấn luyện sẵn trên CPU và trả kết quả có khung bao. Tôi dùng Codex để hỗ trợ viết và rà soát Python/React/Docker, chạy kiểm thử, đọc log và PCAPNG, soạn tài liệu và chuẩn bị vấn đáp. Trạng thái nghiệm thu dựa trên log và capture đã ghi. Đề bài gốc nằm tại [docs/requirements.pdf.pdf](docs/requirements.pdf.pdf).

## Chạy Local bằng PowerShell

Nếu mới clone, cài Python 3.11 và Node.js 24. Tạo môi trường một lần bằng `py -3.11 -m venv .venv` hoặc tạo virtualenv Python 3.11 từ PyCharm. Tạo thư mục `.runtime` rồi đặt trọng số YOLO11n theo bước dưới. Khi đã có venv và thư viện, có thể bỏ qua bước cài lại.

**Terminal 1 tại thư mục dự án**

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
$env:YOLO_MODEL = '.runtime/yolo11n.pt'
$env:FRONTEND_ORIGIN = 'http://localhost:5173'
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Đặt trọng số [YOLO11n chính thức](https://huggingface.co/Ultralytics/YOLO11/resolve/main/yolo11n.pt) tại `.runtime/yolo11n.pt`. Từ PyCharm, chọn interpreter `.venv\Scripts\python.exe` và chạy module `uvicorn` với tham số tương tự. Mỗi tiến trình Uvicorn nạp một mô hình. Giữ một worker để tiết kiệm RAM.

**Terminal 2 tại thư mục dự án**

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

Mở [website Local](http://localhost:5173). Chọn chế độ Ảnh hoặc Video, chọn tệp, đặt ngưỡng tin cậy rồi bấm **Bắt đầu nhận diện**. Ảnh có bảng độ tin cậy và tọa độ theo từng phát hiện. Video có số khung, FPS, thời lượng và thống kê theo lớp. Cả hai chế độ có bản xem trước và nút tải kết quả.

## Cấu hình URL API

| Môi trường | Lệnh hoặc thiết lập |
|---|---|
| Local | `npm.cmd run dev` dùng `http://localhost:8000`. Muốn thử bản build cục bộ, chạy `npm.cmd run build -- --mode local-web` rồi `npm.cmd run preview`. |
| Docker | `npm.cmd run build` dùng URL tương đối `/api/…` mặc định. Ở giai đoạn Docker, nginx sẽ chuyển tiếp đường dẫn này tới Backend. |
| Cloud | Đặt `VITE_API_URL` thành URL HTTPS của Backend trước khi chạy `npm.cmd run build`. Đặt `FRONTEND_ORIGIN` của Backend thành origin HTTPS chính xác của Frontend. |

`VITE_API_URL` được nhúng vào JavaScript lúc build. Thông tin bí mật phải nằm ngoài các biến `VITE_*`. Dev và preview dùng đúng cổng 5173. Local CORS khớp hostname `localhost`.

## Chạy bằng Docker Compose

Cần Docker Engine Linux và Docker Compose v2 đang chạy. Kiểm tra bằng `docker info` và `docker compose version`. Nếu dùng Docker Desktop trên Windows, chọn Linux containers. Nếu dùng Engine cài trong WSL2, chạy các lệnh từ distro đang kết nối tới Engine đó.

Tại thư mục dự án:

```powershell
docker compose up --build
```

Mở [website Docker](http://localhost:8080). Lần build đầu tải image nền, thư viện Python, npm và trọng số YOLO11n. Backend nạp trọng số đã được đóng gói và kiểm tra SHA-256 khi build. Compose chỉ mở **8080 → 80** cho Nginx, còn Backend lắng nghe **0.0.0.0:8000** trong mạng `yolo-web_app`. Trình duyệt gọi `/api/…` trên cùng origin 8080. Nginx phân giải tên service `backend` qua Docker DNS và chuyển tiếp đường dẫn nguyên vẹn.

```powershell
docker compose config
docker compose build
docker compose up --build -d --wait
docker compose ps
docker compose logs -f backend frontend
docker compose stop
docker compose start
docker compose down
```

`stop` giữ lại container để có thể `start`. `down` xóa container và bridge của dự án. Các image và cache build được giữ cho lần chạy tiếp theo. Backend chạy bằng user UID 10001. Health check Backend gọi `/health` từ trong container, còn health check Frontend gọi trang chủ Nginx. Cả hai service dùng chính sách restart `unless-stopped`. Tệp trung gian nằm trong thư mục tạm và được dọn sau khi xử lý.

### Biến môi trường Docker

Compose có mặc định sẵn. Khi cần đổi, tạo `.env` từ [.env.example](.env.example) và chạy lại `docker compose up -d`. `YOLO_MODEL` mặc định là đường dẫn trọng số trong image. Các biến `MAX_*`, `DEFAULT_CONFIDENCE` và `YOLO_CPU_THREADS` điều chỉnh giới hạn Backend. Frontend hiện giới hạn mặc định của bài và gửi confidence do người dùng chọn. Backend dùng `DEFAULT_CONFIDENCE` khi client bỏ qua trường form này.

Ở mức mặc định Nginx nhận body tối đa 9 MiB, đủ cho tệp 8 MiB và phần bao multipart mà Backend kiểm tra. Khi tăng `MAX_UPLOAD_BYTES`, đặt `NGINX_MAX_BODY_SIZE` đủ cho kích thước tệp cộng thêm tối đa 64 KiB. Nginx chờ kết nối upstream 5 giây và chờ giữa hai lần đọc từ upstream tối đa 120 giây. Compose giữ cổng nội bộ 8000 để khớp reverse proxy. Khi chạy riêng image Backend, có thể đặt `PORT` khác và health check sẽ dùng cổng đó.

```powershell
curl.exe -i http://localhost:8080/
curl.exe -v -F "file=@results/20233703_test.jpg" http://localhost:8080/api/detect/image -o results/week2-image.json
docker compose exec backend python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/health').read().decode())"
```

Xem [thí nghiệm mạng Tuần 2](NETWORK.md#tuần-2-docker-và-docker-compose) để kiểm tra địa chỉ, DNS, DNAT, socket và bắt gói từ đúng host của Engine.

## Kiểm tra API

Mở [Swagger UI](http://127.0.0.1:8000/docs). Chọn **Try it out**, chọn tệp và bấm **Execute**. Swagger cần tải JavaScript và CSS từ CDN. Schema tại `/openapi.json` có thể truy cập cục bộ.

| Endpoint | Đầu vào | Kết quả |
|---|---|---|
| GET /health | Không có body | JSON trạng thái |
| POST /api/detect/image | Multipart, trường `file` JPG, JPEG hoặc PNG | JSON chứa danh sách đối tượng, tọa độ pixel `[x1,y1,x2,y2]`, số lượng, thời gian và JPEG Base64 |
| POST /api/detect/video | Multipart, trường `file` MP4 | JSON chứa MP4 Base64, số khung hình, FPS, thời lượng, số lượt phát hiện theo lớp và thời gian |

Hai POST nhận thêm trường form `confidence` trong khoảng 0–1. Bảng đếm video cộng số lượt phát hiện qua mọi khung hình. Một vật xuất hiện ở 4 khung hình có thể được đếm 4 lần. MP4 đầu ra dùng H.264, có khung bao và không có âm thanh. Backend dùng FFmpeg để tạo video có thể phát trong trình duyệt hỗ trợ H.264. Phần xem trước video đầu vào phụ thuộc codec mà trình duyệt giải mã được. Khi bản xem trước báo lỗi, người dùng vẫn có thể gửi tệp để Backend kiểm tra.

```powershell
curl.exe -i http://127.0.0.1:8000/health
curl.exe -v -F "file=@results/20233703_test.jpg" -F "confidence=0.25" http://127.0.0.1:8000/api/detect/image -o results/image.json
curl.exe -v -F "file=@results/test.mp4" http://127.0.0.1:8000/api/detect/video -o results/video.json
$r = Get-Content results/video.json -Raw | ConvertFrom-Json
[IO.File]::WriteAllBytes((Join-Path (Get-Location) 'results/annotated.mp4'), [Convert]::FromBase64String($r.video.base64))
.\.venv\Scripts\python.exe -m pytest -q
```

Trỏ các lệnh upload tới tệp hợp lệ trên máy. Nếu `curl.exe` thiếu trên PATH, thử bản đi kèm Git tại `C:\Program Files\Git\mingw64\bin\curl.exe`.

## Giới hạn mặc định

Giao diện hiển thị các mức mặc định của dự án. Backend kiểm tra nội dung, độ phân giải và thời lượng theo cấu hình thực tế.

| Biến môi trường | Mặc định |
|---|---|
| YOLO_MODEL | yolo11n.pt |
| YOLO_CPU_THREADS | 2 |
| MAX_UPLOAD_BYTES | 8 MiB mỗi tệp |
| MAX_OUTPUT_BYTES | 12 MiB trước Base64 |
| MAX_IMAGE_PIXELS | 4.000.000 |
| MAX_VIDEO_PIXELS | 921.600 mỗi khung |
| MAX_VIDEO_SECONDS | 5 giây |
| MAX_VIDEO_FRAMES | 150 |
| DEFAULT_CONFIDENCE | 0,25 |
| FRONTEND_ORIGIN | http://localhost:5173 |

Request multipart có thêm tối đa 64 KiB cho phần bao. Chỉ một lượt xử lý cùng lúc. Confidence là điểm do mô hình dự đoán, nên cùng một ảnh có thể có khung sai hoặc thiếu. Xem [NETWORK.md](NETWORK.md) và [checklist](docs/REQUIREMENTS_CHECKLIST.md) để đối chiếu minh chứng.

[Tài liệu YOLO11](https://docs.ultralytics.com/models/yolo11/) · [Tài liệu upload FastAPI](https://fastapi.tiangolo.com/tutorial/request-files/)


## Kết quả kiểm chứng Local

- Edge đã xem trước, nhận diện và tải ảnh/video có khung. Video kết quả phát trực tiếp trong trình duyệt. Bố cục được kiểm tra ở chiều rộng 1360 px và 390 px. [Ảnh](network/evidence/week1/frontend-image.png) · [Video](network/evidence/week1/frontend-video.png) · [Di động](network/evidence/week1/frontend-mobile.png)
- Swagger tải và hiển thị endpoint trong Edge. [Ảnh Swagger](network/evidence/week1/swagger.png)
- `npm run build` thành công. Bundle production mặc định dùng đường dẫn API tương đối. `pytest` đạt 6 bài. [Log build](network/evidence/week1/build.txt) · [Log pytest](network/evidence/week1/pytest.txt)
- [NETWORK.md](NETWORK.md) giải thích luồng dữ liệu và dẫn tới minh chứng curl, socket, CORS, mã lỗi và thời gian xử lý.

### Kết quả kiểm thử Docker

Compose build thành công trên Docker Engine 29.1.3 tạm trong Ubuntu WSL2. Hai container healthy. Log build lại ghi bước cài pip và npm được lấy từ cache. HTTP qua cổng 8080 xử lý được 5 phát hiện trên ảnh và 21 lượt phát hiện qua 4 khung video. Cổng 8000 của Engine host không truy cập được. Kiểm tra riêng image Backend với `PORT=8011` cũng báo healthy. [Build](network/evidence/week2/build.txt) · [Dịch vụ](network/evidence/week2/03-services.txt) · [Kết quả upload](network/evidence/week2/06-results.txt) · [PORT](network/evidence/week2/06-port.txt)

Đã lưu [network/week2.pcapng](network/week2.pcapng) và phân tích ở [NETWORK.md](NETWORK.md#tuần-2-docker-và-docker-compose).

## GitHub và Render

[Xem hướng dẫn từng bước](docs/DEPLOY_RENDER.md) để đưa mã lên nhánh `main`, tạo Docker Web Service và Static Site, đặt biến môi trường, thử qua Internet và rollback. [NETWORK.md](NETWORK.md#tuần-3-cloud-và-demo) có sơ đồ dự kiến, thuật ngữ và hướng dẫn thu bằng chứng Tuần 3.

| Địa chỉ bàn giao | Trạng thái |
|---|---|
| Repo GitHub | [VPATuan/PythonMMT](https://github.com/VPATuan/PythonMMT) |
| Frontend HTTPS | [visiondetect-web.onrender.com](https://visiondetect-web.onrender.com) |
| Backend HTTPS /health | [visiondetect-api.onrender.com/health](https://visiondetect-api.onrender.com/health) |

Theo thông tin Dashboard do sinh viên xác nhận, dịch vụ chạy gói Free ở Singapore với 0,1 CPU, 512 MB RAM, `PORT=10000`, Auto Deploy On Commit và commit `651966f`. Frontend dùng `VITE_API_URL=https://visiondetect-api.onrender.com`; Backend cho phép origin `https://visiondetect-web.onrender.com`.

Hồ sơ giới hạn đề xuất cho Render Free là 4 MiB mỗi tệp, ảnh 1,5 triệu pixel và video 3 giây, 36 khung, 307.200 pixel mỗi khung. Đây là cấu hình khuyến nghị trong hướng dẫn. Phép thử live thấy video 4 giây được chấp nhận, video 8 giây và tệp 8 MiB + 1 byte bị từ chối. Tệp thử 4 MiB + 1 byte đi tới bước kiểm tra nội dung và trả 415, nên chưa thể ghi 4 MiB là mức thực thi live. Dùng mẫu 1 giây khi demo và đối chiếu giới hạn trên Dashboard với profile giao diện. [Nghiệm thu Cloud](NETWORK.md#tuần-3-cloud-và-demo)

### Kiểm tra cấu hình trước triển khai

Image Backend đã chạy trong Docker WSL2 với **512 MiB RAM**, không có swap bổ sung, và **0,1 CPU**. Uvicorn bind `0.0.0.0:10000`, health check đạt. Số đo này thuộc môi trường local, chưa phải số đo của Render.

| Phép thử | Kết quả |
|---|---|
| Container khởi động đến /health | 34 giây |
| Ảnh mẫu và video mẫu 4 khung | HTTP 200, khoảng 5,34 giây và 6,29 giây theo thời gian curl |
| Video 640 × 480, 3 giây, 36 khung | HTTP 200, khoảng 62,20 giây. Đỉnh bộ nhớ cgroup khoảng 326 MiB và không có OOM. |
| Tệp lớn hơn 4 MiB đúng 1 byte và video dài 4 giây | Cả hai trả 413 từ ứng dụng |
| CORS thử với hai origin HTTPS | Origin được cấu hình nhận header cho phép, origin khác bị từ chối |
| Build Frontend | Build Cloud dùng HTTPS và profile 4 MiB. Build mặc định giữ 8 MiB. |

[Log mô phỏng quota](network/evidence/cloud-preflight/runtime.txt) · [Log Frontend](network/evidence/cloud-preflight/frontend-build.txt) · [Kiểm tra Git và secret](network/evidence/cloud-preflight/git-audit.txt)

## Chuẩn bị tệp demo

Tệp mẫu nằm trong `results/`, thư mục Git bỏ qua. Dùng ảnh bus công khai của Ultralytics hoặc tệp ảnh đã chuẩn bị cho bài. Giữ đúng tên `20233703_test.jpg` khi bắt gói. Với Python venv của dự án, lệnh dưới lấy tệp còn thiếu và dựng clip 4 khung có thể phát trong trình duyệt từ chính ảnh mẫu.

```powershell
New-Item -ItemType Directory -Force results | Out-Null
if (!(Test-Path results/20233703_test.jpg)) {
  Invoke-WebRequest 'https://raw.githubusercontent.com/ultralytics/ultralytics/main/ultralytics/assets/bus.jpg' -OutFile results/20233703_test.jpg
}
if (!(Test-Path results/week1-input.mp4)) {
  .\.venv\Scripts\python.exe -c "import imageio_ffmpeg as f, subprocess as s; s.run([f.get_ffmpeg_exe(), '-loop','1','-framerate','4','-i','results/20233703_test.jpg','-vf','scale=384:512','-frames:v','4','-an','-c:v','libx264','-pix_fmt','yuv420p','results/week1-input.mp4'], check=True)"
}
.\.venv\Scripts\python.exe -m pytest -q
```

![Màn hình nhận diện ảnh trên Edge](network/evidence/final/frontend-image.png)

## Hồ sơ nộp và hướng cải tiến

- [Sơ đồ Local, Docker và Cloud](docs/ARCHITECTURE.md) ghi giao thức, địa chỉ, cổng và chiều dữ liệu.
- [Phân tích 15 câu mạng](NETWORK.md), [capture Docker Tuần 2](network/week2.pcapng) và [capture HTTPS Tuần 3](network/week3.pcapng).
- [Bảng nghiệm thu theo rubric](docs/FINAL_REVIEW.md), [tự đánh giá cá nhân](docs/SELF_ASSESSMENT.md), [kịch bản demo 10 phút](docs/DEMO_10_MIN.md) và [câu hỏi vấn đáp](docs/VIVA_QUESTIONS.md).

Một hướng cải tiến là benchmark YOLO11n với ONNX CPU ở độ phân giải khác nhau để cùng đo thời gian xử lý, RAM và chất lượng phát hiện trên một bộ tệp cố định. Video dài hoặc nhiều frame dùng nhiều thời gian CPU hơn. Chọn video ngắn cho demo và ghi số frame cùng số đo thời gian. Kết quả có thể bỏ sót hoặc nhận nhầm đối tượng. Confidence giúp người dùng lọc các phát hiện.
