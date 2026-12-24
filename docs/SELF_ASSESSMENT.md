# Tự đánh giá cá nhân

**Vũ Phú Anh Tuấn · MSSV 20233703**

Trong dự án này, tôi xây dựng một ứng dụng web nhận diện đối tượng với Frontend React và Backend FastAPI chạy YOLO11n trên CPU. Repo có hai luồng ảnh và video, có kiểm tra đầu vào, hiển thị kết quả và đóng gói bằng Docker Compose. Tôi dùng Codex để hỗ trợ viết và rà soát mã, chạy kiểm thử, phân tích log và soạn tài liệu. Tôi dùng các hiện vật trong repo để đối chiếu và ôn lại cách giải thích từng phần khi vấn đáp.

Phần tôi có thể trình bày dựa trên bằng chứng là sự thay đổi đường đi của cùng một request. Ở Local, hai port tạo hai origin và trình duyệt có thể chặn việc đọc response dù Backend trả 200. Trong Docker, Nginx nhận request qua cổng 8080, rồi tạo kết nối HTTP riêng tới Backend cổng 8000. Capture Tuần 2 cho thấy bắt tay TCP, POST multipart và JSON 200. Thí nghiệm bind loopback giúp tôi phân biệt health check nội bộ với khả năng truy cập từ container khác. Tôi cũng học cách tách băng thông lý thuyết, thời gian truyền và thời gian xử lý trong cùng một phép đo.

Kết quả còn giới hạn ở môi trường đã kiểm chứng. Bài mô phỏng quota Render Free chạy được cả ảnh và video, nhưng video 36 khung mất khoảng 62 giây. Tôi sẽ chọn clip ngắn hơn cho demo và ghi rõ đây là số đo local. Repo hiện còn thiếu đường dẫn GitHub, URL Render kiểm chứng được và capture Tuần 3. Tôi cần thực hiện các phép đo đó trên ứng dụng công khai rồi cập nhật hồ sơ trước khi xác nhận hoàn tất.

