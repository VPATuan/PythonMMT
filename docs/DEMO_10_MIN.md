# Kịch bản demo 10 phút

Dùng [website Cloud](https://visiondetect-web.onrender.com), [health](https://visiondetect-api.onrender.com/health), [sơ đồ](ARCHITECTURE.md), ảnh `20233703_test.jpg`, clip đã thử dài 1 giây, [week2.pcapng](../network/week2.pcapng) và [week3.pcapng](../network/week3.pcapng). Mở dịch vụ trước giờ demo và mở sẵn hai capture trong Wireshark.

## Chuẩn bị trước giờ trình bày

- Sau khi deploy, mở Frontend và `/health` trước vài phút để instance Free kịp sẵn sàng. Kiểm tra trước bằng đúng ảnh và video định trình bày.
- Trong Local/Docker, bật ứng dụng trước và mở tab Network. Chuẩn bị ảnh có tên MSSV và video ngắn 4 khung. Ảnh DevTools lỗi CORS ở Tuần 1 đã lưu sẵn.
- Mở hai capture trong Wireshark. Với Tuần 2, dùng **Decode As → HTTP** cho TCP 8000 nếu cần và chọn khung 1–3, 6, 18, 51. Với Tuần 3, lọc `dns || tcp.flags.syn == 1 || tls.handshake` và xem ACK cuối của bắt tay ở khung 5.
- Mở [bảng nghiệm thu](FINAL_REVIEW.md) và [câu hỏi vấn đáp](VIVA_QUESTIONS.md). Dùng kết quả đo cục bộ đúng phạm vi.

| Thời gian | Nội dung và thao tác | Điều cần nói |
|---|---|---|
| 00:00–00:45 | Giới thiệu đề bài, thành viên, phạm vi xác minh và hỗ trợ AI. | Trình duyệt upload ảnh/video, Backend xử lý YOLO trên CPU, UI hiện thống kê và khung. |
| 00:45–02:30 | Mở ứng dụng, chọn JPG, chỉnh confidence, gửi, xem box và tải ảnh. | Chỉ Request URL, Content-Type, boundary, status và `processing_ms`. Phân biệt thời gian đo phía server với thời gian toàn request. |
| 02:30–04:00 | Upload clip 4 khung, phát/tải clip chú thích, chỉ bảng đếm. | Bảng cộng số lần phát hiện từng lớp qua frame. Các lần thấy cùng một vật qua nhiều frame được cộng nhiều lần. |
| 04:00–05:15 | So Local với Docker trên sơ đồ. | Local khác cổng nên có CORS. Docker chỉ publish 8080, Nginx kết nối riêng tới backend:8000. |
| 05:15–06:45 | Mở PCAPNG Tuần 2, chỉ SYN/SYN-ACK/ACK, tên tệp, POST và JSON 200. | `tcp.stream` thuộc kết nối Nginx → Backend. DNS nhúng có trace riêng ở loopback. |
| 06:45–08:00 | Mở `/health`, DevTools và capture Cloud. Chỉ khung 1–2, 3–5, 6 và 8. | Trình bày DNS, TCP, TLS, CORS và vì sao body không đọc được trên đường truyền HTTPS. |
| 08:00–09:00 | Nêu giới hạn thực tế và hướng cải tiến. | Cloud xử lý clip 4 khung trong khoảng 3,45 giây ở lượt đo trực tiếp, clip 8 giây trả 413. Thử ONNX CPU và so sánh chất lượng nhận diện, RAM và độ trễ bằng cùng bộ mẫu. |
| 09:00–10:00 | Vấn đáp. Dùng một câu CORS hoặc thí nghiệm bind loopback làm điểm bắt đầu. | Dẫn chứng bằng log, sơ đồ hoặc capture và chỉ rõ phát biểu nào thuộc Local, Docker hay Cloud. |

