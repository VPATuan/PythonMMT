# Đưa dự án lên GitHub và Render

Triển khai hiện hành dùng [Frontend](https://visiondetect-web.onrender.com) và [Backend](https://visiondetect-api.onrender.com/health). Cấu hình dưới đây dùng để tái lập. Đối chiếu kết quả live với [nghiệm thu](FINAL_REVIEW.md) trước khi áp dụng hoặc mô tả giới hạn.

## 1. Tạo repo GitHub và đẩy nhánh main

1. Đăng nhập GitHub trong trình duyệt rồi mở [New repository](https://github.com/new). Chọn tên, ví dụ `yolo-web-20233703`. Chọn **Private** nếu tài liệu môn học chỉ chia sẻ cho người chấm. Tạo repo trống bằng cách bỏ các tùy chọn khởi tạo README, .gitignore và license. Sau đó sao chép HTTPS URL của repo.
2. Trong Terminal của PyCharm, chọn PowerShell và chạy từ `D:\PythonMMT`. Thay địa chỉ email bằng địa chỉ dùng cho commit hoặc địa chỉ `noreply` mà GitHub hiển thị trong Settings → Emails.

```powershell
$git = 'C:\Program Files\Git\cmd\git.exe'
& $git config --local user.name 'Vũ Phú Anh Tuấn'
& $git config --local user.email 'DIA_CHI_EMAIL_COMMIT'
& $git rm -r --cached -- .idea
& $git branch -m main
& $git add -- .gitignore .dockerignore .env.example README.md NETWORK.md compose.yaml backend frontend docs network
& $git diff --cached --name-status
& $git status --short
```

Lệnh `git rm --cached` chỉ lấy cấu hình PyCharm ra khỏi vùng chờ commit. Kiểm tra danh sách trước khi commit. Repo cần mã nguồn, lockfile, tài liệu và minh chứng đã lọc. `.env`, venv, kết quả upload, trọng số, bundle và cấu hình IDE thuộc máy cục bộ.

```powershell
& $git commit -m 'Deploy YOLO Web Detection'
& $git remote add origin 'HTTPS_URL_REPO_TU_GITHUB'
& $git push -u origin main
```

3. Nếu Git Credential Manager mở cửa sổ OAuth, hoàn thành đăng nhập ở GitHub trong trình duyệt. Tải lại trang repo và xác nhận thấy nhánh `main`, `backend/Dockerfile` và `frontend/package-lock.json`. Cấp quyền repo cho giảng viên khi cần.

[GitHub Docs về đẩy mã hiện có](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github)

## 2. Kiểm tra gói miễn phí

Mở [Render Dashboard](https://dashboard.render.com/) và kiểm tra **Billing → Monthly Included Usage**. Theo tài liệu Render, Web Service Free có **512 MB RAM và 0,1 CPU**. Dịch vụ ngủ sau khoảng **15 phút** không có yêu cầu đến và thường mất khoảng **1 phút** để thức dậy. Workspace có **750 giờ Free mỗi tháng**. Hobby công bố **5 GB outbound và 500 phút build chuẩn mỗi tháng** dùng chung. Tệp runtime nằm trên ổ đĩa tạm, còn trọng số nằm trong image.

Tài liệu Render được tham chiếu cho thông số timeout và health check. Hồ sơ đề xuất giới hạn upload **4 MiB mỗi tệp**. Trang live cho tệp giả 4 MiB + 1 byte đi tới bước kiểm tra nội dung, nên cần đối chiếu Dashboard trước khi ghi đây là mức đang thực thi. Chọn **Free** cho Backend, sử dụng Static Site cho Frontend và giữ chi phí bằng 0.

Nguồn [Render Free](https://render.com/docs/free), [cấu hình CPU/RAM](https://render.com/articles/from-side-project-to-production-scaling-your-first-app), [Pricing](https://render.com/pricing), [HTTP timeout](https://render.com/articles/why-does-my-render-app-time-out-after-30-seconds) và [health check](https://render.com/docs/health-checks).

## 3. Backend Docker Web Service

1. Trong Render Dashboard, chọn **New → Web Service → Git Provider → GitHub**. Khi GitHub hiện trang cấp quyền cho Render, chọn đúng repo. Dùng kết nối Git provider để Render nhận sự kiện push.
2. Chọn branch `main`, Language **Docker**, Instance Type **Free**, vùng gần nơi demo trong số các vùng Free còn khả dụng.
3. Để **Root Directory** trống, dùng Docker build context `.` và Dockerfile Path `./backend/Dockerfile`. Để Docker Command trống để dùng CMD của image.
4. Trong phần nâng cao, đặt **Health Check Path** là `/health` và **Auto-Deploy** là **On Commit**. Nhập biến môi trường sau.

| Biến | Giá trị để thử trên Free |
|---|---|
| `UVICORN_HOST` | `0.0.0.0` |
| `PORT` | `10000`, giá trị mặc định Render. Có thể nhập rõ để thấy cổng trong Dashboard. |
| `YOLO_CPU_THREADS` | `1` |
| `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS` | `1` cho mỗi biến |
| `MALLOC_ARENA_MAX` | `2` |
| `MAX_UPLOAD_BYTES` | `4194304` |
| `MAX_OUTPUT_BYTES` | `6291456` |
| `MAX_IMAGE_PIXELS` | `1500000` |
| `MAX_VIDEO_PIXELS` | `307200` |
| `MAX_VIDEO_SECONDS` | `3` |
| `MAX_VIDEO_FRAMES` | `36` |
| `DEFAULT_CONFIDENCE` | `0.25` |

Giữ mặc định `YOLO_MODEL` của image. Backend có thể kiểm tra qua `/health` ngay khi deploy xong. Nếu chưa có URL Frontend, tạm dùng origin HTTPS dành riêng cho thử nghiệm `https://frontend.example.invalid` trong `FRONTEND_ORIGIN`. Sau bước 4, đặt `FRONTEND_ORIGIN` thành **origin HTTPS thực tế của Static Site**, không có đường dẫn hoặc dấu slash cuối. Ví dụ cấu trúc `https://TEN-SITE.onrender.com`. Không dùng wildcard.

5. Bấm Deploy và xem **Events**, **Logs**, **Metrics**. Lấy HTTPS URL Backend từ Dashboard, mở `/health` và xác nhận HTTP 200 cùng `{"status":"ok"}`.

[Nguồn cấu hình Docker](https://render.com/docs/docker) · [Web Service và PORT](https://render.com/docs/web-services) · [Auto-Deploy](https://render.com/docs/deploys)

## 4. React Static Site

1. Chọn **New → Static Site**, kết nối cùng repo GitHub, branch `main`.
2. Đặt **Root Directory** là `frontend`, **Build Command** là `npm ci && npm run build` và **Publish Directory** là `dist`.
3. Thêm `VITE_API_URL` bằng HTTPS URL Backend thực tế, không nối `/api` hoặc `/health`. Đặt `VITE_LIMIT_PROFILE=render-free`, `NODE_VERSION=24.13.0` và `SKIP_INSTALL_DEPS=true` để chính build command dùng lockfile cài thư viện. Chọn **Auto-Deploy → On Commit**.
4. Mở site khi Deploy báo Live. Sao chép HTTPS origin của site vào `FRONTEND_ORIGIN` của Backend trong tab **Environment**, rồi chọn lưu và triển khai lại. Biến `VITE_*` được nhúng vào bundle, vì vậy chỉ dùng chúng cho cấu hình công khai. Dự án không cần secret để gọi API.

[Render Static Sites](https://render.com/docs/static-sites) · [Node version](https://render.com/docs/node-version)

Với `VITE_LIMIT_PROFILE=render-free`, Frontend hiển thị các giới hạn Cloud trong bộ chọn tệp. Nếu đổi quota Backend, kiểm tra lại cấu hình tương ứng của giao diện trước khi demo. Khi demo Cloud, chọn ảnh tối đa 1,5 triệu pixel và video tối đa 3 giây, 36 khung, 307.200 pixel mỗi khung, tối đa 4 MiB mỗi tệp. Backend là nơi thực thi các giới hạn thực tế. Giữ cả luồng nhận diện ảnh và video.

## 5. Kiểm tra thật qua Internet

Sau khi lấy **hai URL thật** từ Dashboard, đặt giá trị trong PowerShell rồi chạy. Chỉ ghi URL vào README sau khi đã kiểm tra thành công. Chọn `results/20233703_test.jpg` và `results/week1-input.mp4` nếu các tệp mẫu từ các giai đoạn trước còn có trên máy.

```powershell
$api = 'HTTPS_URL_BACKEND'
$front = 'HTTPS_URL_FRONTEND'
$curl = 'C:\Program Files\Git\mingw64\bin\curl.exe'
& $curl -fsS -o NUL -w '%{http_code}\n' "$front/"
& $curl -fsS "$api/health"
& $curl -i -X OPTIONS -H "Origin: $front" -H 'Access-Control-Request-Method: POST' "$api/api/detect/image"
& $curl --fail-with-body --max-time 180 -H "Origin: $front" -F 'file=@results/20233703_test.jpg' "$api/api/detect/image" -o results/internet-image.json
& $curl --fail-with-body --max-time 180 -H "Origin: $front" -F 'file=@results/week1-input.mp4' "$api/api/detect/video" -o results/internet-video.json
```

Trong phép mô phỏng Free, video sát giới hạn 36 khung mất khoảng 62 giây. Khi demo, ưu tiên video mẫu 4 khung để người xem ít phải chờ. FFmpeg có timeout riêng 60 giây cho bước mã hóa, còn `curl --max-time 180` áp dụng cho phép thử toàn request. Dùng Edge mở Static Site, nhận diện và tải cả hai kết quả. Kiểm tra response cho đúng origin và thử một origin đối chứng. Mở Metrics xem RAM, CPU và Logs xem restart, health check, lỗi 413 và thời gian xử lý. Ghi cả request đầu sau khi ngủ và request ngay sau đó. [Cách đo Tuần 3](../NETWORK.md#tuần-3-cloud-và-demo)

## 6. Rollback

1. Trong **Deploys**, ghi SHA bản đang chạy. Chọn **Rollback** tại một deploy gần đây đã Live và còn artifact. Render tạm vô hiệu hóa auto-deploy khi rollback qua Dashboard.
2. Nếu artifact hết hạn, chọn **Manual Deploy → Deploy a specific commit** nếu Dashboard hỗ trợ, hoặc chạy `git revert SHA_COMMIT_LOI` rồi push `main` để tạo bản sửa có lịch sử rõ ràng. Artifact cũ của Free Web Service thường hết hạn sau 7 ngày nếu đã được thay thế.
3. Kiểm tra lại biến môi trường đã lưu, đặc biệt là `VITE_API_URL`, `FRONTEND_ORIGIN` và `PORT`. Xác minh health, CORS, ảnh và video theo bước 5. Khi đã sửa lỗi, bật **On Commit** lại.

[Render Rollbacks](https://render.com/docs/rollbacks)

Nếu Render Free không đủ RAM ngay cả với cấu hình giới hạn đã thử và bằng chứng Metrics xác nhận OOM, một phương án để giảng viên duyệt là Cloud Run cho Docker Backend và Render Static Site cho Frontend. Cloud Run có hạn mức miễn phí theo mức dùng, có thể cấp thêm RAM và dùng public HTTPS. Phương án này yêu cầu thiết lập Cloud Billing, có khả năng phát sinh chi phí vượt hạn mức và phải được chấp thuận trước khi tạo tài nguyên. [Cloud Run pricing](https://cloud.google.com/run/pricing) · [Cấu hình Cloud Run](https://docs.cloud.google.com/run/docs/configuring)

