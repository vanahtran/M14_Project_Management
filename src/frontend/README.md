# Frontend — M14 Guideline Decision Log App

Phần việc của **Nguyễn Huy Thiên Hòa** (HTML/CSS/JavaScript thuần): **T08**, **T14**, **T19**.

## Cấu trúc thư mục

```text
src/frontend/
├── index.html          # Khung SPA + điều hướng Kho Case / Tạo case / Guideline / Lịch sử
├── css/
│   └── styles.css      # Giao diện responsive, in PDF, trạng thái loading/empty/error
└── js/
    ├── api.js          # Lớp gọi API + Mock API & Data (localStorage + snapshot + history)
    ├── search.js       # Bộ lọc kết hợp (q, project, tag, status, version) & Xóa lọc (T14)
    ├── cases.js        # Màn hình Danh sách, Tạo case, Chi tiết case (T08 + T14)
    ├── guidelines.js   # Xem snapshot từng phiên bản guideline & Xuất Markdown/PDF (T19)
    ├── history.js      # Lịch sử revision & bản thay thế (T19)
    └── app.js          # Hash router (#/cases, #/cases/new, #/cases/:id, #/guidelines, #/history)
```

## Cách chạy cục bộ

```bash
python -m http.server 5500 --directory "D:\VinUni\M14_Project_Management\src\frontend"
```

Sau đó mở trình duyệt tại: `http://localhost:5500`

## Chế độ Mock vs API thật

- Hiện tại `js/api.js` đang bật `USE_MOCK: true`, mock đầy đủ cả API và dữ liệu mẫu (6 case ADAS gồm cả bản `superseded`, 2 release snapshot `v1.0` & `v1.1`, lịch sử revision và xuất file `.md`).
- Khi Backend (Minh — **T09/T17**) và Export (Tùng — **T18**) hoàn thành, đổi `USE_MOCK: false` và cập nhật `API_BASE_URL` trong `src/frontend/js/api.js`.
