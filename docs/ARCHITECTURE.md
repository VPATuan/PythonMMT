# Kiến trúc và chiều truyền dữ liệu

Ứng dụng nhận ảnh hoặc video, chạy YOLO11n đã huấn luyện sẵn trên CPU, rồi trả JSON có thống kê và ảnh hoặc video đã vẽ khung. Mũi tên liền dưới đây là request hoặc hướng chuyển dữ liệu. Mũi tên nét đứt là response hoặc đường triển khai được ghi rõ.

## 1. Local

```mermaid
flowchart LR
    B["Trình duyệt · cùng máy"]
    V["Vite · localhost:5173 · loopback"]
    A["FastAPI/Uvicorn · 127.0.0.1:8000"]
    Y["YOLO11n CPU · trong tiến trình Backend"]
    B -->|"HTTP/TCP 5173 · GET HTML/JS/CSS"| V
    V -.->|"HTTP/TCP 5173 · tài nguyên UI"| B
    B -->|"HTTP/TCP 8000 · POST multipart, Origin :5173"| A
    A -->|"Bộ nhớ tiến trình · tensor và confidence"| Y
    Y -.->|"Bộ nhớ tiến trình · lớp và khung"| A
    A -.->|"HTTP/TCP 8000 · JSON + Base64 · CORS"| B
```

Mở UI bằng `http://localhost:5173` để origin khớp cấu hình CORS. Vite dùng địa chỉ loopback do `localhost` phân giải. Backend được kiểm tra ở IPv4 127.0.0.1. Port nguồn của trình duyệt là port TCP tạm do hệ điều hành cấp. [Socket Local trong WSL2](../network/evidence/week1/01-wsl-ss.txt)

## 2. Docker Compose

```mermaid
flowchart LR
    B["Browser hoặc curl · Engine host"]
    H["Engine host · 127.0.0.1:8080"]
    subgraph D["Bridge yolo-web_app · 172.18.0.0/16 · gateway 172.18.0.1"]
        F["Nginx · 172.18.0.3:80"]
        DNS["Docker DNS · 127.0.0.11:53"]
        A["Uvicorn · 0.0.0.0:8000 · 172.18.0.2"]
        Y["YOLO11n CPU · trong tiến trình"]
    end
    B -->|"HTTP/TCP 8080 · GET hoặc POST /api"| H
    H -->|"Publish TCP 8080 → 80 · DNAT/proxy Engine"| F
    F -->|"DNS UDP 53 · A backend qua resolver nhúng"| DNS
    DNS -.->|"DNS · A 172.18.0.2"| F
    F -->|"HTTP/TCP 8000 · kết nối upstream riêng"| A
    A -->|"Bộ nhớ tiến trình · inference"| Y
    Y -.->|"Bộ nhớ tiến trình · phát hiện"| A
    A -.->|"HTTP/TCP · JSON + Base64"| F
    F -.->|"HTTP/TCP · response qua đường publish"| H
    H -.->|"HTTP/TCP · response của origin :8080"| B
```

IP bridge trong hình là số quan sát được ở lượt đo Tuần 2 và có thể thay đổi khi tái tạo container. Nginx dùng tên `backend`. Luật DNAT được ghi ở Engine host và kết nối qua địa chỉ tap của Engine đã làm bộ đếm tăng. Lượt upload qua loopback vẫn đi qua cơ chế publish của Engine. Port 8000 dùng nội bộ. [Inspect](../network/evidence/week2/01-network-inspect.json) · [DNAT](../network/evidence/week2/04-nat.txt) · [Capture bridge](../network/week2.pcapng)

## 3. Cloud Render

```mermaid
flowchart LR
    G["GitHub · nhánh main"]
    R["Render · build và deploy"]
    B["Browser · IP client"]
    N["Resolver DNS · IP theo mạng client"]
    S["visiondetect-web.onrender.com · CDN · 216.24.57.16 / .18"]
    E["visiondetect-api.onrender.com · edge · 216.24.57.16 / .18"]
    A["Docker Backend · IP private động · 0.0.0.0:PORT mặc định 10000"]
    Y["YOLO11n CPU · trong tiến trình"]
    G -.->|"HTTPS/TCP 443 · mã và sự kiện deploy"| R
    R -.->|"Đưa bundle lên CDN"| S
    R -.->|"Đưa image vào Web Service"| A
    B -->|"DNS · máy đo có thể dùng UDP/TCP 53"| N
    N -.->|"CNAME và A · TTL theo resolver"| B
    B -->|"HTTPS/TCP 443 · GET bundle khi dùng TCP"| S
    S -.->|"HTTPS/TCP 443 · HTML và JavaScript"| B
    B -->|"HTTPS/TCP 443 · POST multipart khi dùng TCP"| E
    E -->|"HTTP nội bộ tới PORT · mặc định 10000"| A
    A -->|"Bộ nhớ tiến trình · inference"| Y
    Y -.->|"Bộ nhớ tiến trình · phát hiện"| A
    A -.->|"HTTP · JSON + Base64"| E
    E -.->|"HTTPS/TCP 443 · JSON + CORS origin Frontend"| B
```

Hai hostname HTTPS là hai origin. Edge xử lý TLS, còn Uvicorn phục vụ HTTP trên cổng `PORT=10000` theo cấu hình Dashboard do sinh viên cung cấp. Các IP công khai là kết quả DNS tại thời điểm đo. Capture thật đi từ WSL `172.19.11.49:49357` tới edge `216.24.57.16:443`; IP nội bộ của container Render chưa được đo. Phép đo Tuần 3 dùng HTTPS trên TCP. [Hướng dẫn deploy](DEPLOY_RENDER.md) · [Phân tích mạng](../NETWORK.md#tuần-3-cloud-và-demo)

