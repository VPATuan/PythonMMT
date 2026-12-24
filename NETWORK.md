# Mạng máy tính trong website YOLO

| Thuật ngữ | Cách hiểu và vị trí |
|---|---|
| Client, Server | Curl hoặc trình duyệt là client gửi yêu cầu. Uvicorn là server lắng nghe và chuyển yêu cầu vào `app` ở `backend/main.py`. |
| Frontend, Backend | Frontend React là giao diện chọn tệp và xem kết quả. Swagger tại `/docs` là trang thử API. Backend là các hàm xử lý tệp và chạy YOLO trong `backend/main.py`. |
| IP, Port, Socket, Localhost | IP xác định điểm đến trên mạng, port chọn dịch vụ trên máy. Socket là đầu giao tiếp mà Uvicorn mở khi chạy với `--host 127.0.0.1 --port 8000`. Localhost trỏ về chính máy qua địa chỉ loopback. |
| HTTP, API, Endpoint, GET, POST | HTTP quy định cách gửi yêu cầu và trả kết quả. API là giao diện client gọi. Mỗi cặp phương thức và đường dẫn là một endpoint, ví dụ `@app.get("/health")` đọc trạng thái, còn `@app.post(...)` nhận dữ liệu để xử lý. |
| Request, Response, Header, Body | Request đi từ client đến server, response đi chiều ngược lại. Header mang thông tin về thông điệp. Body mang tệp hoặc kết quả. `UploadLimit` đọc header kích thước và các byte của body, còn endpoint trả dữ liệu cho FastAPI đóng gói. |
| MIME, Multipart, Boundary | MIME mô tả kiểu dữ liệu, chẳng hạn `image/jpeg`. Với `multipart/form-data`, từng trường như `file` và `confidence` nằm ở một phần riêng. Boundary là chuỗi phân cách để FastAPI biết phần nào bắt đầu và kết thúc. `File()` và `Form()` khai báo cách đọc các phần này. |
| JSON, Base64 | JSON mang số, chuỗi và danh sách. Base64 biến byte ảnh/video thành chuỗi dùng được trong JSON, tăng kích thước khoảng một phần ba. Xem hàm `media()`. |
| HTTP Status Code | 200 thành công, 400 nội dung lỗi, 413 vượt giới hạn, 415 định dạng tệp không hợp lệ, 422 tham số không hợp lệ, 500 lỗi xử lý và 503 đang bận. Xem `HTTPException` trong `backend/main.py`. |
| Bandwidth, Throughput, Latency, RTT | Bandwidth là dung lượng đường truyền, throughput là tốc độ truyền đo được, latency là thời gian trễ, RTT là thời gian đi và về. Curl đo thời gian request từ phía client. `processing_ms` đo thời gian xử lý trong server sau khi FastAPI đã đọc form. |
| YOLO, Inference, Bounding Box, Confidence | YOLO là mô hình phát hiện đối tượng. Inference là chạy mô hình đã có trên dữ liệu mới. Bounding box là hình chữ nhật bao đối tượng, confidence là điểm tin cậy. Xem `detect()` và `bbox_xyxy`. |
| Frame, FPS | Frame là một ảnh trong video, FPS là số khung mỗi giây. `process_video()` đọc từng khung và tính thời lượng bằng số khung chia FPS. |

## Frontend và trình duyệt

| Thuật ngữ | Cách hiểu và vị trí |
|---|---|
| HTML | Khung nội dung mà trình duyệt đọc. `frontend/index.html` có phần tử `root`, nơi React gắn giao diện. |
| CSS | Quy tắc trình bày như màu chữ, khoảng cách và bố cục. `frontend/src/style.css` chuyển từ hai cột sang một cột ở màn hình hẹp. |
| JavaScript, React | JavaScript thực thi logic trong trình duyệt. React dựng giao diện từ JSX, cú pháp giống HTML trong JavaScript. Xem `frontend/src/main.jsx`. |
| Vite | Công cụ phục vụ mã khi phát triển ở cổng 5173 và tạo bundle tĩnh khi build. Xem các lệnh trong `frontend/package.json`. |
| Component, State | Component là một phần giao diện, chẳng hạn `Media` và `Results`. State là dữ liệu React giữ giữa các lần vẽ, ví dụ tệp đã chọn, ngưỡng, trạng thái đang xử lý hoặc kết quả trong `App`. |
| Browser | Trình duyệt tải HTML, CSS, JavaScript, mở hộp chọn tệp, thi hành chính sách origin và render ảnh hoặc video. |
| FormData, fetch | `FormData` gom `file` và `confidence` vào body multipart. `fetch` gửi POST HTTP và đọc JSON. Trình duyệt tự tạo `Content-Type` kèm boundary. Xem `frontend/src/api.js`. |
| Origin, Same-Origin Policy | Một origin gồm giao thức, hostname và cổng. Chính sách cùng origin hạn chế JavaScript đọc dữ liệu từ origin khác. Hai URL localhost ở cổng 5173 và 8000 khác origin. |
| CORS, Access-Control-Allow-Origin | CORS là cơ chế cấp quyền đọc chéo origin. FastAPI chỉ cấp cho origin cấu hình trong `backend/main.py`. Header `Access-Control-Allow-Origin: http://localhost:5173` báo cho trình duyệt rằng mã ở origin ấy được đọc response. |
| Preflight OPTIONS | Trình duyệt có thể gửi OPTIONS để hỏi quyền trước khi gửi request chính, ví dụ khi JavaScript thêm header tùy chỉnh. POST hiện tại chỉ dùng FormData và không tự đặt header, nên Edge gửi POST trực tiếp. Minh chứng OPTIONS trong bài là yêu cầu mô phỏng bằng curl. |

