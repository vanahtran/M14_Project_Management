# Import 30 case mẫu vào SQLite

Owner: Minh · Công cụ `scripts/import_seed.py` · Cơ sở: bộ seed và dry-run của Vũ/Tùng.

## Công cụ làm gì

- Đọc `data/cases/seed_cases.json` và `data/SOURCES.md` qua normalizer hiện có, sau đó decode ảnh thật bằng validator upload của T09.
- Dùng `--db`, `--images`, `--user` được chỉ định rõ. Database phải đã tồn tại và được Alembic migration ít nhất đến schema T17; username phải tồn tại và đang hoạt động. Không tạo tài khoản hoặc mật khẩu mặc định.
- Giữ `ADAS-xxx` ở `case_code`; tạo project theo tên nếu chưa có. Case mới luôn `status=open`, `data_kind=demo`, `row_version=1`, chưa có thời điểm quyết định/phát hành.
- CVAT placeholder thành `cvat_url=null`, giữ nguyên trong `import_metadata.cvat_link_pending`; UI hiện pending. Link thật phải qua cùng allowlist với app.
- Giữ đáp án/quy tắc nguồn trong `reference_notes`, chỉ reviewer được đọc qua API. Không tạo review event, decision revision hoặc guideline release.
- Tài khoản `--user` là owner/upload actor trong DB; tác giả ghi trong seed vẫn được giữ ở `import_metadata.source_author`.

## Chuẩn bị dữ liệu demo riêng

Chạy từ gốc repo, sau khi cài `src/backend/requirements-dev.txt`. Ví dụ dưới dùng thư mục **GuidelineHubDemo**, tách khỏi dữ liệu app đang dùng. Nếu nhóm đã có DB/user thật, chọn đúng DB/UPLOAD_DIR và bỏ bước tạo tài khoản; sao lưu trước khi nhập vào dữ liệu đang sử dụng.

```powershell
$env:PYTHONUTF8 = '1'
$env:PYTHONPATH = 'src'
$m14SeedDir = Join-Path $env:LOCALAPPDATA 'GuidelineHubDemo'
New-Item -ItemType Directory -Path $m14SeedDir -Force | Out-Null
$m14SeedDb = Join-Path $m14SeedDir 'demo.db'
$m14SeedImages = Join-Path $m14SeedDir 'uploads'
$env:DATABASE_URL = 'sqlite:///' + $m14SeedDb.Replace('\', '/')
$env:UPLOAD_DIR = $m14SeedImages
$env:APP_ORIGIN = 'http://127.0.0.1:8000'
.\.venv\Scripts\python.exe -X utf8 -m alembic upgrade head
.\.venv\Scripts\python.exe -X utf8 -m backend.manage_users --username demo_annotator --display-name 'Người nhập seed' --role annotator
```

`manage_users` của Văn yêu cầu nhập mật khẩu kín; importer không nhận hoặc in mật khẩu. Chỉ tạo user ở bước này nếu chưa có. Việc nhập với reviewer vẫn được hỗ trợ, nhưng reviewer không được tự duyệt case mình tạo; nên chọn annotator cho bộ demo.

## Chạy thử rồi áp dụng

```powershell
# Mặc định chỉ kiểm tra, không tạo project/case/ảnh/audit.
.\.venv\Scripts\python.exe -X utf8 scripts/import_seed.py --db "$m14SeedDb" --images "$m14SeedImages" --user demo_annotator --json

# Ghi toàn bộ batch khi kiểm tra đã đạt.
.\.venv\Scripts\python.exe -X utf8 scripts/import_seed.py --db "$m14SeedDb" --images "$m14SeedImages" --user demo_annotator --apply --json

# Chạy lại cùng nguồn và owner: không tạo bản trùng.
.\.venv\Scripts\python.exe -X utf8 scripts/import_seed.py --db "$m14SeedDb" --images "$m14SeedImages" --user demo_annotator --apply --json
```

Kết quả bộ 30 case hiện có:

| Lần chạy | inserted | would_insert | unchanged | copied_images | cvat_pending |
|---|---:|---:|---:|---:|---:|
| Preview | 0 | 30 | 0 | 0 | 30 |
| Apply đầu tiên | 30 | 0 | 0 | 30 | 30 |
| Apply lại | 0 | 0 | 30 | 0 | 30 |

`cvat_pending` và warnings mô tả seed đầu vào, không tính lại trạng thái live của những case đã được sửa sau import. `items` trả case_code/id/action; không trả reference answer hoặc credential. Bỏ `--json` để xem một dòng tổng hợp. Exit 0 khi thành công, exit 1 khi lỗi; lỗi có `error.code/message/case_codes`. Chế độ JSON dùng ASCII escapes để chạy được qua pipe Windows.

