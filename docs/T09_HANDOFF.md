# T09 — Bàn giao API case, ảnh và database

Ngày 08/12/2026 · Owner: Đinh Hữu Minh · Reviewer theo task: Nguyễn Huy Thiên Hòa.

Ghi chú sau T09: nội dung dưới đây ghi phạm vi tại PR #7. Nhánh có T17 dùng migration `0002_t17`, bật releases và tìm snapshot; xem [bàn giao T17](T17_HANDOFF.md). Trang chủ/frontend đã được Văn mount ở product sau PR #7; phần mô tả chưa mount dưới đây là trạng thái tại bàn giao T09.

## Phạm vi đã triển khai

Theo xác nhận của Minh trong chat ngày 08/12, dùng bản T05 đã merge ở [PR #3](https://github.com/vanahtran/M14_Project_Management/pull/3) làm cơ sở triển khai. Đây không phải ghi nhận Hòa đã Approve T05. Phân công mới: Tùng làm auth (điều chỉnh của Văn ngày 08/12/2026, thay phân công auth cho Văn trước đó); Minh chỉ làm dữ liệu/API case/ảnh; review vẫn của Tùng, reuse/metrics của Vũ. T17 chưa triển khai trong đợt T09 này.

| Có trong T09 | Trạng thái |
|---|---|
| SQLite + Alembic `0001_t09` | Tạo schema bằng migration; không `create_all` khi chạy API |
| GET `/api/health`, GET `/api/projects` | Health kiểm migration, capabilities phản ánh module đang bật |
| POST/GET `/api/cases`, GET/PATCH `/api/cases/{id}` | Multipart create, lưu bền, đọc chi tiết, sửa theo owner/version |
| POST `/api/cases/{id}/attachments`, GET `/api/attachments/{id}` | JPEG/PNG thật, hash/nguồn, giới hạn ảnh/request, quyền và rollback file/DB |
| Search/filter | Tiếng Việt có/không dấu; project/category/tag/status/data_kind; pagination/sort; decision/rationale của revision mới nhất nếu T10 ghi dữ liệu |
| Điểm tích hợp auth | Chặn mặc định, không tự đăng nhập; Tùng phải nối resolver và CSRF guard thật |
| Model/helper để Tùng ghép T10 | Có bảng và snapshot/CAS/transaction; chưa có route review hoặc tự duyệt dữ liệu mẫu |

Các route login/me/logout, review/history/resubmit, release/export, reuse/metrics chưa có trong app T09. Health báo các capability này false. `release_id`/`scope=effective` trả 409 FEATURE_NOT_READY thay vì bỏ qua bộ lọc. Không có project/user/decision giả được tạo lúc khởi động.

## Chạy và kiểm thử

Từ gốc repo, Python 3.11. Lệnh dưới đã được dùng trên Windows trong checkout của Minh:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r src/backend/requirements-dev.txt
.\.venv\Scripts\python.exe -X utf8 -m alembic upgrade head
.\.venv\Scripts\python.exe -X utf8 -m uvicorn backend.app:app --app-dir src --host 127.0.0.1 --port 8000
```

Môi trường triển khai chỉ cần `requirements.txt`; `requirements-dev.txt` thêm pytest/httpx/ruff và tzdata trên Windows để chạy cả test cũ. `constraints.txt` giữ cả phiên bản dependency gián tiếp đã resolve; constraints không tự cài dev dependency vào runtime. Chưa có bằng chứng chạy trên Linux hoặc máy thành viên khác.

Mặc định DB nằm ở thư mục app-data `GuidelineHub/m14.db`, ảnh ở `GuidelineHub/uploads`, ngoài repo/OneDrive. Có thể đặt `DATABASE_URL`, `UPLOAD_DIR`, `CVAT_ALLOWED_HOSTS` trước khi chạy; xem [.env.example](../.env.example). App không tự đọc file .env. Khi thử nghiệm, dùng thư mục dữ liệu riêng, không downgrade database đang dùng.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m pytest -q
.\.venv\Scripts\python.exe -m pip check
```

GET `http://127.0.0.1:8000/api/health` sau migration trả status=ok, schema_revision=0001_t09. `/docs` và `/openapi.json` mô tả API, có form upload multipart. Trước khi ghép auth, GET `/api/cases` trả 401 AUTH_REQUIRED là đúng thiết kế; chưa có luồng đăng nhập/UI/API hoàn chỉnh cho người dùng thật. Frontend hiện tại của Hòa vẫn ở chế độ mock, app T09 không mount repo/frontend tự động.

## Tùng — điểm nối auth

Không có file `auth.py` hoặc route auth được Minh triển khai. Tùng giữ quyền sở hữu phần này, dùng hai callback **đồng bộ**:

| Interface trong `backend.dependencies` | Hợp đồng |
|---|---|
| `configure_auth(app, resolve_user_id=..., require_csrf=...)` | Đăng ký cả hai callback trên app đã tạo; hoặc truyền cùng hai keyword vào `create_app(...)` |
| `resolve_user_id(request, db) -> int` | Xác minh session thật rồi trả PK user; raise ApiError/HTTPException khi không hợp lệ; không lấy actor từ header tự khai |
| `require_csrf(request, user) -> None` | Kiểm CSRF/origin thực tế; trả None khi hợp lệ, raise ApiError(403, CSRF_FAILED, ...) khi sai; không commit DB |
| `get_current_user`, `require_reviewer` | Dependency dùng chung: đọc lại user từ DB, kiểm active/role; không trả hash qua API |

Callback nhận Session cùng request, không tự commit/close session. User phải tồn tại trong DB. UserSession có `csrf_token` theo DATA_MODEL T05 đã merge, **không có** `csrf_token_hash` như đề nghị trong phản hồi Tùng; Tùng muốn thay cách lưu thì thêm migration riêng và đồng bộ tài liệu, không tự đổi cột đang dùng. Không có mật khẩu/tài khoản demo mặc định.

Auth chưa nối → 401; thiếu guard khi identity đã có → thao tác ghi bị chặn 503. Khai `X-Role` hoặc `X-User` không cấp quyền. Fixture trong `tests/conftest.py` dùng identity/CSRF riêng **chỉ trong tiến trình test**, không phải chế độ auth của app triển khai.

## Tùng — trả lời các điểm giao tiếp T05/T10/T12

| Điểm cần chốt | Interface đã có |
|---|---|
| Tên model | `User`, `UserSession`, `Project`, `EdgeCase`, `Attachment`, `ReviewEvent`, `DecisionRevision`, `ActivityLog` trong models.py; bảng audit là `activity_logs` |
| Thời điểm đầu tiên | `first_decided_at` và `first_usable_at` đã có trong migration đầu, ban đầu NULL; T10 chỉ đặt first_decided_at lần approve đầu, T17 mới đặt first_usable_at |
| Transaction | `backend.db.transaction(db)` commit một lần, lỗi rollback; `get_db` cấp session/request, không commit tự động |
| Conditional update | `advance_case_version(db, case_id, expected_version, **values) -> bool`; tự tăng row_version/updated_at; False phải chuyển thành 409 trong route T10 |
| Snapshot | `build_case_snapshot(db, case, approved_by)` trong services/case_service.py; dict phẳng schema_version=1, đầy đủ case/project/creator/ảnh/hash/nguồn, không có reference_notes/permissions/secrets; T10 gọi trước insert revision |
| Query | `latest_revision(db, case_id)`; đếm Attachment theo case_id; `get_or_create_project(db, name)` dùng transaction của caller, không commit |
| Fixture | `api`, `client`, `settings` trong tests/conftest.py, DB tạm chạy migration thật; không dùng vào app triển khai |
| Audit | T10 ghi ActivityLog cho mọi approve/request_info/reject, giữ change_reason trong payload khi thay revision; T09 đã có audit cho create/patch/upload |

ReviewEvent/DecisionRevision/ActivityLog có guard database cấm UPDATE/DELETE; FK và unique được bật. Tùng tự ghép route/service review, không cần sửa phần lõi song song. Model revision không tạo ra quyết định đã được duyệt lúc seed. Helper snapshot không phát hành release và không thay việc kiểm bytes/hash khi T17 publish.

T09 cung cấp sẵn bảng review/revision và hai cột thời điểm để tránh chặn T10, sớm hơn lộ trình tạo bảng trong thiết kế ban đầu; chưa triển khai nghiệp vụ T10. Tùng giữ script `scripts/seed_data.py` và phần import/integration T12. T09 không sửa script đó hoặc import âm thầm 30 seed vào database; nguồn ảnh và placeholder tiếp tục theo hợp đồng của Tùng/Vũ.

## Hòa — các điểm cần ghép với API thật

| Frontend mock đang có | API T05/T09 cần dùng |
|---|---|
| JSON create, image_url/data URL | Multipart `metadata` + file `images`, kèm image_source_ref/image_source_note |
| project tên chuỗi, query project | project_id trong request; response project={id,name} |
| pending/approved | open/resolved; needs_info khác rejected, resolved chưa phải published |
| image_url, decision/rationale ở root | attachments[].url và latest_decision; không chuyển reference_notes thành decision |
| error.detail/field_errors | error.message/error.fields; request_id dùng đối chiếu log |
| Chọn USE_MOCK=false là đủ | Cần ghép login/session/CSRF của Văn, DTO và multipart; không tự đổi schema backend để khớp mock |

Giữ model/API T05 làm chuẩn; không sửa file UI của Hòa trong PR T09. Review UI/route của Tùng vẫn cần ghép riêng. `/cases/{id}/review` số ít chưa có trong hợp đồng; endpoint T10 là `/cases/{id}/reviews`.

## Bằng chứng và giới hạn

Test T09 dùng API ASGI thật, migration SQLite/file thật và identity adapter test: kiểm restart còn dữ liệu, bytes/hash ảnh, tìm kiếm, quyền owner, CSRF boundary, optimistic concurrency, giới hạn upload, rollback khi ổ đĩa/DB lỗi, immutable history và migration lặp/downgrade DB rỗng. Test không chứng minh auth của Tùng hoặc UI Hòa đã tích hợp.

Kiểm ngày 08/12/2026: **137 test qua** (32 test T09 và 105 test hiện có), thêm 67 subtest qua. HTTP smoke với Uvicorn/DB tạm thật qua: health 200/schema 0001_t09, OpenAPI có multipart, case/projects chưa auth trả 401, đường dẫn dữ liệu repo và route reuse chưa triển khai trả 404; server đã dừng sau kiểm. Pip check và lint các file Python mới đều qua.

Có một cảnh báo deprecation từ Starlette TestClient dùng httpx; chưa phải lỗi test. Chưa ghi TC01–TC12 đạt hoặc T09 Done thay reviewer Hòa; cần ghép auth/UI và kiểm trên máy khác theo kế hoạch nhóm.
