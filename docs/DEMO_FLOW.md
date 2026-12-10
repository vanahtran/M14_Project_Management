# Kịch bản demo mốc thứ Năm

Mốc trước trưa ngày 10/12/2026. Đây là trình tự chạy tích hợp của Văn sau khi nhận bài; trạng thái chuẩn bị 08/12 chưa cho phép demo toàn luồng. Auth được kiểm bằng browser/API thật; các bước review/export/UI nghiệp vụ đang chờ theo `THURSDAY_HANDOFF.md`.

## Chuẩn bị

1. Dùng đúng commit nhóm đã review, database/ảnh riêng đã migration `0002_t17`; cài theo `AUTH_HANDOFF.md` và đặt APP_ORIGIN đúng origin.
2. Cấp hai tài khoản annotator/reviewer bằng lệnh nhập mật khẩu kín, không chọn role từ UI. Mở hai browser context khác nhau để không ghi đè cookie.
3. Nhận seed/nguồn ảnh và cách import nhóm đã chốt; Tùng bàn giao ba link CVAT thật. Không lấy đáp án pilot/gold làm quyết định đã duyệt.
4. Kiểm health/capabilities và OpenAPI: chỉ chuyển bước khi route/repository đã nối. Giữ auth riêng, không đăng ký trùng login/me/logout qua router tổng của Tùng.

## Phần có thể chạy ngay

1. Mở `/login.html`, đăng nhập annotator. Sai mật khẩu phải báo lỗi; thành công hiển thị tài khoản/vai trò từ server.
2. Reload vẫn còn phiên; logout trở về form. Các ca CSRF, session hết hạn/thu hồi, inactive, role phía server có test riêng.
3. Chạy test QA auth và backup/restore theo `TEST_MATRIX.md`; dữ liệu test riêng không dùng làm số liệu pilot.

## Phần chạy sau khi nhận đủ bài

| Bước | Thao tác | Kỳ vọng | Đầu vào |
|---|---|---|---|
| 1 | Annotator tạo case có ảnh/nguồn/link CVAT, mở lại sau reload | Case/ảnh còn, lỗi dữ liệu thiếu rõ | Hòa T08 + seed nhóm |
| 2 | Annotator gọi duyệt; reviewer khác người tạo duyệt có lý do | Annotator bị 403; reviewer tạo event/revision/audit đúng | Tùng T10 nối DB/route |
| 3 | Hai reviewer xử lý cùng expected_version | Một thành công, một 409, không trùng revision | Tùng T10 |
| 4 | Tìm/lọc case rồi mở đúng CVAT job/frame | Đúng kết quả, không dùng placeholder | Hòa T14 và Tùng T07 |
| 5 | Phát hành v1, có revision mới rồi v1.1, mở lại v1 | Snapshot cũ giữ nguyên, truy người/ngày | Minh T17 đã có; chờ review thật và Hòa T19 |
| 6 | Chọn bản và tải Markdown/PDF | Đúng snapshot, ảnh và tiếng Việt | Tùng T18 + Hòa T19 |
| 7 | Bấm áp dụng hai lần cùng người/task/revision | Không tăng trùng; dashboard khớp log/mẫu số | Vũ T20/T21 |
| 8 | Backup/restore DB và ảnh của demo sang đích mới | Case/release/ảnh/hash còn đúng | CLI Tùng đã có; kiểm thêm release sau bước 5 |

Nếu bước nào chưa đủ đầu vào, ghi “chờ” và người/task trong evidence; không thay bằng demo mock hoặc tự điền kết quả. Báo cáo chỉ dẫn các bước thực sự đã chạy trên commit cụ thể. Chưa quay video demo toàn luồng hoặc xác nhận chạy trên máy thành viên khác khi chưa làm được.
