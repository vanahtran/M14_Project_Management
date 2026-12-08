# Auth, T10 và T18: interface ghép T09/T17

Đây là phần code chạy với adapter mẫu trong test, **không phải backend T09 đã
tích hợp**. Không bật router cho người dùng trước khi nối repository, session
và CSRF thật.

## Điểm đăng ký thống nhất

Tùng đề xuất Minh/Tùng cùng giữ các interface Python dưới đây làm điểm ghép
T09/T17; nếu model thật khác, viết adapter chuyển đổi thay vì sửa dữ liệu client.
Tên cột/migration vẫn do Minh chốt. Đây là hợp đồng đề xuất, **chưa phải xác
nhận đồng thuận của Minh**.

```python
from backend.routes.tung import create_tung_router
from backend.services.auth_workflow import Argon2PasswordVerifier

app.include_router(create_tung_router(
    auth_repository=get_auth_repository,        # FastAPI dependency
    review_repository=get_review_repository,    # FastAPI dependency
    export_repository=get_export_repository,    # FastAPI dependency
    password_verifier=Argon2PasswordVerifier(),
    dummy_hash=settings.ARGON2_DUMMY_HASH,
    app_origin=settings.APP_ORIGIN,
    cookie_secure=settings.COOKIE_SECURE,
))
```

Router tự gắn prefix `/api`; không đăng ký lại các router thành phần cùng đường
dẫn. Dùng cùng một auth repository và origin cho login và các dependency bảo vệ.
Ứng dụng cần handler thống nhất `HTTPException` và lỗi validation với error
envelope tại API.md; factory chưa cấu hình handler toàn cục.

## Auth

`backend.routes.auth.create_auth_router(repository_dependency, verifier,
dummy_hash=..., app_origin=..., cookie_secure=True)` trả router login/me/logout.
Repository thực hiện `AuthRepository` trong `services/auth_workflow.py`: đọc user
và session, lưu hash token/CSRF/timestamp, thu hồi session. Đọc session phải
join user mới nhất để thay đổi `is_active` có hiệu lực ngay. Lưu session/thu hồi
cần commit thật. Không trả hash mật khẩu hoặc token trong JSON.

Dùng `Argon2PasswordVerifier`; `dummy_hash` phải là Argon2id hash hợp lệ cùng
tham số với tài khoản thật, cấu hình an toàn phía server. APP_ORIGIN phải là
origin triển khai; cookie Secure chỉ tắt ở local HTTP. Route login giới hạn
content-type JSON và kiểm Origin nếu có; route logout kiểm session, CSRF và
Origin. Cần thêm rate limiting theo chính sách triển khai trước khi mở rộng.
T09 phải cung cấp dependency cho các router khác, gọi `authenticate` và với
mutation gọi `authorize_mutation`, rồi xây `Actor` từ user đã xác thực.

## T10

`create_review_router(repository_dependency, authenticated_mutation_actor, authenticated_user)`
được đăng ký dưới `/api`. Dependency actor **bắt buộc** kiểm session, CSRF và
Origin; không dùng role do client gửi. `ReviewRepository` trong
`services/review_workflow.py` cần transaction rollback, CAS theo row_version,
insert event/revision/audit và snapshot từ dữ liệu phiên bản đã khóa.

Đảm bảo mọi thay đổi ảnh/case tăng row_version, ràng buộc unique revision,
và map tranh chấp DB sang 409. Response event/revision do adapter trả phải đúng
DTO API.md; history/resubmit đã có router nhưng adapter và test đồng thời với DB thật vẫn cần ghép.
History chỉ trả DTO công khai, sắp theo thời gian/id giảm dần, không có
reference_notes; adapter phải lọc trước khi trả. Resubmit kiểm owner, version,
trạng thái needs_info, ảnh/câu hỏi; CAS và audit cùng transaction.

## T18

`create_export_router(repository_dependency, authenticated_user)` dùng
`get_release(id)` (ReleaseDetail snapshot) và `load_attachment(ref)` (bytes
hoặc None). Cả hai định dạng chỉ export published; hash ảnh được kiểm trước
khi trả file. PDF dùng ReportLab và Lato/OFL; hướng dẫn gốc Markdown hiện được
hỗ trợ heading, đoạn văn, danh sách, bảng, đậm/nghiêng, link và code; không tự
tải tài nguyên từ Markdown hoặc render HTML tùy ý.

Chữ ký cụ thể của adapter được khai báo bằng `Protocol` tại:

- `src/backend/services/auth_workflow.py`: `AuthRepository`, `User`, `Session`.
- `src/backend/services/review_workflow.py`: `ReviewRepository`, cộng các kiểu
  `CaseState`, `ReviewPlan` trong `review_service.py`.
- `src/backend/services/export_repository.py`: `ExportRepository`; đầu vào
  ảnh là `AttachmentRef` trong `export_service.py`.

`insert_event`/`insert_revision` trả mapping DTO theo API.md, không trả ORM
object hoặc dữ liệu mật. `insert_revision` phải gắn đúng event vừa insert và
snapshot tại thời điểm review; các bước nằm trong một transaction, nếu audit
thất bại thì rollback mọi bước. Factory không tự bảo đảm điều này: adapter
thật và test DB của nhóm phải thực thi và chứng minh.

Dependency: `pip install -r src/backend/requirements-tung.txt`. Đây là danh sách
tạm để Minh hợp nhất với backend T09, không thay requirements của Minh.
Các test adapter/route giả lập không thay test server, database, concurrency,
TC07 hoặc xác nhận link CVAT thực.

## Giữ phân công đã gửi trước trưa thứ Năm

Văn hoàn thiện auth dựa trên code Tùng (AUTH_HANDOFF.md, PR #12), tổ chức tích hợp/QA tổng. Tùng giữ review/export/CVAT. Hòa giữ UI, Minh giữ dữ liệu/phiên bản, Vũ giữ reuse/metrics/dashboard theo bảng TEAM.md. Chưa chia thêm việc sau đợt này; T32 giữ Tùng như trước.

Dependency Tùng đã hợp nhất vào requirements/constraints backend; requirements-tung.txt dùng chung cấu hình, không còn xung đột Pillow. Code review/export đã merge vào product nhưng chưa nối repository/bật capability app. Không thay code hoặc ghi nhận Done trong lần sửa phân công.
