# Vấn đáp Mạng máy tính · YOLO Web Detection

Trả lời theo thứ tự **khái niệm → cơ chế → vị trí trong dự án → bằng chứng**. Các số liệu Docker là của một lần chạy có lưu capture. Các câu Cloud mô tả kiến trúc dự kiến và phương pháp đo, trừ phần đối chứng Docker được nêu rõ.

## Cơ bản

1. **Client và server là gì trong bài này?** Trình duyệt hoặc curl là client tạo yêu cầu. Uvicorn là HTTP server nhận kết nối, FastAPI đọc form và gọi YOLO trong tiến trình Backend.
2. **IP, port và socket khác nhau thế nào?** IP xác định địa chỉ giao tiếp. Port phân biệt các dịch vụ trong cùng stack mạng. Socket là đối tượng giao tiếp của hệ điều hành. `ss -ltnp` cho thấy listener, ví dụ `127.0.0.1:8000` ở Backend Local.
3. **GET và POST dùng ở đâu?** GET `/health` đọc tình trạng phục vụ. POST `/api/detect/image` hoặc `/api/detect/video` gửi tệp và confidence để xử lý.
4. **Header, body, MIME và boundary là gì?** Header mang metadata của message, body chứa dữ liệu. MIME type khai báo kiểu nội dung. `multipart/form-data` có boundary chỉ cách tách phần tệp và trường confidence. Khi dùng FormData, trình duyệt tự chọn boundary và ghi header tương ứng.
5. **Content-Length có bằng kích thước ảnh không?** Trong lượt đo Tuần 1, body có 137.617 byte và ảnh có 137.419 byte. Phần tăng là dữ liệu bao multipart. Số đó đo toàn body của request.
6. **Vì sao file giả JPG trả 415 và file quá lớn trả 413?** Tệp văn bản có đuôi JPG vẫn không giải mã thành ảnh được. 415 mô tả kiểu nội dung được gửi, còn 413 mô tả dữ liệu vượt giới hạn nhận.
7. **Tại sao kết quả đính kèm Base64?** API trả ảnh/video và metadata trong một JSON response. Base64 chuyển byte thành chuỗi, thường thêm khoảng một phần ba kích thước. Frontend giải mã và tạo Blob để hiển thị/tải.
8. **Confidence và số đếm video nghĩa là gì?** Confidence là điểm do mô hình ước lượng. Ngưỡng cao hơn lọc bớt kết quả có điểm thấp. Bảng video cộng phát hiện qua từng frame, nên một vật xuất hiện ở nhiều frame được đếm nhiều lần.

## HTTP, CORS và Docker

9. **Vì sao hai URL localhost khác origin?** Origin gồm scheme, hostname và port. Cổng 5173 và 8000 khác nhau dù cả hai dùng HTTP và localhost.
10. **Vì sao tắt CORS vẫn có HTTP 200?** Server có thể nhận POST và xử lý bình thường. Browser áp dụng CORS khi xét quyền JavaScript đọc response. Console và access log Tuần 1 cho thấy cùng hiện tượng đó.
11. **POST FormData có luôn gửi OPTIONS không?** Không. POST FormData thông thường có thể là CORS-safelisted request. Để kiểm tra preflight, thử POST JSON có `Content-Type: application/json`. Kiểm tra OPTIONS riêng vì POST thử có thể 422 do sai kiểu form.
12. **Image khác container thế nào?** Image là các layer và metadata được dùng làm mẫu. Container là môi trường đang chạy với tiến trình, filesystem ghi được và namespace. Copy manifest thư viện trước source giúp giữ cache cài gói khi sửa mã.
13. **Bridge nối container bằng cách nào?** Mỗi container có network namespace riêng. Cặp veth nối namespace đó với bridge. Trong phép đo, bridge thuộc 172.18.0.0/16, gateway 172.18.0.1, Backend .2 và Frontend .3.
14. **`backend` trỏ tới đâu?** Frontend hỏi DNS nhúng tại 127.0.0.11. Docker trả IP endpoint Backend trên mạng Compose. `localhost:8000` trong Frontend tìm listener ở namespace Frontend.
15. **Port mapping, DNAT và PAT liên quan thế nào?** Mapping 8080:80 làm cổng 8080 host dẫn tới cổng 80 Frontend. Luật DNAT thực nghiệm đổi đích đến 172.18.0.3:80. NAT/PAT có thể xét cả port trong phép ánh xạ và connection tracking theo dõi chiều phản hồi.
16. **Nginx là reverse proxy ở đoạn nào?** Trình duyệt POST tới origin cổng 8080. Nginx nhận rồi mở kết nối HTTP upstream riêng tới `backend:8000`. Browser không cần phân giải tên Docker.
17. **Tại sao Backend healthy nhưng Nginx có thể trả 502?** Health check nằm trong container Backend và đi tới loopback. Khi Uvicorn chỉ bind 127.0.0.1, Nginx gọi IP bridge và không gặp listener. Khôi phục `0.0.0.0` làm request qua Nginx trở lại 200 trong phép thử.
18. **Nhận ra handshake và HTTP ở capture bằng cách nào?** Trong `week2.pcapng`, khung 1, 2, 3 lần lượt SYN, SYN-ACK, ACK. Tên ảnh ở khung 6, Wireshark reassemble POST ở khung 18 và HTTP 200 ở khung 51. Lọc cùng TCP stream để đối chiếu.