Tùy chọn `--root` chọn checkout chứa `data/images` và SOURCES.md; `--seed` chọn JSON khác, mặc định `<root>/data/cases/seed_cases.json`. Với CVAT tự host, dùng `CVAT_ALLOWED_HOSTS` như app hoặc lặp `--allowed-host`. Không thay placeholder bằng URL giả để vượt điều kiện duyệt.

## Chống trùng và xung đột

Importer lưu fingerprint nội dung seed, nguồn ảnh và owner trong `import_metadata.seed_import` cùng binding attachment IDs. Cùng case_code + cùng fingerprint → không ghi lại timestamps, ảnh hoặc audit; các chỉnh sửa/review hợp lệ sau import được giữ nguyên. Source fingerprint không phải bản sao nội dung live để đồng bộ đè ngược lên app.

Các tình huống sau làm dừng cả batch:

| Mã lỗi | Cách xử lý |
|---|---|
| `SEED_INVALID`, `SOURCE_MISSING`, `SEED_IMAGE_INVALID`, `SOURCE_CHANGED` | Sửa seed/nguồn/ảnh, chạy `scripts/seed_data.py --json --check` để xem chi tiết rồi preview lại |
| `DATABASE_NOT_FOUND`, `SCHEMA_NOT_READY` | Kiểm DB đã chọn và chạy Alembic; importer không tự tạo schema |
| `USER_NOT_READY`, `PROJECT_INACTIVE` | Chọn user có sẵn đang active/project nhận case; không tự đổi role hoặc mở lại project |
| `SEED_CONFLICT` | Trùng code với case ngoài importer, seed/nguồn đã đổi hoặc chọn owner khác; đối chiếu case_codes, không ghi đè/xóa case để chạy cho qua |
| `IMPORTED_SOURCE_MISSING` | Ảnh đích từng import bị mất/sai hash; kiểm đúng UPLOAD_DIR và phục hồi từ backup, không tự tạo case/attachment trùng |
| `IMPORT_FAILED` | Kiểm quyền đọc/ghi, SQLite và dung lượng; xác minh DB/ảnh rồi chạy lại cùng nguồn |

Không có `--force` hoặc tự cập nhật case cũ. Nếu muốn cập nhật seed nguồn/CVAT, thống nhất cách sửa dữ liệu live với nhóm và review riêng; chạy lại seed khác sẽ báo conflict.

## Transaction và rollback

Validate toàn bộ seed/attribution/ảnh trước khi ghi. Khi apply, `BEGIN IMMEDIATE` lấy SQLite writer lock trước khi kiểm case_code để hai importer không cùng thêm một case. Project/case/attachment/import marker/audit nằm trong một transaction. File copy giữ nguyên bytes nhưng dùng storage_key UUID mới, không ghi đè ảnh nguồn hoặc ảnh có sẵn.

Exception trước commit sẽ rollback toàn bộ DB batch và dọn các file mới do lượt import tạo; dữ liệu/file có sẵn được giữ nguyên. Có kiểm lỗi copy sau khi file đã được tạo và lỗi commit. Đây là rollback khi chương trình xử lý được exception, không phải transaction phân tán đảm bảo cleanup filesystem sau mất điện/hard-kill. Khi có sự cố hệ thống hoặc cleanup không thể thực hiện, kiểm tra backup/DB/ảnh trước khi tiếp tục.

## Kiểm tra sau import

Chạy app với cùng DATABASE_URL/UPLOAD_DIR/APP_ORIGIN, đăng nhập owner và tìm `data_kind=demo` hoặc `ADAS-001`. Ảnh phải mở được, case pending phải chưa có quyết định. Reviewer có thể đọc reference_notes; annotator không được thấy trường này. Ba link CVAT thật và evidence T07 vẫn do Tùng xác minh; import không thay bước đó, không tự đánh dấu T09/T12 hay luồng demo Done.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_seed_import.py tests/test_seed_data.py
.\.venv\Scripts\python.exe -X utf8 -m pytest -q
```

Các test dùng DB/ảnh tạm: bộ 30 case thật, preview không ghi, rerun, bảo toàn case đã sửa/duyệt, conflict nguồn/owner/code, hai importer đồng thời, rollback copy/commit, thiếu user/schema/attribution/ảnh và CLI JSON/exit code.

Kết quả kiểm trên Windows ngày 09/12/2026: toàn bộ suite **261 passed, 71 subtests passed**, gồm **24 test importer**. Ruff 3 file Python mới, diff check, pip check và các liên kết tài liệu đạt; còn cảnh báo deprecation Starlette TestClient/httpx hiện có. CLI được chạy riêng bằng tài khoản Argon2 trên DB/UPLOAD_DIR tạm với bộ 30 case thật: preview 0, apply 30, rerun 0/unchanged 30; DB có 30 attachment và không có review/revision/release. Chưa import vào DB app-data đang dùng hoặc xác nhận luồng UI/máy nhóm.
