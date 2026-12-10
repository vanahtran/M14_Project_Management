# Backend

**Auth mới nhất:** Văn đã nối auth dựa trên code Tùng; xem [AUTH_HANDOFF.md](../../docs/AUTH_HANDOFF.md) để tạo tài khoản, đặt APP_ORIGIN và chạy login/session/CSRF với SQLite. Review/export của Tùng giữ nguyên, chưa bật trong app. Các mô tả chưa có auth bên dưới là trạng thái bàn giao T09/T17 trước đợt này.

Phần việc dự kiến của Đinh Hữu Minh: API, lưu trữ, phân quyền, review và phiên bản. Phối hợp Nguyễn Thế Tùng về liên kết CVAT, export và kiểm thử.

T09 của Minh đã có app FastAPI, migration SQLite, API case/search/upload và test API. T17 thêm draft/publish guideline, snapshot bất biến và tìm bản hiện hành/lịch sử, migration `0002_t17`. Xem [bàn giao T09](../../docs/T09_HANDOFF.md) để chạy và ghép auth do Tùng phụ trách; [bàn giao T17](../../docs/T17_HANDOFF.md) ghi API và helper ghép Tùng/Hòa/Vũ. App mặc định chặn endpoint có bảo vệ khi auth chưa được nối; chưa có login, route review/export hoặc reuse/metrics.

Các module Tùng chuẩn bị trước, giữ nguyên phần sở hữu và trạng thái tích hợp:

| File | Task | Trạng thái |
|---|---|---|
| `services/review_service.py` | T10 | State machine review thuần + test |
| `services/cvat_url.py` | T07/T10/T12 | Validator CVAT phía Python, parity với helper JS |
| `services/export_service.py` | T18 | Renderer Markdown từ release snapshot |
| `services/backup_service.py` | T22 | Backup/restore SQLite + ảnh, manifest hash |

Từ gốc repo trên Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r src/backend/requirements-dev.txt
.\.venv\Scripts\python.exe -X utf8 -m alembic upgrade head
.\.venv\Scripts\python.exe -X utf8 -m uvicorn backend.app:app --app-dir src --host 127.0.0.1 --port 8000
```

Kiểm tra `GET /api/health`, OpenAPI ở `/docs`. Lệnh test từ gốc: `.\.venv\Scripts\python.exe -X utf8 -m pytest -q`. Database và ảnh mặc định ở app-data ngoài repo; override bằng biến môi trường như `.env.example`, file .env không tự được load. Không dùng database production để chạy test/downgrade.
