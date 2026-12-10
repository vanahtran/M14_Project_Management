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

## Trang chủ 3D trước giao diện hiện có

Chạy FastAPI theo hướng dẫn backend, rồi mở `http://127.0.0.1:8000/`.
Trang gốc phục vụ `home.html`; nút **Bắt đầu** mở `index.html#/cases`,
nút **Tạo case mới** mở `index.html#/cases/new`. Giao diện index, CSS,
router và API client hiện có được giữ nguyên. Khối hạt 3D được vẽ trực tiếp bằng canvas trong `home.html`.
Trang chủ không nhận file guideline V0 hoặc link CVAT.

Đây chỉ là lớp điều hướng trước ứng dụng. API client gốc vẫn dùng mock như
trước; backend T09 có API case/ảnh nhưng yêu cầu ghép auth và DTO theo
`docs/T09_HANDOFF.md` trước khi chuyển frontend sang API thật. Không coi
việc thêm trang chủ là đã hoàn tất tích hợp frontend/backend.

## Auth của Văn

Trang riêng `/login.html`, CSS `css/auth.css`, helper `js/auth.js` và UI `js/login.js` dùng cookie/session thật. Cần backend có APP_ORIGIN; xem `docs/AUTH_HANDOFF.md` từ gốc repo. `M14Auth.me()` đọc user/CSRF sau reload; `M14Auth.request(path, options)` chỉ gọi API cùng origin và thêm CSRF cho thao tác ghi. Không lưu mật khẩu/token vào storage.

UI nghiệp vụ và `api.js` của Hòa được giữ nguyên, vẫn cần Hòa ghép multipart/DTO/auth/API thật. Văn không đổi chế độ mock hoặc thêm nghiệp vụ thay Hòa.
