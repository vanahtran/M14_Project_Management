# Frontend — M14 Guideline Decision Log App

Phần việc của **Nguyễn Huy Thiên Hòa** (HTML/CSS/JavaScript thuần): **T08**, **T14**, **T19**.

## Cập nhật giao diện 10/12/2026

Minh cải tiến theo yêu cầu người dùng trên nhánh `minh`, PR giao diện riêng vào `product` sau PR #18: header responsive, bộ lọc có nhãn, typography/spacing/card thống nhất, focus bàn phím và modal ảnh Enter/Space/Tab/Escape. `css/workspace.css` chỉ được index.html tải; không sửa trang chủ, trang đăng nhập hoặc auth/review/export backend. Dashboard T21 của Vũ tiếp tục dùng API thật; phần so sánh pilot cuộn trong bảng khi màn hình hẹp.

Hướng dẫn thiết kế và bằng chứng kiểm cục bộ ở [UI_POLISH_REVIEW.md](../../docs/UI_POLISH_REVIEW.md). Đây là cải tiến UI trên mock, chưa phải nghiệm thu luồng tạo → duyệt → phát hành → reuse trên database thật.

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
# Từ thư mục gốc repo, chỉ mở preview giao diện dùng dữ liệu mẫu:
python -m http.server 5518 --bind 127.0.0.1 --directory src/frontend
```

Sau đó mở `http://127.0.0.1:5518/index.html#/cases`. Dashboard sẽ báo không tải được số liệu nếu chỉ chạy static server này, vì `/api/metrics` cần backend thật. Chạy app đầy đủ theo hướng dẫn backend/T09 với database riêng; static preview không thay đổi database.

## Chế độ Mock vs API thật

- Hiện tại `js/api.js` đang bật `USE_MOCK: true`, mock đầy đủ cả API và dữ liệu mẫu (6 case ADAS gồm cả bản `superseded`, 2 release snapshot `v1.0` & `v1.1`, lịch sử revision và xuất file `.md`).
- Khi Backend (Minh — **T09/T17**) và Export (Tùng — **T18**) hoàn thành, đổi `USE_MOCK: false` và cập nhật `API_BASE_URL` trong `src/frontend/js/api.js`.

Backend T09/T17 và auth/review/export đã có. Trước khi chuyển UI nghiệp vụ sang API thật, Hòa cần đối chiếu multipart, DTO, phân quyền, tên trạng thái, release ID và endpoint export với `docs/API.md`; không chỉ đổi cờ rồi coi như đã tích hợp. Đợt cải tiến này giữ hợp đồng và mock adapter hiện tại, không thay API/auth/review/export.
