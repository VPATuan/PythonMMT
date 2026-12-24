# Tự đánh giá cá nhân

**Vũ Phú Anh Tuấn · MSSV 20233703**

Trong dự án này, tôi xây dựng một ứng dụng web nhận diện đối tượng với Frontend React và Backend FastAPI chạy YOLO11n trên CPU. Repo có hai luồng ảnh và video, có kiểm tra đầu vào, hiển thị kết quả và đóng gói bằng Docker Compose. Tôi dùng Codex để hỗ trợ viết và rà soát mã, chạy kiểm thử, phân tích log và soạn tài liệu. Tôi dùng các hiện vật trong repo để đối chiếu và ôn lại cách giải thích từng phần khi vấn đáp.

Phần tôi có thể trình bày dựa trên bằng chứng là sự thay đổi đường đi của cùng một request. Ở Local, hai port tạo hai origin và trình duyệt có thể chặn việc đọc response dù Backend trả 200. Trong Docker, Nginx nhận request qua cổng 8080, rồi tạo kết nối HTTP riêng tới Backend cổng 8000. Capture Tuần 2 cho thấy bắt tay TCP, POST multipart và JSON 200. Thí nghiệm bind loopback giúp tôi phân biệt health check nội bộ với khả năng truy cập từ container khác. Tôi cũng học cách tách băng thông lý thuyết, thời gian truyền và thời gian xử lý trong cùng một phép đo.

Tôi đã đưa mã nguồn lên GitHub, triển khai Backend Docker và Frontend Static Site trên Render, rồi trực tiếp thử ảnh và video trên website. Khi đối chiếu hai capture, tôi thấy HTTP trong bridge Docker để lộ multipart và JSON, còn trên Internet tôi nhận ra phiên upload qua DNS, TCP, SNI và thời điểm truyền dữ liệu. Bài nghiệm thu cho thấy video 4 giây vẫn chạy trên Cloud dù hồ sơ đề xuất 3 giây. Tôi cần đối chiếu cấu hình live với README và đo thêm sau khi dịch vụ ngủ để xác định ảnh hưởng của cold start. Khi demo, tôi sẽ dùng clip 1 giây đã thử, trình bày giới hạn tài nguyên và giải thích từng chặng mạng bằng hai capture.

