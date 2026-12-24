# Đối chiếu đề bài

Nguồn chính thức là [PDF 7 trang](requirements.pdf.pdf). PDF ghi lịch 3 tuần, 8–10 giờ mỗi tuần mỗi người và nhóm 2–3 người. Kế hoạch được giao là 1 ngày, làm cá nhân. Cần xác nhận điều kiện làm cá nhân với giảng viên. Mục 15 câu hỏi ở trang 6 có 4 + 5 + 6 câu theo các trang 3–6.

## Giai đoạn 1 và phần Tuần 1

- [x] Trang 1–2. FastAPI và mô hình YOLO nano pretrained, CPU. Nạp một lần theo vòng đời tiến trình trong `backend/main.py`.
- [x] Trang 2. GET /health và POST ảnh JPG/JPEG/PNG. Trả lớp, điểm tin cậy, tọa độ, đếm, thời gian, ảnh có khung.
- [x] Trang 2. POST MP4 ngắn, xử lý từng khung và trả video và bảng đếm.
- [x] Trang 2, 4–7. Kiểm tra nội dung, kích thước, thời lượng, số khung và độ phân giải. Mã lỗi HTTP. Dọn tệp tạm. Dùng biến môi trường cho mô hình, giới hạn upload và ngưỡng. Giới hạn CPU và lượt xử lý.
- [x] Trang 2. CORS chỉ cho origin cấu hình.
- [x] Trang 2. Tạo ít nhất 3 bài pytest gồm health, ảnh đúng, tệp sai. Xem kết quả thực thi ở cuối.
- [x] Trang 2, 6–7. README có mục tiêu, sinh viên, lệnh cục bộ, API, định dạng, giới hạn và ghi nhận hỗ trợ AI. Có `.gitignore` cho venv, node_modules, kết quả và .env.
- [x] Trang 1–3. Ubuntu WSL2 chạy Backend thật. Có minh chứng curl và ss.
- [ ] Trang 1–3. Repo GitHub, thực hành clone/add/commit/push/pull và kiểm tra lịch sử Git cùng secret.
- [x] Trang 2–3. React + Vite chọn tệp, xem trước, chỉnh confidence, trạng thái, lỗi, thống kê, hiển thị ảnh và phát/tải video. Repo local có backend/ và frontend/. README dẫn đến ảnh chụp thực tế.
- [x] Trang 2. Swagger hiển thị endpoint trong Edge. Có ảnh chụp và HTTP 200 từ /docs và /openapi.json.
- [x] Trang 3. NETWORK tuần 1 có curl multipart, ss trong Ubuntu WSL2, DevTools với CORS tắt, upload sai/quá lớn và so sánh thời gian upload với thời gian YOLO có đo.
- [x] Trang 3. Chạy inference ảnh và video qua HTTP, giải mã Base64 và kiểm tra video đầu ra có đủ 4 khung.

## Tuần 2

