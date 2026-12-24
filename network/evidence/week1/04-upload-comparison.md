# Ước tính upload và thời gian xử lý YOLO

Theo đề bài, tính theo đơn vị thập phân và bỏ qua trễ lan truyền. Thời gian upload bằng kích thước theo bit chia tốc độ upload theo bit mỗi giây.

| Kích thước | Đường lên | Thời gian upload ước tính |
|---|---:|---:|
| 20 MB = 160 Mb | 10 Mb/s | 16 giây |
| 20 MB = 160 Mb | 100 Mb/s | 1,6 giây |

[Response thu từ Edge](cors-enabled-browser.json) ghi video mẫu 63.057 byte, 4 khung, 4 FPS, 1 giây, với `processing_ms = 651.95`. Giá trị này đo phía server từ khi bắt đầu xử lý tệp đã nhận, gồm xác thực, đọc khung, chạy YOLO, vẽ và mã hóa.

Cả hai mốc upload giả định của tệp 20 MB đều dài hơn 0,652 giây đo được trên video mẫu. Đây là so sánh giữa hai kích thước và chưa đo thời gian xử lý của chính video 20 MB. Với video mẫu 63.057 byte, upload lý tưởng khoảng 0,050 giây ở 10 Mb/s hoặc 0,005 giây ở 100 Mb/s, nên xử lý chiếm phần lớn hơn. Tệp 20 MB vượt cấu hình upload 8 MiB của dự án.