## Cloud và đo mạng

19. **A, CNAME và TTL là gì?** A trỏ tên sang IPv4, CNAME là bí danh sang tên khác, TTL là số giây có thể cache. Địa chỉ và TTL của dự án phải đo trên hostname thật. TTL từ recursive resolver có thể là thời gian còn lại trong cache.
20. **SNI, ALPN và CA có vai trò gì?** SNI báo tên máy chủ client muốn truy cập. ALPN chọn giao thức ứng dụng như HTTP/2. CA ký chứng chỉ để client kiểm tra danh tính hostname theo chuỗi tin cậy.
21. **Kết nối HTTPS mới cần khoảng bao nhiêu RTT trước khi gửi HTTP?** Với TCP và TLS 1.3 đầy đủ, không retry và không dùng 0-RTT, khoảng một RTT cho TCP và một RTT cho TLS. Việc tái sử dụng kết nối, resumption hoặc giao thức khác có thể đổi con số.
22. **Có đọc được tên tệp qua capture HTTPS không?** Capture chưa giải mã chỉ thấy metadata kết nối như IP, cổng, timing và phần handshake hiện hữu. Tên tệp và HTTP body nằm trong dữ liệu TLS bảo vệ. Dùng log client để chứng minh tên file.
23. **Tại sao capture có thể thiếu DNS hoặc SNI?** DNS có thể đã cache, dùng DoH/DoT hoặc đi interface khác. SNI thật có thể được che bằng ECH. Một capture thiếu trường thông tin chỉ chứng minh giới hạn của lần quan sát.
24. **Phân tách timing của curl ra sao?** `time_namelookup` là mốc DNS. Trừ mốc trước khỏi `time_connect` để lấy TCP, rồi khỏi `time_appconnect` để lấy TLS. `time_starttransfer - time_appconnect` là khoảng sau TLS đến byte đầu ở HTTPS. `time_total` là toàn request.
25. **Cold start tác động ở đâu?** Nếu edge đã kết nối xong nhưng phải chờ instance nạp YOLO, phần chờ byte đầu có thể tăng mạnh. Cần kiểm tra response là JSON health hay trang chờ, rồi so với yêu cầu warm trên dịch vụ thật.
26. **Làm gì để biết lỗi 413 đến từ proxy hay FastAPI?** Đối chiếu mã, headers, body và access log theo thời gian/endpoint. Body JSON `detail` cùng log request ở Backend ủng hộ lỗi từ ứng dụng.
27. **Băng thông và thông lượng khác thế nào?** Băng thông là công suất danh định. Thông lượng là lượng hữu ích truyền được trên một đơn vị thời gian. 20 MB là 160 Mb, nên 10 Mb/s và 100 Mb/s cho ước tính 16 giây và 1,6 giây theo giả thiết lý tưởng.
28. **Nếu phiên bản mới lỗi thì rollback ra sao?** Trên Render dùng bản deploy gần đây còn artifact hoặc đưa nhánh main về phiên bản tốt bằng commit revert. Kiểm tra lại biến cấu hình, `/health`, CORS và ảnh/video. Dự án có hướng dẫn, thao tác rollback Cloud chưa được thực hiện.
29. **CORS có bảo vệ API trước curl không?** CORS chỉ quyết định quyền đọc response của JavaScript trong trình duyệt. API công khai vẫn nhận HTTP từ client khác. Dự án giới hạn kích thước, số frame, độ phân giải, và gác một lượt inference trong mỗi tiến trình để bảo vệ tài nguyên demo.
30. **Giới hạn thực tế và hướng cải tiến là gì?** Phép mô phỏng 512 MiB và 0,1 CPU đo video 36 khung khoảng 62 giây, đỉnh cgroup khoảng 326 MiB. Có thể benchmark ONNX CPU hoặc giảm độ phân giải inference rồi so sánh thời gian, RAM và độ chính xác trên cùng tệp. Chưa có số đo Render công khai.

[15 câu từ đề bài và minh chứng](../NETWORK.md) · [Sơ đồ địa chỉ và giao thức](ARCHITECTURE.md) · [Bảng nghiệm thu](FINAL_REVIEW.md)

