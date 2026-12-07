# Frontend — M14 Guideline Decision Log App

Phần việc của **Nguyễn Huy Thiên Hòa** (khởi tạo ở **T08**, HTML/CSS/JavaScript thuần).

## Cấu trúc thư mục

```text
src/frontend/
├── index.html          # Khung SPA 1 trang + modal phóng to ảnh
├── css/
│   └── styles.css      # Giao diện responsive, trạng thái loading/empty/error
└── js/
    ├── api.js          # Lớp gọi API (hỗ trợ Mock localStorage & API thật T09)
    ├── cases.js        # Màn hình Danh sách, Tạo case, Chi tiết case
    └── app.js          # Hash router (#/cases, #/cases/new, #/cases/:id)
```

## Cách chạy cục bộ

Vì dùng HTML/CSS/JS thuần, không cần cài `node_modules` hay build tool. Chỉ cần phục vụ thư mục `src/frontend/` qua một HTTP server cục bộ (ví dụ Python):

```bash
cd src/frontend
python -m http.server 5500
```

Sau đó mở trình duyệt tại: `http://localhost:5500`

## Chế độ Mock vs API thật (T09)

- Hiện tại `js/api.js` đang bật `USE_MOCK: true`, dùng `localStorage` để lưu danh sách case mẫu và các case bạn tạo mới (tải lại trang vẫn giữ nguyên dữ liệu).
- Khi Backend (Minh — **T09**) hoàn thành, đổi `USE_MOCK: false` và cập nhật `API_BASE_URL` trong `src/frontend/js/api.js`.
