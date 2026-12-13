# Backend M14 — hướng dẫn hiện hành 13/12/2026

FastAPI/Python 3.11 + SQLite/Alembic. App đã đăng ký auth, case/search/upload, review/history/resubmit, release/snapshot, export Markdown/PDF, reuse và metrics. Schema head `0003_t20`. Tài liệu bàn giao T09/T17 mô tả các mốc lịch sử; không dùng các đoạn “chưa tích hợp” ở tài liệu cũ làm trạng thái hiện tại.

## macOS/Linux — clone sạch

Từ gốc checkout, dùng đường dẫn DB/ảnh riêng; không trỏ vào dữ liệu đang dùng để thử migration/restore.

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r src/backend/requirements-dev.txt
mkdir -p "$PWD/work/local-demo"
export DATABASE_URL="sqlite:///$PWD/work/local-demo/m14.db"
export UPLOAD_DIR="$PWD/work/local-demo/uploads"
export APP_ORIGIN="http://127.0.0.1:8000"
export CVAT_ALLOWED_HOSTS="app.cvat.ai"
.venv/bin/python -m alembic upgrade head
PYTHONPATH=src .venv/bin/python -m backend.manage_users --username annotator --display-name "Annotator" --role annotator
PYTHONPATH=src .venv/bin/python -m backend.manage_users --username reviewer --display-name "Reviewer" --role reviewer
.venv/bin/python scripts/import_seed.py --db "$PWD/work/local-demo/m14.db" --images "$UPLOAD_DIR" --user annotator --seed data/pilot/versions/rubric-v0.2-20261213/data/cases/seed_cases.json --apply --json
.venv/bin/python -m uvicorn backend.app:app --app-dir src --host 127.0.0.1 --port 8000
```

CLI tài khoản hỏi mật khẩu kín; không có account mặc định, không ghi password vào lệnh/file Git. Quickstart dùng seed rubric v0.2 trên DB mới, có ba link CVAT online đã kiểm và 27 link pending. Không dùng bộ mới để import đè DB cũ. Seed tạo project/case demo, không tự duyệt hoặc publish; URL pending vẫn pending. Lệnh import chạy lại không nhân đôi. `.env` không tự được đọc; các biến phải đặt trong shell. Origin không có dấu `/` cuối; localhost và 127.0.0.1 là hai origin khác nhau.

## Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r src/backend/requirements-dev.txt
New-Item -ItemType Directory -Force work/local-demo
$qaRoot = (Resolve-Path work/local-demo).Path.Replace('\','/')
$env:DATABASE_URL = "sqlite:///$qaRoot/m14.db"
$env:UPLOAD_DIR = "$qaRoot/uploads"
$env:APP_ORIGIN = "http://127.0.0.1:8000"
$env:CVAT_ALLOWED_HOSTS = "app.cvat.ai"
.\.venv\Scripts\python.exe -m alembic upgrade head
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m backend.manage_users --username annotator --display-name "Annotator" --role annotator
.\.venv\Scripts\python.exe -m backend.manage_users --username reviewer --display-name "Reviewer" --role reviewer
.\.venv\Scripts\python.exe scripts/import_seed.py --db "$qaRoot/m14.db" --images $env:UPLOAD_DIR --user annotator --seed data/pilot/versions/rubric-v0.2-20261213/data/cases/seed_cases.json --apply --json
.\.venv\Scripts\python.exe -m uvicorn backend.app:app --app-dir src --host 127.0.0.1 --port 8000
```

## Mở app và kiểm

- App: `http://127.0.0.1:8000/`; UI nghiệp vụ: `/index.html#/cases`; login: `/login.html`.
- Health: `/api/health`; contract: `/openapi.json`, `/docs`. Health chỉ xác nhận schema/router, không thay thao tác nghiệm thu.
- Python tests: `.venv/bin/python -m pytest -q` (Windows dùng executable tương ứng). Node 24 để chạy các hồi quy JS; thiếu Node làm skip một số kiểm UI.
- Dependency: `.venv/bin/python -m pip check`.
- Backup/restore: [hướng dẫn T22](../../docs/T22_BACKUP_RESTORE.md), luôn chỉ rõ DB/ảnh/đích và chạy check-only; không restore lên dữ liệu đang dùng.
- Owner có quyền bổ sung case needs_info qua UI, lưu metadata/ảnh tùy chọn rồi resubmit bằng version mới; reviewer khác tác giả duyệt tiếp. Backend tiếp tục là nơi kiểm quyền/CSRF/CAS.
- Tạo/publish guideline dùng API reviewer theo [T17](../../docs/T17_HANDOFF.md); UI dùng xem/chọn/export. Không mô tả đã có UI publish.
- CVAT dùng online, ba link đã kiểm ở [CVAT_SETUP](../../docs/CVAT_SETUP.md). Không cần Docker/CVAT local để chạy M14.

Clone sạch và venv riêng trên máy Văn đã kiểm; evidence Ubuntu độc lập của Minh ở [MINH_QA_20261213](../../docs/MINH_QA_20261213.md). Hai bằng chứng này không tự xác nhận người dùng khác đã thao tác clone/GUI hoặc pilot người tham gia.
