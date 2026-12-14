# Auth, T10 và T18: interface ghép T09/T17

**Cập nhật 13/12/2026:** review T10 và export T18 đã có repository SQLite thật,
được đăng ký trong app qua `backend/integration.py` và đã merge vào `product`
qua PR #14. Module dùng auth/session/CSRF chung của Văn (`m14_session`,
`X-CSRF-Token`, Origin); capability `reviews` và `exports` bật khi app khởi động.
Phần dưới giữ làm hợp đồng cho người tích hợp; bằng chứng DB/auth thật nằm ở
`tests/test_t10_t18_integration.py`.

Phần còn lại của tài liệu mô tả interface và các giới hạn cần giữ khi sửa
repository/route; không thay hợp đồng API.md.

## Điểm đăng ký đã dùng

App T09/T17 đã có auth của Văn (`install_auth`) và release của Minh. Tùng không
đăng ký `create_tung_router` nguyên khối trong app product vì router đó gồm cả
auth và sẽ trùng route. Thay vào đó `install_review_export` gắn riêng router
review/export vào cùng dependency `get_current_user`/`require_csrf`:

```python
from backend.integration import install_review_export

install_review_export(app)  # sau install_auth và release router
```

`create_tung_router` vẫn giữ cho test factory độc lập; không dùng nó trong app
product. Router con tự gắn prefix `/api`; không đăng ký lại các router thành
phần cùng đường dẫn. Dùng cùng một auth repository và origin cho login và các
dependency bảo vệ.

## Trạng thái tích hợp hiện tại

- `src/backend/services/review_repository.py` — `SQLiteReviewRepository`: nạp
  case/ảnh/trạng thái CVAT, CAS `row_version`, ghi event/revision/snapshot/audit
  trong một transaction, resubmit và history. History chỉ trả DTO công khai,
  không có `reference_notes`/gold.
- `src/backend/services/sqlite_export_repository.py` — `SQLiteExportRepository`:
  chỉ trả `ReleaseDetail` published từ snapshot; gọi
  `verify_snapshot_sources` và đọc bytes/hash thật trước khi renderer chạy.
- `src/backend/integration.py` — `install_review_export(app)`: đăng ký route
  review/history/resubmit và export dưới `/api`, dùng `get_current_user` và
  `require_csrf` chung; **không** đăng ký lại auth. Bật capability
  `reviews`/`exports` trong `/api/health`.
- `tests/test_t10_t18_integration.py`: DB đã migrate, tài khoản Argon2, cookie/
  CSRF/Origin thật; kiểm approve/request_info/reject/history/resubmit, hai
  reviewer đồng thời chỉ một revision, export Markdown/PDF, draft 409, ảnh
  thiếu/hash sai 409 và snapshot không đọc dữ liệu live.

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
DTO API.md; router, adapter SQLite và test đồng thời với DB thật đã ghép trong
`integration.py`/`review_repository.py`.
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
thất bại thì rollback mọi bước. Adapter SQLite và test DB thật đã thực thi và
chứng minh các điều kiện này trên nhánh `tung` (nay đã merge vào `product`).

Dependency: `pip install -r src/backend/requirements-tung.txt`. Đây là danh sách
tạm để Minh hợp nhất với backend T09, không thay requirements của Minh.
Các test adapter/route giả lập không thay test server, database, concurrency,
TC07 hoặc xác nhận link CVAT thực.

## Giữ phân công đã gửi trước trưa thứ Năm

Văn hoàn thiện auth dựa trên code Tùng (AUTH_HANDOFF.md, PR #12), tổ chức tích hợp/QA tổng. Tùng giữ review/export/CVAT. Hòa giữ UI, Minh giữ dữ liệu/phiên bản, Vũ giữ reuse/metrics/dashboard theo bảng TEAM.md. Chưa chia thêm việc sau đợt này; T32 giữ Tùng như trước.

Dependency Tùng đã hợp nhất vào requirements/constraints backend; requirements-tung.txt dùng chung cấu hình, không còn xung đột Pillow. Code review/export đã merge vào product; repository SQLite và capability `reviews`/`exports` cũng đã nằm trong product từ PR #14. Không thay code hoặc ghi nhận Done; evidence TC04/TC05/TC07 đã có trong biên bản QA 13/12, xác nhận nghiệm thu cuối của Văn vẫn còn chờ.