- [x] Trang 3. Giải thích Docker, image, container, layer, registry, volume, network, port, biến môi trường, health check, bridge, namespace, DNS, NAT/PAT, DNAT và reverse proxy trong [NETWORK.md](../NETWORK.md).
- [x] Trang 3. Backend Python slim và PyTorch CPU-only, copy requirements trước mã nguồn, cache pip, non-root UID 10001, bind 0.0.0.0. Image chạy riêng với PORT=8011 đã healthy. [Dịch vụ](../network/evidence/week2/03-services.txt) · [PORT](../network/evidence/week2/06-port.txt)
- [x] Trang 3. Frontend multi-stage Node build và Nginx. React dùng URL tương đối, Nginx chuyển /api/ tới backend:8000. [Build](../network/evidence/week2/build.txt)
- [x] Trang 3–4. Compose dùng một bridge, chỉ publish Frontend 8080:80, Backend không publish, hai container healthy và có restart policy. Tệp video tạm được dọn. [Inspect mạng](../network/evidence/week2/01-network-inspect.json) · [Kiểm thử](../network/evidence/week2/06-results.txt)
- [x] Trang 3–4. .dockerignore, .env.example, cấu hình upload và timeout, README hướng dẫn build/run/log/stop/down. Build lại thực tế ghi CACHED cho bước cài thư viện. Ảnh và video xử lý thành công qua Nginx.
- [x] Trang 4. Câu 1 đo subnet/gateway/IP và giải thích private; câu 2 đối chiếu getent/resolv.conf/localhost; câu 3 giải thích vị trí React và reverse proxy/CORS. [Bằng chứng Tuần 2](../NETWORK.md#tuần-2-docker-và-docker-compose)
- [x] Trang 4. Câu 4 đối chiếu compose ps, DNAT, ss và bind loopback. Health nội bộ vẫn 200, proxy trả 502, khôi phục thì proxy trả 200. [NAT](../network/evidence/week2/04-nat.txt) · [Bind](../network/evidence/week2/04-bind-experiment.txt)
- [x] Trang 4, 6–7. Câu 5 có PCAPNG bridge đã lọc 54 gói chứa tên 20233703_test.jpg, TCP handshake, HTTP POST và JSON 200. Có trace DNS loopback Frontend riêng. Đã xác minh đúng namespace Linux của Engine tạm. [PCAPNG](../network/week2.pcapng) · [Phân tích](../network/evidence/week2/05-packets.tsv) · [DNS](../network/evidence/week2/05-dns-capture.txt)

## Tuần 3 và bàn giao

- [x] Kiểm tra Git theo chế độ chỉ đọc. Repo ở master, chưa có commit hoặc remote. Có 6 mục IDE đang staged cần bỏ khỏi index trước commit. Không khớp mẫu secret đã quét. [Kết quả Git audit](../network/evidence/cloud-preflight/git-audit.txt)
- [x] Đã đối chiếu 512 MB RAM, 0,1 CPU, thời gian ngủ, hạn mức Workspace và HTTP timeout trong tài liệu Render. [Hướng dẫn GitHub, Dashboard và rollback](DEPLOY_RENDER.md)
- [x] Hoàn thành sơ đồ triển khai dự kiến có giao thức và cổng. Có giải thích Cloud, DNS, HTTPS, cold start và rollback. [NETWORK.md](../NETWORK.md#tuần-3-cloud-và-demo)
- [x] Mô phỏng 512 MiB và 0,1 CPU trong Docker WSL2. /health đạt ở PORT=10000. Ảnh, video 4 khung và video 36 khung trả 200. Oversize và video quá dài trả 413. Đỉnh cgroup khoảng 326 MiB, không có OOM. [Bằng chứng local](../network/evidence/cloud-preflight/runtime.txt).

- [ ] Trang 5. Cần repo GitHub đã push main và quyền Render để tạo Docker Web Service cùng Static Site. Auto-deploy, health và HTTPS cần xác minh trên hai dịch vụ thật.
- [ ] Trang 5–7. Dashboard cài biến và secret, CORS đúng HTTPS origin, không lộ secret trong source/UI/log/ảnh, thu hồi nếu lộ. Dùng gói miễn phí, xử lý CPU/RAM/cold start/timeout/upload/đĩa tạm, làm nóng trước demo, giữ tới khi chấm.
- [ ] Trang 5. Hướng dẫn deploy, rollback, URL frontend và health công khai hoạt động. Kiểm tra ảnh/video từ bên ngoài và ghi giới hạn trong README.
- [ ] Trang 5. Câu 1 dig A/CNAME/TTL và IP proxy; câu 2 curl TLS/cipher/CA/hạn/ALPN/RTT; câu 3 CORS cloud và DevTools OPTIONS.
- [ ] Trang 5–6. Câu 4 đo DNS/TCP/TLS/chờ server lúc lạnh và ấm; câu 5 phân biệt lỗi upload quá lớn/video quá dài từ ứng dụng hoặc proxy; câu 6 pcap DNS/TCP/ClientHello SNI/ServerHello, so sánh với tuần 2.
- [ ] Trang 6–7. network/week3.pcapng đã lọc. Hai capture chỉ lấy lưu lượng của chính mình, tên ảnh upload mang MSSV 20233703.
- [ ] Trang 5–6. Đối chiếu sơ đồ dự kiến với dịch vụ Render thực tế. Bổ sung URL hoạt động và kết quả đo Internet vào README.
- [ ] Trang 6. Demo 10 phút có ảnh, video, giải thích đường đi DNS/TCP/TLS/HTTP/NAT, giới hạn có số và hướng cải tiến. Mỗi thành viên trả lời ít nhất một câu. Nộp link GitHub và tự đánh giá cá nhân nửa trang.
- [x] Trang 7. Giữ phạm vi phát hiện ảnh/video, không huấn luyện, đăng nhập, DB, hàng đợi, Kubernetes hoặc GPU. Confidence hiển thị qua khung vẽ và thông tin nhận diện.

## Bằng chứng thực thi


- Python 3.11.9 trong venv có sẵn, pip 26.0.1, Node 24.13.0, npm 11.6.2, Git for Windows 2.54.0. WSL 3.0.5.0 có Ubuntu ở chế độ 2, đang dừng lúc kiểm tra. Không tìm thấy Docker hoặc Compose trên PATH và vị trí cài đặt Docker Desktop thông dụng. Chưa cài thêm công cụ hệ thống.
- Pytest đã chạy với cùng trọng số thật. `6 passed in 7.02s`. Xem [pytest-verified.txt](../results/pytest-verified.txt). `pip check` không báo gói phụ thuộc lỗi.
- Trên Uvicorn, GET /health, /docs và /openapi.json đều trả 200. POST ảnh trả 5 phát hiện trong 75,32 ms. POST video trả 24 lượt phát hiện qua 4 khung trong 307,65 ms. Tệp sai trả 415, tệp quá lớn trả 413, health sau lỗi trả 200.
- Môi trường inference xác nhận PyTorch 2.16.0+cpu và CUDA không khả dụng. Xem [log HTTP](../results/http.txt), [ảnh kết quả](../results/annotated.jpg) và [video kết quả](../results/annotated.mp4).
- Giai đoạn 2 đã kiểm chứng Swagger trong Edge và ghi ảnh DevTools cho CORS. Repo GitHub, Docker, cloud và minh chứng các tuần sau vẫn mở.

## Bằng chứng Giai đoạn 2

- [x] Website Local qua cổng 5173 và API cổng 8000. FormData và fetch. Kiểm tra responsive ở 1360 và 390 px. Bundle production mặc định dùng API tương đối, Cloud nhận URL lúc build. [Build](../network/evidence/week1/build.txt)
- [x] Edge đã đổi ngưỡng 25% lên 26%, thấy trạng thái đang nhận diện, xem preview, hiển thị bảng và tải ảnh, phát và tải video, hiển thị lỗi JPG giả. Ảnh có 5 phát hiện trong 94,92 ms. Video 4 khung có 21 lượt phát hiện trong 651,95 ms. [Kết quả Edge](../network/evidence/week1/cors-enabled-browser.json)
- [x] Sau khi tắt CORS ở tiến trình thử, DevTools ghi lỗi dù POST trả 200. Bật lại origin 5173 và xác minh trình duyệt đọc được kết quả. [DevTools](../network/evidence/week1/cors-devtools.png)
- [x] Pytest hồi quy đạt 6 bài sau khi mã hóa video đầu ra H.264. [Pytest](../network/evidence/week1/pytest.txt)
- [x] Dùng `ss -ltnp` trong Ubuntu WSL2 xác nhận Python/Uvicorn nghe TCP 127.0.0.1:8000. Chạy curl từ Ubuntu trả 200 và 5 phát hiện. [Socket](../network/evidence/week1/01-wsl-ss.txt) · [Curl](../network/evidence/week1/01-wsl-curl.txt)

## Nghiệm thu cuối

- [x] [Bảng trạng thái theo rubric](FINAL_REVIEW.md) và kiểm thử lại theo log thực tế.
- [x] [Sơ đồ địa chỉ, cổng, giao thức](ARCHITECTURE.md), [tự đánh giá](SELF_ASSESSMENT.md), [kịch bản demo](DEMO_10_MIN.md) và [vấn đáp](VIVA_QUESTIONS.md).
- [x] Đối chiếu 15 câu với PDF, kiểm tra PCAPNG Tuần 2, và đánh dấu rõ 6 thí nghiệm Cloud còn chờ thực hiện.
- [ ] Trước khi nộp, xác nhận điều kiện làm cá nhân, đường dẫn GitHub, URL Render, PCAPNG Tuần 3 và demo Cloud theo PDF.