[Tài liệu React về state](https://react.dev/reference/react/useState) · [Tài liệu Vite về biến môi trường và mode](https://vite.dev/guide/env-and-mode)

### Luồng chọn tệp và nhận kết quả

1. Người dùng chọn ảnh. `App.selectFile` kiểm tra phần mở rộng và dung lượng, sau đó giữ đối tượng `File` trong state. `useObjectUrl` cho thẻ ảnh xem tệp ngay trong trình duyệt.
2. Người dùng chỉnh confidence rồi bấm nhận diện. React hiện trạng thái đang xử lý. `detect()` tạo FormData và gửi POST đến Uvicorn cổng 8000.
3. FastAPI phân tích multipart và kiểm tra tệp. YOLO đã nằm trong bộ nhớ tiến trình xử lý ảnh. Backend vẽ khung, mã hóa ảnh Base64 và trả thống kê dưới dạng JSON.
4. Với CORS hợp lệ, trình duyệt cho JavaScript đọc body. `detect()` giải Base64 thành `Blob`. `Results` hiện ảnh, thống kê và liên kết tải cùng blob. Khi đổi tệp hoặc bỏ kết quả, React thu hồi URL tạm. Luồng video tương tự, với YOLO chạy qua từng khung và đầu ra MP4/H.264.

Đề bài trích từ [requirements.pdf.pdf](docs/requirements.pdf.pdf), trang 3–6. Mỗi câu giữ nguyên nội dung PDF, gộp ngắt dòng do bố cục trang. Dùng minh chứng Tuần 1–2 đã thực hiện và ghi rõ phần còn chờ đo Internet.

## Tuần 1

Trong các lệnh Bash, đứng ở thư mục gốc dự án và kích hoạt venv trước khi dùng lệnh `python`. Nếu chạy Backend ở Ubuntu WSL2, kiểm tra socket bằng `ss` trong chính Ubuntu. Các phản hồi Windows và WSL2 là những lượt chạy riêng.

### T1.1. HTTP upload và socket

> 1. Chạy curl -v -F "file=@test.jpg" http://localhost:8000/api/detect/image. Chỉ ra dòng request, header Content-Type (vì sao là multipart/form-data và boundary dùng để làm gì), Content-Length và mã trạng thái. Backend đang lắng nghe ở địa chỉ IP và cổng nào (kiểm tra bằng ss -ltnp)?

1. **Kiến thức nền.** Client mở kết nối TCP đến server rồi gửi HTTP request. Request có dòng phương thức và đường dẫn, header và body. Response có mã trạng thái, header và body kết quả.
2. **Thuật ngữ.** `Request` là yêu cầu, `response` là phản hồi, `header` là dữ liệu mô tả, `body` là nội dung. `MIME type` là kiểu dữ liệu truyền. `Multipart` chia body thành các phần. `Boundary` là chuỗi phân cách. IP xác định địa chỉ giao tiếp, port xác định dịch vụ và socket là đầu giao tiếp do hệ điều hành quản lý.
3. **Nguyên lý.** `curl -F` tạo multipart với phần `file`. Parser đọc tham số boundary trong `Content-Type`, dùng các delimiter trong body để tách phần, rồi giao tệp cho FastAPI. `Content-Length` đếm byte toàn body multipart. `LISTEN` cho biết socket đang chờ kết nối, còn kết nối của client dùng một cổng nguồn tạm.
4. **Áp dụng.** FormData trong `frontend/src/api.js`, endpoint `/api/detect/image` và kiểm tra body trong `backend/main.py`. Backend Local bind loopback 8000.
5. **Lệnh thực nghiệm.** Thực hiện khi Backend Local đã chạy và tệp mẫu còn ở `results/`.

```bash
cp results/20233703_test.jpg results/test.jpg
(cd results && curl -v -F "file=@test.jpg" http://localhost:8000/api/detect/image > week1-image.json)
ss -ltnp '( sport = :8000 )'
```

6. **Đọc output.** Dòng curl bắt đầu bằng `>` là dữ liệu gửi, dấu `<` là dữ liệu trả. Đọc `POST /api/detect/image HTTP/1.1`, `Content-Type: multipart/form-data; boundary=…`, `Content-Length: 137617` và mã cuối `200 OK`. Ảnh có 137419 byte, phần bao multipart trong lượt này chiếm thêm 198 byte. Trong `ss`, đọc `Local Address:Port`.
7. **Minh chứng thực tế · đã kiểm chứng.** Uvicorn chạy thật trong Ubuntu WSL2, nghe `127.0.0.1:8000`, PID 462 ở lượt đo. Curl trả 200 và 5 phát hiện. [Curl](network/evidence/week1/01-wsl-curl.txt) · [Socket](network/evidence/week1/01-wsl-ss.txt) · [Log server](network/evidence/week1/01-wsl-uvicorn.log)
8. **Kết luận.** HTTP mang ảnh qua multipart và trả JSON. Socket loopback của Backend nằm ở cổng 8000.
9. **Vấn đáp.** Vì sao header `Content-Length` lớn hơn kích thước ảnh? Hãy chỉ ra header của HTTP message và header riêng của phần tệp.

### T1.2. Origin khác nhau và hành vi CORS

> 2. Frontend chạy ở http://localhost:5173, backend ở http://localhost:8000. Vì sao đây là hai origin khác nhau? Tạm tắt CORS, chụp lỗi trong DevTools, và giải thích vì sao server vẫn trả 200 mà trình duyệt vẫn báo lỗi.

1. **Kiến thức nền.** Trình duyệt dùng Same-Origin Policy để hạn chế JavaScript đọc phản hồi từ origin khác.
2. **Thuật ngữ.** `Origin` gồm scheme, hostname và port. `CORS` là Cross-Origin Resource Sharing, cơ chế khai báo quyền đọc chéo origin. `Access-Control-Allow-Origin` là header trả về xác định origin được quyền đọc.
3. **Nguyên lý.** Cổng 5173 và 8000 tạo hai origin. POST FormData thông thường có thể được gửi trực tiếp. Backend có thể xử lý và gửi HTTP 200, nhưng nếu thiếu header cho phép, trình duyệt từ chối giao response cho JavaScript.
4. **Áp dụng.** Vite chạy 5173, `fetch` gọi 8000 và FastAPI dùng `FRONTEND_ORIGIN` trong `backend/main.py`.
5. **Lệnh thực nghiệm.** Trong Bash, khởi động Backend thử nghiệm bằng lệnh dưới đây. Giữ Frontend ở `http://localhost:5173`, mở DevTools → Console và Network, rồi upload ảnh. Dừng Backend thử nghiệm và chạy lệnh thứ hai để khôi phục.

```bash
FRONTEND_ORIGIN='' YOLO_MODEL=.runtime/yolo11n.pt python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
FRONTEND_ORIGIN=http://localhost:5173 YOLO_MODEL=.runtime/yolo11n.pt python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

6. **Đọc output.** Đối chiếu dòng POST 200 của Uvicorn với Console báo thiếu `Access-Control-Allow-Origin`. Khi khôi phục, thấy đúng origin trong response và giao diện đọc được kết quả.
7. **Minh chứng thực tế · đã kiểm chứng.** DevTools ghi `net::ERR_FAILED 200 (OK)`. Backend có POST 200. Bật lại origin 5173, Edge đọc được kết quả. [DevTools](network/evidence/week1/cors-devtools.png) · [Log lúc tắt](network/evidence/week1/cors-disabled-uvicorn.log) · [Khôi phục](network/evidence/week1/cors-enabled-browser.json)
8. **Kết luận.** HTTP 200 mô tả kết quả xử lý của server. Quyền đọc response thuộc quyết định của trình duyệt.
9. **Vấn đáp.** Tại sao curl có thể đọc body của cùng response khi JavaScript bị chặn?

### T1.3. Tệp giả JPG và tệp vượt giới hạn

> 3. Gửi một file văn bản đổi đuôi thành .jpg, và một file vượt giới hạn. Backend trả mã nào (400, 413 hay 415)? Vì sao chọn mã đó?

1. **Kiến thức nền.** API kiểm tra cả kích thước và nội dung. Phần mở rộng do client đặt.
2. **Thuật ngữ.** `400 Bad Request` là yêu cầu không hợp lệ, `413 Content Too Large` là tải quá giới hạn và `415 Unsupported Media Type` là kiểu nội dung không được hỗ trợ.
3. **Nguyên lý.** Backend phát hiện văn bản giả JPG tại bước giải mã ảnh. Tệp vượt giới hạn bị chặn khi kiểm tra body hoặc phần file. `100 Continue` nếu có chỉ là phản hồi trung gian.
4. **Áp dụng.** `UploadLimit`, `file_bytes` và xử lý ảnh trong `backend/main.py`. Giới hạn Local mặc định 8 MiB mỗi tệp.
5. **Lệnh thực nghiệm.**

```bash
mkdir -p results
printf 'This is text\n' > results/fake.jpg
truncate -s 8388609 results/oversized.jpg
curl -i -F "file=@results/fake.jpg" http://localhost:8000/api/detect/image
curl -i -F "file=@results/oversized.jpg" http://localhost:8000/api/detect/image
curl -i http://localhost:8000/health
```

6. **Đọc output.** Xem mã cuối và JSON `detail`. Tệp giả trả 415. Tệp 8.388.609 byte lớn hơn mức 8.388.608 đúng một byte và trả 413. Health sau lỗi trả 200.
7. **Minh chứng thực tế · đã kiểm chứng.** [Response gốc cho ba request](network/evidence/week1/03-errors.txt)
8. **Kết luận.** Mã lỗi chỉ rõ lý do để client đổi tệp hoặc giảm dung lượng. Backend vẫn phục vụ sau khi từ chối.
9. **Vấn đáp.** Vì sao kiểm tra `.jpg` và `Content-Type: image/jpeg` chưa đủ?

### T1.4. Băng thông, thông lượng và thời gian upload

> 4. Ước tính thời gian upload một video 20 MB qua đường lên 10 Mb/s và 100 Mb/s (bỏ qua trễ lan truyền). So sánh với thời gian xử lý YOLO đo được trong response: phần nào chiếm nhiều thời gian hơn?

1. **Kiến thức nền.** Thời gian đưa L bit lên đường truyền tốc độ R là L/R. Tổng thời gian của yêu cầu còn có trễ truyền qua mạng, xử lý và tải phản hồi.
2. **Thuật ngữ.** `Bandwidth` là khả năng truyền danh định, `throughput` là tốc độ truyền hữu ích quan sát được, `latency` là độ trễ và `RTT` là thời gian khứ hồi.
3. **Nguyên lý.** 20 MB thập phân bằng 160 Mb. Tốc độ 10 Mb/s cho 16 giây, còn 100 Mb/s cho 1,6 giây. Các giá trị này bỏ qua overhead và trễ theo giả thiết đề bài.
4. **Áp dụng.** Endpoint video trả `processing_ms` của Backend sau khi nhận form. Số đó gồm các bước đọc frame, inference, vẽ và mã hóa kết quả.
5. **Lệnh thực nghiệm.**

```bash
curl -fsS -F "file=@results/week1-input.mp4" \
  -w 'elapsed_s=%{time_total} upload_bytes=%{size_upload}\n' \
  http://localhost:8000/api/detect/video -o results/week1-compare-video.json
python -c "import json; print(json.load(open('results/week1-compare-video.json'))['processing_ms'])"
```

6. **Đọc output.** Chia `processing_ms` cho 1000 để ra giây. `time_total` là thời gian tổng từ phía client. Phép tính 20 MB dùng tốc độ đề bài, không lấy tốc độ localhost để thay thế.
7. **Minh chứng thực tế · đã kiểm chứng.** Video mẫu 63.057 byte, 4 khung, 1 giây, có `processing_ms=651.95`. [Response Edge](network/evidence/week1/cors-enabled-browser.json) · [Phép tính](network/evidence/week1/04-upload-comparison.md)
8. **Kết luận.** Hai ước tính upload 20 MB đều dài hơn 0,652 giây xử lý mẫu. Với chính tệp mẫu, upload lý tưởng khoảng 0,050 giây và 0,005 giây, nên xử lý dài hơn. Dự án hiện từ chối tệp 20 MB ở cấu hình Local, nên chưa đo xử lý video 20 MB.
9. **Vấn đáp.** Vì sao một đường lên 100 Mb/s không tương đương truyền 100 MB mỗi giây?

## Tuần 2. Docker và Docker Compose

Phép đo đã chạy trên Docker Engine 29.1.3 tạm trong namespace mạng riêng của Ubuntu WSL2. Lệnh quan sát bridge và iptables chạy trong namespace Engine này. Trước khi tái lập, dùng `docker context inspect`, `docker info` và `ip link` để xác định đúng host Linux của daemon. Docker Desktop có thể đặt bridge trong môi trường Linux riêng ngoài distro Ubuntu đang mở. [Thông tin môi trường](network/evidence/week2/00-environment.txt)

### T2.1. Bridge, subnet, gateway và IP

> 1. Chạy docker network inspect cho mạng của project. Ghi lại subnet, gateway và địa chỉ IP của từng container. Subnet này thuộc dải địa chỉ private nào? Vì sao hai máy khác nhau có thể có container trùng địa chỉ mà không xung đột?

1. **Kiến thức nền.** Docker cho mỗi container namespace mạng riêng. Hai đầu veth kết nối namespace container với bridge chung của dự án.
2. **Thuật ngữ.** `Bridge` là cầu chuyển khung lớp 2, `subnet` là mạng con, `gateway` là cửa ngõ đi ra ngoài mạng con, `private IP` là địa chỉ dành cho mạng riêng. `CIDR` như `/16` chỉ độ dài prefix bằng bit.
3. **Nguyên lý.** Docker IPAM cấp địa chỉ cùng prefix. Các máy hoặc namespace định tuyến riêng có thể dùng lại IP private. Nếu nối các mạng chồng lấn, cần xử lý xung đột định tuyến.
4. **Áp dụng.** `compose.yaml` đặt Frontend và Backend trong mạng bridge `yolo-web_app`.
5. **Lệnh thực nghiệm.**

```bash
docker network inspect yolo-web_app
```

6. **Đọc output.** Tìm `Driver`, `IPAM.Config[].Subnet`, `Gateway`, rồi đối chiếu `Containers`, `Name` và `IPv4Address`. Dải 172.18.0.0/16 nằm trong khối private 172.16.0.0/12.
7. **Minh chứng thực tế · đã kiểm chứng.** Bridge `br-7b981caab73d`, subnet 172.18.0.0/16, gateway 172.18.0.1, Backend 172.18.0.2, Frontend 172.18.0.3. [Network inspect](network/evidence/week2/01-network-inspect.json) · [Bridge và socket](network/evidence/week2/03-services.txt)
8. **Kết luận.** Hai container dùng chung subnet riêng. Những địa chỉ này có thể thay đổi khi tái tạo mạng.
9. **Vấn đáp.** Khi Frontend gửi đến IP Backend trong cùng subnet, khi nào cần gateway?

### T2.2. Docker DNS và localhost trong container

> 2. Trong container frontend, chạy getent hosts backend và xem /etc/resolv.conf. Tên backend được phân giải thành địa chỉ nào, bởi DNS server nào? Vì sao gọi http://localhost:8000 từ bên trong container frontend lại thất bại?

1. **Kiến thức nền.** Mỗi namespace có loopback riêng. Docker cung cấp phân giải theo tên service trên mạng bridge do dự án tạo.
2. **Thuật ngữ.** `Resolver` là bộ phân giải tên, `nameserver` là địa chỉ DNS mà resolver sử dụng, `localhost` chỉ máy hoặc namespace hiện tại.
3. **Nguyên lý.** Bộ phân giải trong Frontend hỏi DNS nhúng `127.0.0.11` về `backend`. Docker trả địa chỉ endpoint trên mạng chung. Truy cập loopback của Frontend đi đến stack mạng của chính Frontend.
4. **Áp dụng.** Nginx trong `frontend/nginx.conf.template` dùng tên `backend:8000` và Docker DNS.
5. **Lệnh thực nghiệm.**

```bash
docker compose exec frontend getent hosts backend
docker compose exec frontend cat /etc/resolv.conf
docker compose exec frontend curl -fsS http://backend:8000/health
docker compose exec frontend curl -fsS --max-time 4 http://localhost:8000/health
```

6. **Đọc output.** Dòng `getent` đưa IP và tên. Dòng `nameserver` xác định resolver nhúng. So sánh JSON health với lỗi kết nối ở loopback.
7. **Minh chứng thực tế · đã kiểm chứng.** `backend` trả 172.18.0.2, resolver là 127.0.0.11. Health qua tên service trả `{"status":"ok"}`, qua localhost:8000 bị từ chối. [Log DNS](network/evidence/week2/02-dns.txt)
8. **Kết luận.** Tên service là điểm tham chiếu ổn định cho Nginx trong khi địa chỉ container có thể đổi.
9. **Vấn đáp.** Tại sao 127.0.0.11 cũng thuộc loopback mà resolver Docker vẫn biết IP container khác?

### T2.3. React, Nginx và reverse proxy cùng origin

> 3. Code React chạy ở đâu: trong container frontend hay trong trình duyệt của người dùng? Từ đó giải thích vì sao cần nginx chuyển tiếp /api/ tới backend, và vì sao cách này làm mất lỗi CORS khi chạy cục bộ.

1. **Kiến thức nền.** Nơi build JavaScript, nơi phục vụ file và nơi thực thi JavaScript là các vai trò khác nhau.
2. **Thuật ngữ.** `Build` tạo bundle, `static assets` là các file được phục vụ sẵn, `reverse proxy` là máy chủ nhận yêu cầu thay cho dịch vụ phía sau.
3. **Nguyên lý.** Node build React. Nginx phục vụ bundle cho trình duyệt. Trình duyệt chạy bundle và gọi đường dẫn tương đối `/api/…` trên origin 8080. Nginx mở kết nối thứ hai đến Backend. CORS kiểm soát quyền đọc ở trình duyệt, còn kết nối Nginx đến Backend chạy ở phía máy chủ.
4. **Áp dụng.** `frontend/Dockerfile` có hai stage, `frontend/src/api.js` dùng API tương đối và `frontend/nginx.conf.template` định tuyến `/api/`.
5. **Lệnh thực nghiệm.** Mở trang 8080 trong trình duyệt và xem cột Request URL ở DevTools. Có thể đối chứng bằng hai request ghi dưới đây.

```bash
curl -i http://localhost:8080/
curl -v -F "file=@results/20233703_test.jpg" http://localhost:8080/api/detect/image -o results/week2-image.json
```

6. **Đọc output.** Cả GET HTML và POST ảnh dùng điểm vào 8080. Trong capture backend, POST lại kết nối từ IP Frontend đến Backend cổng 8000. Điều đó xác nhận proxy mở một kết nối khác.
7. **Minh chứng thực tế · đã kiểm chứng.** [Build multi-stage](network/evidence/week2/build.txt) · [GET trang và kiểm tra cổng](network/evidence/week2/03-services.txt) · [Curl qua Nginx](network/evidence/week2/05-curl.txt) · [Gói phía upstream](network/evidence/week2/05-packets.tsv)
8. **Kết luận.** Trình duyệt chỉ cần origin 8080, địa chỉ `backend:8000` được dùng nội bộ bởi Nginx.
9. **Vấn đáp.** Nếu nhúng `http://backend:8000` vào bundle cho người dùng, vì sao có thể lỗi ngay ở bước DNS?

### T2.4. Port mapping, DNAT và bind loopback

> 4. Chạy docker compose ps và sudo iptables -t nat -L -n. Tìm luật DNAT ứng với cổng 8080 đã publish và so sánh với bảng NAT/PAT trong bài giảng. Tạm đổi backend sang lắng nghe 127.0.0.1: health check có còn qua không? Giải thích bằng ss -ltnp trong container.

1. **Kiến thức nền.** IP/cổng nội bộ của container chỉ được truy cập từ bên ngoài qua đường đi được cấu hình. Địa chỉ bind quyết định giao diện nào có socket nhận.
2. **Thuật ngữ.** `NAT` là chuyển đổi địa chỉ, `PAT` là ánh xạ có dùng số cổng, `DNAT` đổi đích gói, `port forwarding` là chuyển kết nối cổng công bố đến dịch vụ phía trong.
3. **Nguyên lý.** Docker ghi luật đích 8080 chuyển đến IP Frontend cổng 80. Connection tracking áp ánh xạ ngược cho phản hồi. Bind `127.0.0.1` chỉ nhận trên loopback của Backend, nên health nội bộ có thể qua trong khi Nginx gửi đến IP bridge và bị từ chối.
4. **Áp dụng.** Frontend publish `8080:80`, Backend dùng `UVICORN_HOST` và health check container thực hiện trên 127.0.0.1.
5. **Lệnh thực nghiệm.** Dùng Bash ở host Engine Linux dùng backend firewall iptables. Lệnh Compose cuối khôi phục cấu hình dự án.

```bash
docker compose ps
sudo iptables -t nat -L -n
sudo iptables -t nat -L DOCKER -n -v
UVICORN_HOST=127.0.0.1 docker compose up -d --no-deps --force-recreate --wait backend
docker compose ps
docker compose exec backend ss -ltnp
curl -i -F "file=@results/20233703_test.jpg" http://localhost:8080/api/detect/image
docker compose up -d --no-deps --force-recreate --wait backend
docker compose exec backend ss -ltnp
curl -i -F "file=@results/20233703_test.jpg" http://localhost:8080/api/detect/image -o results/week2-restored.json
```

6. **Đọc output.** Tìm `tcp dpt:8080 to:172.18.0.3:80`. Kiểm tra `healthy` đi cùng socket `127.0.0.1:8000`, rồi đối chiếu 502 qua Nginx. Sau khôi phục thấy `0.0.0.0:8000` và HTTP 200.
7. **Minh chứng thực tế · đã kiểm chứng.** Bộ đếm DNAT tăng khi gọi cổng 8080 qua IP tap của Engine. Thí nghiệm loopback đã khôi phục xong. [Luật NAT](network/evidence/week2/04-nat.txt) · [Log bind và restore](network/evidence/week2/04-bind-experiment.txt)
8. **Kết luận.** Health check bên trong container và khả năng chạm tới listener từ container khác đo hai đường đi khác nhau.
9. **Vấn đáp.** `8000/tcp` trong cột PORTS khác `0.0.0.0:8080->80/tcp` ra sao?

### T2.5. Bắt TCP và HTTP trên bridge

> 5. Bắt gói trên interface bridge của mạng Docker (sudo tcpdump -i br-\<id\> -w week2.pcapng) trong lúc upload một ảnh. Trong Wireshark, chỉ ra: truy vấn DNS cho tên backend (nếu có), bắt tay TCP giữa nginx và backend, HTTP POST chứa ảnh và response JSON. File này dùng lại trong phần phân tích mạng ở Tuần 3.

1. **Kiến thức nền.** Một lượt upload qua Nginx có kết nối phía trình duyệt và kết nối TCP phía upstream. Capture bridge tập trung vào upstream.
2. **Thuật ngữ.** `SYN` mở kết nối, `SYN-ACK` phản hồi đồng bộ, `ACK` xác nhận. `TCP stream` là luồng byte, `reassembly` là ghép các segment. PCAPNG là định dạng lưu capture.
3. **Nguyên lý.** Bridge thấy các gói đi giữa IP hai container. HTTP ở chặng này truyền dạng rõ. TShark/Wireshark ghép các segment để giải mã POST và response. DNS nhúng có thể ở loopback, ngoài filter TCP 8000.
4. **Áp dụng.** Nginx chuyển upload sang FastAPI qua IP bridge của Backend cổng 8000.
5. **Lệnh thực nghiệm.** Xác minh interface thực sự tồn tại trong namespace Engine. Từ `docker network inspect` lấy `FRONT_IP` và `BACK_IP`, rồi bắt chỉ cặp IP/cổng của ứng dụng.

```bash
BRIDGE="br-$(docker network inspect -f '{{slice .Id 0 12}}' yolo-web_app)"
ip link show "$BRIDGE"
sudo tcpdump -i "$BRIDGE" -nn -s 0 -U -w week2-bridge.pcap "tcp port 8000 and host $FRONT_IP and host $BACK_IP"
# Ở terminal khác, upload rồi dừng tcpdump bằng Ctrl+C.
curl -v -F "file=@results/20233703_test.jpg" http://localhost:8080/api/detect/image -o results/week2-image.json
editcap -F pcapng week2-bridge.pcap network/week2.pcapng
capinfos -t -c network/week2.pcapng
```

6. **Đọc output.** Wireshark chọn Decode As → HTTP cho 8000. Khung 1–3 lần lượt SYN, SYN-ACK, ACK giữa 172.18.0.3:51078 và 172.18.0.2:8000. Tên tệp nằm ở khung 6. POST được ghép tại khung 18, JSON 200 tại khung 51. Kiểm tra theo `tcp.stream` nếu tái lập.
7. **Minh chứng thực tế · đã kiểm chứng.** Capture có 54 gói, kernel không báo drop. Trace riêng trên loopback Frontend ghi DNS A `backend.` → 172.18.0.2. [PCAPNG](network/week2.pcapng) · [Thông tin capture](network/evidence/week2/05-capture.txt) · [TShark](network/evidence/week2/05-packets.tsv) · [Kiểm tra lại 54 khung, 0 khung ngoài cặp TCP](network/evidence/week2/05-recheck.txt) · [Log DNS riêng](network/evidence/week2/05-dns-capture.txt)
8. **Kết luận.** Bridge capture chứng minh TCP và HTTP giữa proxy và Backend. DNS được chứng minh bằng trace loopback riêng.
9. **Vấn đáp.** Vì sao khung chứa tên tệp và khung Wireshark hiển thị POST hoàn chỉnh có thể khác nhau?

## Tuần 3. Cloud và demo

```mermaid
flowchart LR
    GitHub["GitHub · nhánh main"] -->|"Git & sự kiện deploy · HTTPS 443"| Render["Render build"]
    Render --> Static["Static Site · CDN"]
    Render --> Edge["Docker Web Service · Render edge"]
    Browser["Trình duyệt"] -->|"GET HTML/JS · HTTPS 443"| Static
    Browser -->|"POST multipart /api · HTTPS 443"| Edge
    Edge -->|"HTTP · PORT 10000 mặc định"| Backend["FastAPI / Uvicorn"]
    Backend -->|"Gọi trong cùng tiến trình"| YOLO["YOLO11n CPU"]
```

**Nghiệm thu ngày 24/12/2026.** [Frontend](https://visiondetect-web.onrender.com) trả 200 và [Backend health](https://visiondetect-api.onrender.com/health) trả 200 với `{"status":"ok"}`. Các kết quả dưới đây thu từ Windows và Ubuntu WSL2. Các đoạn phương pháp ở sau dùng để tái lập. Xem [hướng dẫn triển khai](docs/DEPLOY_RENDER.md).

| Câu | Quan sát và diễn giải |
|---|---|
| 1 · DNS | `Resolve-DnsName` cho cả hai hostname trả CNAME qua `gcp-us-west1-1.origin.onrender.com` rồi `gcp-us-west1-1.origin.onrender.com.cdn.cloudflare.net` với TTL quan sát 95 giây, tiếp đến A `216.24.57.16` và `216.24.57.18` với TTL 145 giây. Chuỗi CDN và header `Server: cloudflare` cho thấy IP công khai thuộc tầng edge. Chuỗi DNS này không xác định region của container. TTL là thời gian còn lại tại resolver lúc đo. |
| 2 · TLS | `curl -v` thương lượng HTTP/1.1 qua ALPN. Chứng chỉ `CN=onrender.com`, issuer Google Trust Services WE1, hiệu lực 2026-11-19 21:53:13 đến 2027-02-17 22:53:10 UTC. Python `ssl` xác nhận TLS 1.3 và `TLS_AES_256_GCM_SHA384`. Với kết nối mới qua TCP và full handshake TLS 1.3, khoảng 2 RTT trước byte HTTP đầu tiên, gồm một RTT TCP và một RTT TLS, bỏ qua DNS và thời gian xử lý. |
| 3 · CORS | OPTIONS với `Origin: https://visiondetect-web.onrender.com` trả 200, `Access-Control-Allow-Origin` trùng origin, `Access-Control-Allow-Methods: GET, POST` và max-age 600. Origin thử `https://invalid.example` trả 400 `Disallowed CORS origin`, thiếu header Allow-Origin. Hai hostname là hai origin. Docker dùng cùng origin nhờ Nginx. Edge DevTools Protocol cũng ghi nhận OPTIONS 200 với `Access-Control-Request-Headers: content-type`. |
| 4 · Timing | Hai mẫu liên tiếp lần lượt có `namelookup/connect/appconnect/starttransfer/total` là `0.069408/0.099893/0.269476/0.488798/0.493749` và `0.007551/0.244325/0.291013/0.376971/0.377017` giây. DNS/TCP/TLS/chờ byte đầu tách bằng hiệu giữa các mốc lần lượt là 69,4/30,5/169,6/219,3 ms và 7,6/236,8/46,7/86,0 ms. Chưa xác nhận mẫu đầu sau lúc Render ngủ. Cần đo lại một cặp có trạng thái nghỉ được kiểm chứng. |
| 5 · Giới hạn | JPG giả trả 415. Ảnh thử 8 MiB + 1 byte và MP4 8 giây trả 413 với JSON `detail` của ứng dụng. Video 8 giây có header `x-render-origin-server: uvicorn` và JSON trùng nhánh validate trong [Backend](backend/main.py#L194), dù response đi qua Cloudflare. Video 4 giây trả 200; tệp giả 4 MiB + 1 byte trả 415 ở bước kiểm tra nội dung. Dashboard/log cần đối chiếu để ghi giới hạn chính xác hiện hành. |
| 6 · PCAPNG | [Capture Tuần 3](network/week3.pcapng) gồm 386 gói trên `eth0` WSL2. Khung 1–2 là truy vấn và phản hồi DNS `visiondetect-api.onrender.com` qua `1.1.1.1:53`; khung 3–5 là bắt tay TCP từ `172.19.11.49:49357` tới `216.24.57.16:443`; khung 6 là ClientHello có SNI, khung 8 là ServerHello. Upload HTTP 200 với 137.735 byte body multipart, ảnh `20233703_test.jpg`, 5 phát hiện và 791,18 ms xử lý YOLO. Tên ảnh lấy từ lệnh upload phía client. Trên đường truyền, có thể quan sát DNS thường, IP/cổng, SNI trong phiên này, kích thước và thời điểm gói. HTTP POST, tên ảnh và JSON nằm trong TLS; chúng đọc được trực tiếp trong capture Docker HTTP Tuần 2. |

Kiểm tra phạm vi bằng TShark trên bản đã nộp trả về 0 dòng ngoài truy vấn DNS và luồng TCP upload:

```bash
tshark -r network/week3.pcapng \
  -Y 'not (dns.qry.name == "visiondetect-api.onrender.com" or (ip.addr == 216.24.57.16 and tcp.port == 49357 and tcp.port == 443))' \
  -T fields -e frame.number
```

Xem [trích log nghiệm thu](network/evidence/final/prompt07.txt). Để chụp preflight trong Edge, mở Frontend, nhấn F12, vào **Network**, bật **Preserve log**, rồi chạy lệnh `fetch` ở câu T3.3 trong **Console**. Lọc theo `method:OPTIONS`, chọn request có `cors_lab` và chụp **Headers** với `Origin`, `Access-Control-Request-Method` và `Access-Control-Allow-Origin`.

Sau khi deploy, điền URL tại đây trong shell Bash. Dùng hostname thực tế để quan sát DNS, SNI và chứng chỉ.

```bash
FRONT_ORIGIN='https://visiondetect-web.onrender.com'
BACK_ORIGIN='https://visiondetect-api.onrender.com'
FRONT_HOST=${FRONT_ORIGIN#https://}
BACK_HOST=${BACK_ORIGIN#https://}
mkdir -p network/evidence/week3
```

### T3.1. DNS công khai, A, CNAME và TTL

> 1. Chạy dig cho tên miền của frontend và của backend. Mỗi tên miền trả về bản ghi loại gì (A hay CNAME), TTL bao nhiêu? Địa chỉ IP trả về là của container hay của proxy của nền tảng? Làm sao biết?

1. **Kiến thức nền.** DNS phân giải hostname trước khi trình duyệt mở kết nối. Hạ tầng có thể công bố địa chỉ edge hoặc proxy và giữ địa chỉ container ở phía sau.
2. **Thuật ngữ.** `A record` ánh xạ tên sang IPv4, `AAAA` sang IPv6, `CNAME` là tên bí danh trỏ sang tên khác. `TTL` là thời gian cache tính theo giây. `Recursive resolver` tra cứu và có thể trả kết quả đã cache.
3. **Nguyên lý.** Resolver theo chuỗi CNAME để tìm bản ghi địa chỉ. TTL nhận được từ cache thường là thời gian còn lại. Một truy vấn tên có thể không tạo packet từ trình duyệt nếu cache đã có.
4. **Áp dụng.** Frontend là Static Site/CDN, Backend là URL công khai của Render trước web service. Uvicorn dự kiến nghe `PORT` bên trong hạ tầng.
5. **Lệnh thực nghiệm.**

```bash
for host in "$FRONT_HOST" "$BACK_HOST"; do
  for type in A CNAME AAAA; do
    dig "$host" "$type" +noall +answer +comments
  done
done | tee network/evidence/week3/01-dns.txt
curl -sS -o /dev/null -w 'remote_ip=%{remote_ip} remote_port=%{remote_port}\n' "$BACK_ORIGIN/health"
```

6. **Đọc output.** Trong ANSWER, các cột thường là tên, TTL, lớp IN, loại và giá trị. Ghi toàn bộ chuỗi alias và IP mà curl thực sự kết nối, rồi đối chiếu hostname cấp trên Dashboard và tài liệu định tuyến của nền tảng. Bản ghi DNS riêng lẻ không xác định được tiến trình nào trực tiếp chạy Uvicorn.
7. **Minh chứng thực tế.** Hai hostname, TTL và IP được ghi trong bảng nghiệm thu Tuần 3. [Render Web Services](https://render.com/docs/web-services) · [Render Static Sites](https://render.com/docs/static-sites)
8. **Kết luận.** Hai hostname phân giải đến tầng edge công khai.
9. **Vấn đáp.** Tại sao hai resolver trả cùng địa chỉ nhưng TTL khác nhau?

### T3.2. TCP, TLS, chứng chỉ và ALPN

> 2. Chạy curl -v https://\<backend\>/health. Ghi lại phiên bản TLS, bộ mã, tổ chức cấp chứng chỉ, thời hạn chứng chỉ và giao thức HTTP được thương lượng (ALPN). Cần bao nhiêu vòng RTT trước khi byte HTTP đầu tiên được gửi?

1. **Kiến thức nền.** HTTPS bảo vệ HTTP bằng TLS. Khi thử HTTPS trên TCP, kết nối TCP mới được thiết lập trước rồi mới thương lượng TLS.
2. **Thuật ngữ.** `Certificate` gắn tên miền với khóa công khai, `CA` ký chứng chỉ, `SNI` cho biết tên muốn truy cập, `ALPN` thương lượng giao thức như h2 hoặc HTTP/1.1. `Cipher suite` mô tả bộ thuật toán của phiên TLS. `RTT` là độ trễ khứ hồi.
3. **Nguyên lý.** Sau SYN, SYN-ACK, ACK, client gửi ClientHello. Thực hiện một kết nối TCP mới, TLS 1.3 đầy đủ, không HelloRetryRequest và không 0-RTT tốn khoảng một RTT cho TCP và một RTT cho TLS trước khi gửi byte HTTP đầu. Tái sử dụng kết nối, phiên TLS, TLS khác phiên bản và mạng thực tế có thể đổi số vòng.
4. **Áp dụng.** Đường đo là máy sinh viên đến URL HTTPS của Backend. Edge xử lý TLS, còn ứng dụng trả `/health`.
5. **Lệnh thực nghiệm.** Dùng curl hỗ trợ HTTP/2 nếu muốn quan sát thương lượng h2 mà vẫn dùng TCP. Nếu curl không hỗ trợ HTTP/2, bỏ cờ đó và dùng `--http1.1`.

```bash
curl -v --http2 "$BACK_ORIGIN/health" 2>network/evidence/week3/02-curl-tls.txt
openssl s_client -connect "$BACK_HOST:443" -servername "$BACK_HOST" \
  -alpn h2,http/1.1 -verify_hostname "$BACK_HOST" -verify_return_error -showcerts </dev/null \
  >network/evidence/week3/02-openssl.txt 2>&1
openssl x509 -in network/evidence/week3/02-openssl.txt -noout -subject -issuer -dates
```

6. **Đọc output.** Tìm phiên bản TLS và cipher, `issuer`, `notBefore`/`notAfter` và `ALPN`. Ưu tiên curl để kết luận HTTP thực sự dùng giao thức gì. So sánh hostname với SAN nếu cần. Không dùng `-k` khi đo xác thực.
7. **Minh chứng thực tế.** Phiên bản TLS, cipher, CA, hạn chứng chỉ và ALPN được ghi trong bảng nghiệm thu Tuần 3. [TLS 1.3 RFC 8446](https://www.rfc-editor.org/rfc/rfc8446.html)
8. **Kết luận.** Hai RTT là dự đoán có giả thiết. Phiên bản, CA, thời hạn, cipher và ALPN vẫn cần đo.
9. **Vấn đáp.** SNI và ALPN giúp server trả lời hai câu hỏi khác nhau như thế nào?

### T3.3. CORS preflight khi tách Static Site và API

> 3. Ở Tuần 2, nginx làm mất lỗi CORS. Vì sao trên cloud lại cần cấu hình CORS? Chụp request preflight OPTIONS và các header Access-Control-* trong DevTools.

1. **Kiến thức nền.** Tuần 2 dùng Nginx để giữ origin chung. Cloud dự kiến dùng hai hostname HTTPS, nên JavaScript của Static Site truy cập API chéo origin.
2. **Thuật ngữ.** `Preflight` là lượt hỏi quyền trước request chính. `Access-Control-Request-Method` và `Access-Control-Request-Headers` mô tả request dự kiến. `Access-Control-Allow-*` là quyền server cho.
3. **Nguyên lý.** POST FormData thông thường có thể không tạo OPTIONS. Để thử preflight có chủ đích, gửi POST mang `Content-Type: application/json`. OPTIONS được gửi trước nếu chưa có kết quả preflight hợp lệ trong cache. POST JSON sau đó có thể trả 422 vì endpoint yêu cầu multipart.
4. **Áp dụng.** `FRONTEND_ORIGIN` ở Backend phải đúng HTTPS origin của Static Site. `VITE_API_URL` đưa URL API công khai vào Frontend.
5. **Lệnh thực nghiệm.** Mở DevTools → Network tại Static Site thật. Trong Console, thay URL rồi chạy dòng JavaScript. Dùng query riêng để phân biệt lượt thử. Curl dưới đây là đối chứng trực tiếp, không thay cho ảnh DevTools.

```javascript
fetch('https://visiondetect-api.onrender.com/api/detect/image?cors_lab=' + Date.now(), {
  method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}'
})
```

```bash
curl -i -X OPTIONS -H "Origin: $FRONT_ORIGIN" \
  -H 'Access-Control-Request-Method: POST' -H 'Access-Control-Request-Headers: content-type' \
  "$BACK_ORIGIN/api/detect/image"
```

6. **Đọc output.** Trong request OPTIONS, đọc `Origin` và các header Request. Trong response, kiểm tra `Allow-Origin` trùng đúng origin Frontend, quyền POST và content-type. Chụp tab Headers của OPTIONS. Cuối cùng upload FormData từ giao diện bằng ảnh thật để xác nhận luồng bình thường.
7. **Minh chứng thực tế.** Curl và sự kiện Network của Edge ghi nhận OPTIONS trên Cloud. [Log nghiệm thu](network/evidence/final/prompt07.txt) · [CORS Local](network/evidence/week1/cors-devtools.png)
8. **Kết luận.** API cấp quyền cho origin HTTPS của Frontend. Có thể chụp thêm ảnh panel Headers để trình bày trong demo.
9. **Vấn đáp.** Tại sao không thấy OPTIONS khi upload FormData không tự đặt header tùy chỉnh?

### T3.4. Cold start, warm request và các mốc curl

Trước khi đo, đóng tab ứng dụng và dừng các request thăm dò Backend. Khi Dashboard/Logs cho thấy dịch vụ đã ngủ, chạy hai lượt liên tiếp trong PowerShell và lưu cả hai dòng cùng thời điểm đánh thức:

```powershell
1..2 | ForEach-Object {
    curl.exe -sS --max-time 180 -o NUL -w "HTTP=%{http_code} DNS=%{time_namelookup} CONNECT=%{time_connect} TLS=%{time_appconnect} TTFB=%{time_starttransfer} TOTAL=%{time_total}\n" https://visiondetect-api.onrender.com/health
}
```

Nếu lượt đầu trả trang chờ hoặc trạng thái khác 200, ghi riêng rồi tiếp tục đến khi health trả JSON `{"status":"ok"}`. Lượt warm là lần gọi ngay sau khi health đã sẵn sàng.

> 4. Đo thời gian bằng curl -o /dev/null -s -w "%{time_namelookup} %{time_connect} %{time_appconnect} %{time_starttransfer} %{time_total}\n" cho một request /health sau khi dịch vụ nghỉ lâu và cho một request ngay sau đó. Tách thời gian DNS, TCP, TLS và thời gian chờ server. Khởi động nguội làm chậm ở giai đoạn nào?

1. **Kiến thức nền.** DNS, mở kết nối, thương lượng TLS và đợi server là các giai đoạn khác nhau. Cold start xuất hiện khi instance phải khởi động và nạp mô hình.
2. **Thuật ngữ.** `Cold start` là khởi động nguội, `warm request` là yêu cầu khi dịch vụ đã sẵn sàng. `TTFB` là thời gian tính từ đầu request đến byte phản hồi đầu tiên.
3. **Nguyên lý.** Các mốc curl là thời gian tích lũy. Kỳ vọng cold start chủ yếu kéo dài thời gian sau bắt tay nếu CDN/proxy đã tiếp nhận kết nối. Dịch vụ có thể trả trang chờ trước khi Backend trả JSON, nên cần phân biệt các mốc của proxy và ứng dụng.
4. **Áp dụng.** Render Free có thể ngủ sau thời gian rỗi. Uvicorn chỉ phục vụ health của app sau khi lifespan hoàn tất nạp YOLO.
5. **Lệnh thực nghiệm.** Để dịch vụ rỗi theo điều kiện gói Free. Chạy một lần và lặp ngay khi lần đầu đã trả JSON health. Mỗi lệnh là một tiến trình curl mới. Giữ cả body và header để nhận diện trang chờ.

```bash
for phase in cold warm; do
  curl -sS --http1.1 --max-time 180 \
    -D "network/evidence/week3/04-$phase-headers.txt" \
    -o "network/evidence/week3/04-$phase-body.txt" \
    -w "$phase %{http_code} %{time_namelookup} %{time_connect} %{time_appconnect} %{time_starttransfer} %{time_total}\n" \
    "$BACK_ORIGIN/health" | tee -a network/evidence/week3/04-time.txt
  # Nếu lần cold trả trang chờ, lưu lần đó rồi đợi JSON health trước khi đo warm.
  if [ "$phase" = cold ] && ! grep -Eq '"status"[[:space:]]*:[[:space:]]*"ok"' network/evidence/week3/04-cold-body.txt; then
    ready=0
    for attempt in $(seq 1 15); do
      if curl -fsS --max-time 5 "$BACK_ORIGIN/health" | grep -Eq '"status"[[:space:]]*:[[:space:]]*"ok"'; then
        ready=1
        break
      fi
      sleep 5
    done
    if [ "$ready" -ne 1 ]; then
      printf 'Backend chưa sẵn sàng, kiểm tra Logs trước khi đo warm.\n' >&2
      break
    fi
  fi
done
```

6. **Đọc output.** DNS = `namelookup`, TCP = `connect − namelookup`, TLS = `appconnect − connect`, chờ byte đầu sau TLS = `starttransfer − appconnect`, nhận nốt body = `total − starttransfer`. Khoảng chờ gồm cả thời gian gửi GET, truyền qua mạng, proxy và Backend. Chỉ so sánh khi hiểu mỗi body là JSON health hay trang chờ.
7. **Minh chứng thực tế.** Đã tách các pha của hai lần gọi HTTPS liền nhau. Cần xác nhận instance ngủ từ Dashboard/Logs trước khi lấy mẫu cold. Số 34 giây là lần khởi động container cục bộ có mô phỏng quota. [Log Docker](network/evidence/cloud-preflight/runtime.txt) · [Render Free](https://render.com/docs/free) · [Định nghĩa mốc curl](https://curl.se/docs/manpage.html)
8. **Kết luận.** Chưa có phép so sánh cold–warm thực trên Cloud. Khi đo, xác định phần tăng lớn nhất bằng hiệu các mốc thay vì nhìn riêng tổng thời gian.
9. **Vấn đáp.** Cùng TTFB tăng 30 giây, cách nào phân biệt chậm ở DNS và chậm ở khởi động service?

### T3.5. Giới hạn tải, lỗi ứng dụng và lỗi proxy

> 5. Upload một file vượt giới hạn và một video dài hơn mức cho phép. Ghi lại mã trạng thái. Mã đó do ứng dụng FastAPI hay do proxy của nền tảng trả về? Dựa vào đâu để biết (header, nội dung lỗi, log của backend)?

1. **Kiến thức nền.** Client, edge/proxy và FastAPI có thể áp giới hạn ở các điểm khác nhau. Cùng mã 413 có thể do nhiều tầng trả.
2. **Thuật ngữ.** `Upload limit` là giới hạn tệp hoặc body, `request timeout` là ngưỡng bên chờ dừng đợi, `access log` là nhật ký ghi nhận HTTP request đã tới dịch vụ.
3. **Nguyên lý.** Nếu FastAPI nhận request, có thể phân biệt qua JSON `detail` và access log cùng thời điểm. Proxy có thể từ chối trước khi chuyển upstream. Một header hoặc việc thiếu log đơn lẻ chưa đủ kết luận.
4. **Áp dụng.** Profile Cloud dự kiến 4 MiB/tệp và video tối đa 3 giây, 36 frame, 307.200 pixel mỗi frame. Dùng video 640×480, 8 FPS, 4 giây để riêng thời lượng vượt ngưỡng.
5. **Lệnh thực nghiệm.** Nếu thiếu mẫu video quá dài, dùng FFmpeg tạo từ video mẫu. Gửi hai request bằng curl để đi qua bước kiểm tra trước của UI. Lấy log Render cùng giờ.

```bash
truncate -s 4194305 results/cloud-oversized.jpg
ffmpeg -y -stream_loop -1 -i results/week1-input.mp4 -t 4 -r 8 -vf scale=640:480 -an results/cloud-too-long.mp4
curl -i --max-time 180 -F 'file=@results/cloud-oversized.jpg' "$BACK_ORIGIN/api/detect/image" | tee network/evidence/week3/05-upload-limit.txt
curl -i --max-time 180 -F 'file=@results/cloud-too-long.mp4' "$BACK_ORIGIN/api/detect/video" | tee network/evidence/week3/05-video-limit.txt
```

6. **Đọc output.** Lấy mã HTTP cuối, content type, header nhận dạng và `detail`. So khớp endpoint, thời điểm và status trong Logs. `curl --max-time 180` là giới hạn phép đo phía client. Lỗi hết thời gian ở client không tự chứng minh proxy đã trả HTTP 504.
7. **Minh chứng thực tế.** Bảng nghiệm thu ghi các phản hồi Cloud 413 và sự khác biệt với hồ sơ 3 giây/4 MiB. Bài Docker mô phỏng là phép đối chứng riêng. [Log mô phỏng](network/evidence/cloud-preflight/runtime.txt) · [Tài liệu timeout Render](https://render.com/articles/why-does-my-render-app-time-out-after-30-seconds)
8. **Kết luận.** Đối chứng xác nhận cơ chế FastAPI. Tầng sinh lỗi thực tế trên Internet chỉ kết luận sau khi có response và logs Cloud.
9. **Vấn đáp.** Nếu gặp 413 HTML từ edge và hoàn toàn không thấy request trong log ứng dụng, còn cần kiểm tra điều gì trước khi kết luận?

### T3.6. Bắt gói HTTPS trên TCP và so sánh với Docker

> 6. Bắt gói trên máy của mình (week3.pcapng) khi upload một ảnh lên bản cloud. Chỉ ra truy vấn DNS, bắt tay TCP, ClientHello (tìm tên miền trong SNI) và ServerHello. So sánh với week2.pcapng: ở bản cloud, người nghe lén trên đường đi còn thấy được những gì?

1. **Kiến thức nền.** TCP và một phần handshake TLS có thể quan sát trên đường truyền. TLS bảo vệ dữ liệu HTTP. HTTP/3 dùng QUIC trên UDP, nên lượt đo này dùng HTTPS trên TCP.
2. **Thuật ngữ.** `ClientHello` và `ServerHello` là các bản tin thương lượng ban đầu. `SNI` có thể hiện trong ClientHello thông thường. `ECH` có thể che hostname thật. `Application Data` là dữ liệu đã bảo vệ bởi TLS.
3. **Nguyên lý.** Chọn một TCP stream riêng cho lượt upload. DNS có thể đã cache, dùng giao thức DNS mã hóa, hoặc đi hướng khác. Một phép truy vấn tên có lọc riêng giúp thu DNS mà vẫn bảo đảm phạm vi. `--resolve` pin IP cho lượt curl và giữ hostname để gửi SNI và kiểm tra chứng chỉ.
4. **Áp dụng.** Upload thật tệp `20233703_test.jpg` lên Backend HTTPS. Chỉ bắt trên interface máy gửi và lọc cặp IP/cổng cho kết nối của ứng dụng.
5. **Lệnh thực nghiệm.** Lấy IPv4 thật từ câu T3.1, xác định `IFACE` từ `ip route get "$BACK_IP"` hoặc Wireshark. Chọn cổng client chưa dùng. Chạy tcpdump ở một terminal và curl ở terminal khác. Dừng capture sau khi upload kết thúc.

```bash
sudo tcpdump -i "$IFACE" -s 0 -U -w week3-tls.pcap \
  "host $BACK_IP and tcp port 443 and tcp port 55243"
curl -v --http1.1 --local-port 55243 --resolve "$BACK_HOST:443:$BACK_IP" \
  -F "file=@results/20233703_test.jpg" "$BACK_ORIGIN/api/detect/image" \
  -o results/week3-image.json 2>network/evidence/week3/06-curl-upload.txt
```

Nếu cần thu DNS riêng, đặt `DNS_IFACE`, `DNS_IP` và `SRC_IP` theo đường đi DNS trên máy. Hai lệnh dưới đây cần hai terminal. Nếu resolver ở loopback thì chọn loopback. Dừng capture DNS trước khi chuyển định dạng.

```bash
sudo tcpdump -i "$DNS_IFACE" -s 0 -U -w week3-dns.pcap \
  "host $DNS_IP and udp port 53 and udp port 55353"
dig -b "$SRC_IP#55353" @"$DNS_IP" "$BACK_HOST" A
mergecap -F pcapng -w network/week3.pcapng week3-dns.pcap week3-tls.pcap
# Nếu chỉ thu được luồng TLS, có thể lưu phần đó và ghi rõ tình trạng DNS.
# editcap -F pcapng week3-tls.pcap network/week3.pcapng
capinfos -t -c network/week3.pcapng
```

6. **Đọc output.** Dùng `tcp.stream eq N`, `tcp.flags.syn == 1`, `tls.handshake.type == 1` và `tls.handshake.type == 2` để chỉ ra handshake. Mở extension server_name nếu quan sát được. Với DNS riêng, dùng `dns.qry.name == "TEN_BACKEND"`. Nếu không có DNS hay SNI thật, ghi điều đó và phạm vi capture. Quan sát địa chỉ, cổng, thời điểm, kích thước và metadata handshake hiện hữu.
7. **Minh chứng thực tế.** Đối chiếu [HTTP Tuần 2](network/week2.pcapng) với [HTTPS Tuần 3](network/week3.pcapng) và bảng số khung ở đầu phần này. Dùng metadata upload phía client để xác nhận tên tệp đã gửi.
8. **Kết luận.** Capture Tuần 2 đọc được multipart và JSON vì luồng upstream dùng HTTP. Với TLS, tên tệp, URL path, header HTTP và body là dữ liệu được bảo vệ. SNI thấy được hay không tùy phiên và cấu hình. Tên tệp được chứng minh bằng log phía client.
9. **Vấn đáp.** Nếu thấy TCP và ClientHello mà không có DNS, tại sao vẫn chưa đủ để kết luận trình duyệt không dùng DNS?

## Tóm tắt luồng Local, Docker và Cloud để vấn đáp

| Môi trường | Đường của request từ trình duyệt tới YOLO | Vị trí quan sát |
|---|---|---|
| Local | Browser tải Vite ở localhost:5173, rồi gửi HTTP multipart trực tiếp tới Uvicorn localhost:8000. Hai cổng tạo hai origin. | DevTools cho thấy CORS, curl cho thấy HTTP. `ss` ở đúng OS chạy Uvicorn cho thấy listener. |
| Docker | Browser gọi HTTP cổng host 8080. Publish cổng đưa request đến Nginx cổng 80. Nginx giải tên backend và mở TCP riêng qua bridge tới 8000. | iptables trên Engine host cho thấy DNAT. Capture bridge đọc được HTTP upstream. Browser gọi cùng origin với trang. |
| Cloud dự kiến | Browser tải React từ Static Site HTTPS, rồi gửi FormData đến hostname HTTPS khác. DNS dẫn tới endpoint công khai. Edge Render xử lý TLS và chuyển tới FastAPI ở PORT nội bộ. | Đo DNS và HTTPS từ máy client. DevTools cho thấy CORS và timing. Capture đường Internet đọc metadata TCP/TLS, còn Logs Dashboard giúp quy nguồn lỗi và cold start. |

**Cách trình bày gọn.** Chỉ ra nơi JavaScript chạy, điểm TCP được thiết lập, nơi tên được phân giải, vị trí gói được quan sát và bên nào có thể đọc body. Ở Docker có hai kết nối tách biệt. Ở Cloud, hai hostname làm CORS xuất hiện trở lại và TLS che nội dung HTTP trên đường từ máy người dùng đến edge.

**Trạng thái bàn giao.** Tuần 1 và Tuần 2 có 9/9 câu với minh chứng thực nghiệm hoặc phép tính theo đề kèm mốc đo thực. Tuần 3 có 6/6 phần hướng dẫn, còn 6/6 phép đo Internet chờ URL thật. Dữ liệu đối chứng Local ở T3.3–T3.5 không được tính là minh chứng Cloud.

### Đối chiếu khi nghiệm thu

Các phép đo Tuần 1–2 ở trên giữ nguyên môi trường và số liệu gốc. Bản hiện tại được thử lại bằng [Edge](network/evidence/final/cors-enabled-browser.json), [pytest](network/evidence/final/pytest.txt) và [HTTP qua Nginx](network/evidence/final/compose-smoke.txt). Dùng [sơ đồ Local, Docker và Cloud](docs/ARCHITECTURE.md) khi trình bày luồng dữ liệu. Kết quả Cloud vẫn cần URL triển khai thật và capture riêng.
