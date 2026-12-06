# Backend

Phần việc dự kiến của Đinh Hữu Minh: API, lưu trữ, phân quyền, review và phiên bản. Phối hợp Nguyễn Thế Tùng về liên kết CVAT, export và kiểm thử.

Các module Tùng chuẩn bị trước, **chưa có route/app/database thật**:

| File | Task | Trạng thái |
|---|---|---|
| `services/review_service.py` | T10 | State machine review thuần + test |
| `services/cvat_url.py` | T07/T10/T12 | Validator CVAT phía Python, parity với helper JS |
| `services/export_service.py` | T18 | Renderer Markdown từ release snapshot |
| `services/backup_service.py` | T22 | Backup/restore SQLite + ảnh, manifest hash |

Khi khởi tạo ứng dụng, bổ sung code tại đây và cập nhật lệnh cài đặt, chạy vào [GUIDE.md](../../GUIDE.md).
