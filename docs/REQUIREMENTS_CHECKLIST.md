# Đối chiếu đề bài

Nguồn chính thức là [PDF 7 trang](requirements.pdf.pdf). Mỗi dòng nêu hiện vật nghiệm thu của Prompt 07. Xem [điểm và các mục còn mở](FINAL_REVIEW.md).

| Trang | Yêu cầu | Trạng thái và bằng chứng |
|---|---|---|
| 1–3 | FastAPI, YOLO pretrained CPU, ảnh/video, health, OpenAPI, validation, ít nhất 3 pytest | PASS. Pytest 6/6, HTTP ảnh/video và mã lỗi. [Bằng chứng](../network/evidence/final/compose-smoke.txt) |
| 2–3 | React/Vite, preview, confidence, trạng thái, lỗi và kết quả | PASS cục bộ và thử luồng ảnh/video trên Edge Cloud. [Bằng chứng giao diện](../network/evidence/final/cors-enabled-browser.json) |
| 2–3, 6 | GitHub, Git cơ bản, .gitignore và secret | PARTIAL. Có commit và push lên [GitHub](https://github.com/VPATuan/PythonMMT). Cần xác nhận quyền giảng viên và rà Dashboard. |
| 3 | Tuần 1, bốn câu HTTP/socket, CORS, mã lỗi, thời gian upload | PASS. [NETWORK](../NETWORK.md#tuần-1) |
| 3–4 | Dockerfile, Compose, Nginx, bridge, health, bind, port, env, dọn tệp tạm và một lệnh chạy | PASS. [Compose](../compose.yaml) · [Smoke](../network/evidence/final/compose-smoke.txt) |
| 4 | Tuần 2, năm câu subnet, DNS, reverse proxy, NAT và capture HTTP | PASS. [Hiện vật](../network/evidence/week2) · [PCAPNG](../network/week2.pcapng) |
| 5 | Cloud Backend Docker, Frontend static, HTTPS, health, auto-deploy, dashboard env/secret, giới hạn và rollback | PARTIAL. URL, upload và CORS đã thử. Dashboard do sinh viên mô tả, giới hạn live cần đối chiếu. [Hướng dẫn](DEPLOY_RENDER.md) |
| 5–6 | Tuần 3, sáu câu có phép đo thực tế | PARTIAL. Đã có DNS, TLS, OPTIONS, timing, giới hạn và capture. Cần cold/warm có xác nhận trạng thái ngủ và ảnh panel DevTools. [NETWORK](../NETWORK.md#tuần-3-cloud-và-demo) |
| 6–7 | Hai capture đã lọc, ảnh upload mang MSSV | PASS. 54 gói HTTP và 386 gói HTTPS/DNS. Tên file Cloud được xác nhận bằng metadata phía client do HTTP nằm trong TLS. [Tuần 2](../network/week2.pcapng) · [Tuần 3](../network/week3.pcapng) |
| 6–7 | README, URL, kiến trúc, tự đánh giá và khai báo AI | PASS về hiện vật; giới hạn Cloud đang ghi theo phạm vi đã đo. [README](../README.md) · [Sơ đồ](ARCHITECTURE.md) · [Tự đánh giá](SELF_ASSESSMENT.md) |
| 1, 6–7 | Nhóm 2–3, demo 10 phút, vấn đáp, URL hoạt động lúc chấm | PARTIAL. Có kịch bản. Chờ xác nhận làm cá nhân, trình bày và giữ dịch vụ hoạt động tới lúc chấm. [Demo](DEMO_10_MIN.md) |
