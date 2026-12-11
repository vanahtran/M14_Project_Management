# T05 — Hợp đồng API M14, bản 0.1

Ngày 05/12/2026 · Owner: Đinh Hữu Minh · Reviewer: Nguyễn Huy Thiên Hòa · Phối hợp: Nguyễn Thế Tùng, Tạ Xuân Anh Vũ.

**Đây là hợp đồng thiết kế chờ review. Chưa có endpoint nào được triển khai hoặc kiểm thử trong T05.** Tất cả ID, timestamp, nội dung và số liệu trong ví dụ là minh họa, không phải kết quả vận hành/pilot. Xem [ARCHITECTURE](ARCHITECTURE.md) và [DATA_MODEL](DATA_MODEL.md).

**Cập nhật triển khai 08/12:** Minh đã được yêu cầu bắt đầu T09 theo bản T05 đã merge. Trạng thái endpoint và điểm nối auth (Tùng phụ trách theo điều chỉnh của Văn ngày 08/12/2026), review (Tùng), reuse/metrics (Vũ) ở [T09_HANDOFF](T09_HANDOFF.md). Lộ trình task trong tài liệu dưới đây là bản thiết kế ban đầu; không thay xác nhận phân công mới hoặc bằng chứng tích hợp. Auth/review/release/reuse chưa được triển khai trong app T09; dữ liệu case/ảnh đã có route và test riêng.

## 1. Quy ước chung

- Base path `/api`; cùng origin với frontend. JSON UTF-8, ID INTEGER dương, timestamp ISO 8601 UTC `Z`, không có trailing slash trong contract.
- Đọc dùng GET, tạo dùng POST, chỉnh case/draft dùng PATCH; MVP không có DELETE case/revision/release. Endpoint chưa triển khai trả 404, không mock thành công; health capabilities cho UI biết phần có sẵn.
- Request chỉ nhận trường được liệt kê, trường thừa trả 422; không nhận `role`, `user_id`, `created_by`, `status`, timestamp hệ thống trong case/review/reuse body. Giới hạn chuỗi và dữ liệu như DATA_MODEL.
- Thành công đối tượng đơn trả trực tiếp DTO; danh sách trả `{items,page,page_size,total}`. Tổng số tính sau filter, trước phân trang. Mọi lỗi được chuẩn hóa như mục 3, kể cả lỗi validation FastAPI.
- Mutation case/review gửi `expected_version`; giá trị phải khớp `case.row_version`, không chỉ so updated_at. Nếu request thất bại không tự tăng version.
- Client không tự retry POST tạo case/review/release khi mất kết nối; đọc lại trạng thái trước. Reuse có idempotency nghiệp vụ riêng.

### Lộ trình endpoint, không phải trạng thái đã hoàn thành

| Endpoint | Task / owner | Quyền |
|---|---|---|
| GET `/health` | T09 Minh | Public, không chứa cấu hình bí mật |
| POST `/auth/login`; GET `/auth/me`; POST `/auth/logout` | Auth tối thiểu T09 phối hợp T10; hoàn thiện T15 Tùng | Login public; còn lại authenticated |
| GET `/projects` | T09 Minh | Authenticated |
| POST/GET `/cases`; GET/PATCH `/cases/{case_id}` | T09 Minh | Authenticated; PATCH chỉ owner open/needs_info |
| POST `/cases/{case_id}/attachments`; GET `/attachments/{attachment_id}` | T09 Minh | Upload chỉ owner open/needs_info; xem ảnh authenticated |
| POST `/cases/{case_id}/resubmit` | T10 Tùng phối hợp Minh | Owner needs_info |
| POST `/cases/{case_id}/reviews`; GET `/cases/{case_id}/history` | T10 Tùng | POST reviewer khác creator; GET authenticated |
| GET/POST `/guideline-releases`; GET/PATCH `/guideline-releases/{release_id}`; POST `/guideline-releases/{release_id}/publish` | T17 Minh | Đọc published: authenticated; draft/ghi: reviewer |
| GET `/guideline-releases/{release_id}/export` | T18 Tùng | Authenticated, chỉ published |
| POST `/reuse-events`; GET `/decision-revisions/{revision_id}/impacted-tasks` | T20 Minh | POST authenticated; impact reviewer |
| GET `/metrics` | T20 Minh | Reviewer; UI annotator không gọi báo cáo workspace |

Answer attempts được thiết kế trong DATA_MODEL để nhập log qua công cụ điều phối T20/T29; chưa bổ sung API tổ chức thi/chấm điểm. Không import câu hỏi/gold vào các endpoint case.

## 2. Xác thực, CSRF và ma trận quyền

Login nhận JSON username/password, không nhận role. Server kiểm password hash và user active, tạo token ngẫu nhiên; cookie `m14_session` có HttpOnly, SameSite=Lax, Path=/, Secure trên HTTPS, Max-Age=28800. Cookie chỉ chứa secret session, không chứa role. Token/session/CSRF không ghi log hoặc đưa vào localStorage. Login chỉ nhận application/json; Origin nếu có phải bằng APP_ORIGIN; không cho CORS khác origin.

Ví dụ body POST `/auth/login`:

```json
{"username":"annotator_demo","password":"<mat-khau-truyen-rieng>"}
```

HTTP 200 trả DTO dưới đây và Set-Cookie; GET `/auth/me` trả cùng cấu trúc cho session hiện tại. CSRF token gắn session ổn định để tải lại trang/nhiều tab không làm hỏng token tab khác.

```json
{
  "user": {"id": 1, "username": "annotator_demo", "display_name": "Annotator demo", "role": "annotator"},
  "csrf_token": "<token-cua-session-hien-tai>",
  "expires_at": "2026-12-05T16:00:00.000Z"
}
```

Mọi POST/PATCH có session, trừ login, phải gửi `X-CSRF-Token` khớp session; Origin nếu có phải đúng APP_ORIGIN. Sai CSRF trả 403. Logout thành công trả 204, thu hồi session và xóa cookie. Không có session/hết hạn/user inactive trả 401; login sai username/password cùng mã `INVALID_CREDENTIALS`, không tiết lộ user tồn tại.

| Thao tác | Annotator | Reviewer |
|---|---|---|
| Đọc case, ảnh, quyết định đã duyệt và release published | Có | Có |
| Tạo case | Có | Có |
| Sửa/upload/resubmit case | Chỉ case mình, đúng trạng thái | Chỉ case mình, đúng trạng thái |
| Đọc reference_notes từ seed | Không, trường bị loại khỏi DTO | Có, ở chi tiết case |
| Approve/request_info/reject | Không | Có, trừ case do mình tạo |
| Tạo/sửa draft/publish release | Không | Có |
| Xem draft release | Không | Có |
| Xác nhận reuse | Có, actor từ session | Có, actor từ session |
| Metrics/impact report | Không | Có |

Truy cập một draft release mà không có quyền trả 403. T09 chưa có auth thì không được mở route review công khai. Không có chế độ chọn role ở UI để làm quyền server.

## 3. Lỗi chuẩn

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Câu hỏi không được để trống.",
    "fields": [{"field": "metadata.question", "message": "Nhập ít nhất một ký tự sau khi bỏ khoảng trắng."}],
    "request_id": "example-request-001"
  }
}
```

| HTTP | Code ví dụ | Khi nào |
|---|---|---|
| 400 | `INVALID_JSON` | metadata JSON không parse được |
| 401 | `AUTH_REQUIRED`, `INVALID_CREDENTIALS` | Chưa đăng nhập, hết hạn hoặc login sai |
| 403 | `FORBIDDEN`, `CSRF_FAILED` | Thiếu quyền, tự duyệt, CSRF/origin sai |
| 404 | `NOT_FOUND` | ID không tồn tại hoặc endpoint chưa triển khai |
| 409 | `VERSION_CONFLICT`, `INVALID_STATE`, `FEATURE_NOT_READY`, `RELEASE_NOT_CURRENT`, `DUPLICATE_CONFLICT` | Tranh chấp/trạng thái/dữ liệu xung đột |
| 413 | `UPLOAD_TOO_LARGE` | File/request vượt giới hạn |
| 415 | `UNSUPPORTED_MEDIA_TYPE` | Content-Type request sai hoặc định dạng ảnh không hỗ trợ |
| 422 | `VALIDATION_ERROR`, `INVALID_IMAGE` | Dữ liệu không hợp lệ, file không giải mã được |
| 500 | `INTERNAL_ERROR` | Lỗi bất ngờ, không lộ stack/path/secrets |
| 503 | `STORAGE_UNAVAILABLE` | Không ghi/đọc được dữ liệu hoặc khóa database vượt timeout |

Endpoint không hỗ trợ HTTP method trả 405; lỗi framework cũng dùng envelope khi app xử lý được. Giới hạn từ reverse proxy có thể trả 413 không JSON, `api.js` cần fallback thông báo an toàn. Không lặp lại password, raw metadata/reference answer hoặc token trong error.fields.

## 4. API nền tảng T09

### 4.1. Health và projects

GET `/health` → 200, ví dụ giai đoạn T09 trước T10:

```json
{"status":"ok","contract_version":"0.1","schema_revision":"0002_t17","capabilities":{"auth":false,"reviews":false,"releases":true,"exports":false,"reuse":false,"metrics":false}}
```

Capabilities chỉ true khi module được triển khai và bật, không dựa trên tài liệu. GET `/projects?page=1&page_size=20` trả `{items:[{id,name,description,is_active,current_release_id}],page,page_size,total}`, sắp theo name rồi id tăng dần; page_size 1–100. current_release_id=null trước release đầu tiên. Không có CRUD project UI trong T09; project do công cụ nội bộ tạo/import.

### 4.2. POST `/cases` — tạo case cùng ảnh

Content-Type multipart/form-data. Hai loại part:

| Part | Yêu cầu |
|---|---|
| `metadata` | Chuỗi JSON theo ví dụ dưới, bắt buộc |
| `images` | File lặp cùng tên part, 1–5 ảnh JPEG/PNG |

```json
{
  "project_id": 1,
  "title": "Người bị cột che một phần",
  "description": "Cần xác định cách vẽ box cho phần nhìn thấy.",
  "question": "Có vẽ một box cho người này không?",
  "category": "occlusion",
  "tags": ["pedestrian", "occlusion"],
  "cvat_url": "https://cvat.example.org/tasks/7/jobs/12?frame=24",
  "image_source_ref": "self-provided:example-001",
  "image_source_note": "Ảnh minh họa do người tạo cung cấp; reviewer cần đối chiếu quyền sử dụng."
}
```

Domain/link/nguồn trên chỉ minh họa, không phải link đã được T07 kiểm. `project_id`, title, question, image_source_ref, image_source_note bắt buộc; description mặc định empty, tags mặc định [], category/cvat_url có thể null. Với nhiều ảnh trong một request, tất cả dùng cùng source_ref/source_note; nguồn khác upload bằng request bổ sung riêng. API không nhận case_code/data_kind/actor; server cấp case_code và operational theo ngữ cảnh. Seed demo đi qua importer nội bộ, không endpoint này.

Mỗi ảnh tối đa 5 MiB và 40 triệu pixel; tổng tối đa 25 MiB bytes ảnh. Validate toàn bộ metadata và decode tất cả ảnh trước khi trả thành công. Nếu một ảnh lỗi, không giữ case/metadata ảnh đã tạo trong request; file mồ côi do process crash xử lý theo ARCHITECTURE. Project phải tồn tại và active.

HTTP 201, Location `/api/cases/101`, trả `CaseDetail`:

```json
{
  "id": 101,
  "case_code": "CASE-A1B2C3D4E5F6",
  "project": {"id": 1, "name": "ADAS-2D-Street"},
  "title": "Người bị cột che một phần",
  "description": "Cần xác định cách vẽ box cho phần nhìn thấy.",
  "question": "Có vẽ một box cho người này không?",
  "category": "occlusion",
  "tags": ["pedestrian", "occlusion"],
  "cvat_url": "https://cvat.example.org/tasks/7/jobs/12?frame=24",
  "cvat_link_status": "provided",
  "source_scene_key": "image:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "status": "open",
  "row_version": 1,
  "data_kind": "operational",
  "created_by": {"id": 1, "display_name": "Annotator demo"},
  "created_at": "2026-12-05T08:00:00.000Z",
  "updated_at": "2026-12-05T08:00:00.000Z",
  "first_decided_at": null,
  "first_usable_at": null,
  "attachments": [{"id": 11, "filename": "example.jpg", "mime_type": "image/jpeg", "size_bytes": 120000, "width": 1280, "height": 720, "sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", "url": "/api/attachments/11", "source_ref": "self-provided:example-001", "source_note": "Ảnh minh họa do người tạo cung cấp; reviewer cần đối chiếu quyền sử dụng."}],
  "latest_decision": null,
  "effective_decision": null,
  "permissions": {"can_edit": true, "can_resubmit": false, "can_review": false, "can_reuse": false}
}
```

`permissions` do server tính để UI hiển thị, không thay kiểm quyền ở mutation. `cvat_link_status` là provided/missing/pending_verification; provided chỉ nghĩa URL đúng cấu trúc/allowlist, không cam kết link mở đúng frame. Pending dùng cho placeholder seed, không trả placeholder làm hyperlink.

Reviewer GET chi tiết được thêm `reference_notes` (hoặc null). Annotator hoàn toàn không có trường đó. `import_metadata`, password, session hash và storage_key không thuộc DTO công khai. latest_decision khi có gồm id/revision_no/decision_text/rationale/guideline_ref/approved_by/approved_at/publication_status, trong đó publication_status là unpublished/current/historical tính theo current release. effective_decision là mục của current release hoặc null, không lấy revision mới nhất chưa phát hành.

### 4.3. GET `/cases` — tìm kiếm, lọc và phân trang

| Query | Mặc định / semantics |
|---|---|
| `q` | Empty; tối đa 200 ký tự; AND các token, OR giữa title/description/question/decision_text/rationale của cùng bản được chọn |
| `project_id` | Không lọc; INTEGER dương |
| `category` | Không lọc; bằng chính xác sau chuẩn hóa danh mục |
| `tag` | Có thể lặp; phải có đủ mọi tag được chọn |
| `status` | Không lọc; có thể lặp, OR trong open/needs_info/resolved/rejected |
| `scope` | `all`; hoặc `effective` cho thư viện chính thức |
| `release_id` | Không chọn; nếu có phải kèm project_id, scope=all; đọc snapshot của đúng release published |
| `data_kind` | Không lọc; có thể demo/operational/pilot, UI phải giữ nhãn demo |
| `page`, `page_size` | 1, 20; page>=1, page_size 1–100 |
| `sort` | created_at_desc; cho phép created_at_asc, updated_at_desc; luôn thêm id cùng chiều làm tie-break |

Các nhóm filter kết hợp AND; status lặp OR. Tag/token trùng được dedupe. q chỉ khoảng trắng tương đương không tìm. Giá trị enum sai trả 422; project/release không tồn tại trả 404; release không thuộc project trả 422. Page vượt kết quả trả items=[], giữ total đúng. Không dùng tên cột SQL tùy ý từ sort.

`scope=effective` chỉ tìm revision snapshot nằm trong current release; không có current release thì danh sách rỗng. `release_id` tìm cả case fields và decision fields từ snapshot lịch sử, status của kết quả là resolved; status=open trả rỗng. Các filter data_kind dùng loại case nguồn, không thay đổi snapshot. sort updated_at_desc trong bản lịch sử dùng approved_at của revision snapshot, không dùng ngày case sửa sau release.

T09 trước T17 phải từ chối scope=effective/release_id với 409 FEATURE_NOT_READY; không bỏ qua filter âm thầm. Trước T10, tìm decision fields chưa có thì chỉ tìm case fields. Sau T10, scope=all tìm latest approved revision và hiển thị rõ publication_status; history không được trộn vào library effective. UI gọi health rồi disable chức năng chưa có.

T17 đã triển khai hai bộ lọc snapshot này. CaseListItem lấy từ snapshot có `row_version=null` (chỉ đọc), `selected_release_id` là bản đã chọn; tìm scope=effective dùng các current release. `release_id` trả `effective_decision=null`; đọc current decision qua case detail. Health yêu cầu schema có đủ bảng/cột T17, schema cũ trả 503 SCHEMA_NOT_READY. auth chỉ true khi đã đăng ký đủ hai callback của Văn.

Ví dụ GET `/api/cases?project_id=1&tag=occlusion&status=open&page=1&page_size=20`:

```json
{
  "items": [{"id":101,"case_code":"CASE-A1B2C3D4E5F6","project":{"id":1,"name":"ADAS-2D-Street"},"title":"Người bị cột che một phần","question":"Có vẽ một box cho người này không?","category":"occlusion","tags":["pedestrian","occlusion"],"status":"open","row_version":1,"data_kind":"operational","thumbnail_url":"/api/attachments/11","latest_decision":null,"effective_decision":null,"selected_release_id":null,"created_at":"2026-12-05T08:00:00.000Z","updated_at":"2026-12-05T08:00:00.000Z"}],
  "page": 1,
  "page_size": 20,
  "total": 1
}
```

Với release_id, latest_decision chỉ revision snapshot đang chọn, effective_decision vẫn chỉ current release nếu khác thì không được suy từ latest_decision; để tránh trộn, projection lịch sử đặt effective_decision=null và selected_release_id=release_id. Nhãn lịch sử lấy từ release DTO is_current. Field created_at trong bản lịch sử lấy case_snapshot, updated_at lấy approved_at của revision, thumbnail lấy attachment_snapshot. Reviewer reference_notes không nằm trong list/search.

### 4.4. GET/PATCH `/cases/{case_id}`

GET trả CaseDetail với dữ liệu case hiện tại. Đọc bản lịch sử dùng GET guideline-releases/{id} items, không truyền release vào GET case. Không tự tải toàn bộ history khi mở case; history có endpoint riêng.

PATCH nhận expected_version và tập con title/description/question/category/tags/cvat_url. Ví dụ:

```json
{"expected_version":1,"description":"Đã bổ sung vị trí vật thể trong ảnh.","tags":["pedestrian","occlusion"]}
```

Chỉ creator được sửa khi open/needs_info, request phải có ít nhất một trường nội dung; 200 trả CaseDetail row_version tăng 1. Thiếu quyền trả 403; status không cho sửa trả 409 INVALID_STATE; version cũ trả 409 VERSION_CONFLICT. PATCH không tự chuyển needs_info về open, dùng resubmit.

### 4.5. Ảnh

POST `/cases/{case_id}/attachments` multipart: `expected_version` INTEGER; `image_source_ref`, `image_source_note` TEXT bắt buộc; `images` lặp 1–5 file nhưng tổng ảnh trong case sau thêm không quá 5. Quyền như PATCH, validate giống create. Thành công 201 trả `{case_id,row_version,attachments}` với toàn bộ attachment DTO hiện tại. Cùng request fail thì không thêm một phần. Không thay/xóa ảnh cũ.

GET `/attachments/{attachment_id}` trả bytes đúng Content-Type và Content-Disposition inline với filename đã sanitize; Cache-Control private, no-store; require session, không cần CSRF cho GET. Thiếu metadata/file trả 404, ghi lỗi vận hành nếu metadata có nhưng bytes mất; không lộ local path.

URL CVAT chỉ HTTP(S), không username/password, host thuộc allowlist cấu hình, không javascript/data scheme. T07 xác nhận quy ước job/frame và ba link thật; backend chỉ validate cấu trúc đã chốt, không tuyên bố một URL hợp lệ là đã mở đúng frame.

## 5. Hợp đồng review bàn giao Tùng — T10

POST `/cases/{case_id}/resubmit`: body `{expected_version}`; owner của case needs_info, có nội dung/ảnh hợp lệ. HTTP 200 trả CaseDetail status=open, row_version+1.

POST `/cases/{case_id}/reviews` body approve lần đầu:

```json
{
  "expected_version": 2,
  "action": "approve",
  "reason": "Đối tượng vẫn đủ thông tin để xác định cách gán nhãn theo guideline đang review.",
  "decision_text": "Áp dụng quy tắc đã được reviewer xác nhận cho tình huống này.",
  "guideline_ref": "R01",
  "supersedes_revision_id": null,
  "change_reason": null
}
```

Ví dụ nội dung trên minh họa DTO, không tự phê duyệt quy tắc annotation. Approve đầu tiên chỉ từ open; có ít nhất một ảnh và cvat_url thật. Request_info chỉ từ open; reject từ open/needs_info. Với request_info/reject chỉ nhận expected_version/action/reason, các decision field phải vắng hoặc null. Reason luôn bắt buộc.

Approve trên case resolved dùng supersedes_revision_id chính xác revision mới nhất, change_reason bắt buộc; tạo revision_no tiếp theo. Với r1, supersedes/change_reason phải null. Reviewer phải khác creator. Hệ thống không nhận approved_by/approved_at, không sửa revision cũ, không dùng reference_notes như quyết định mặc định.

HTTP 201:

```json
{
  "case_id": 101,
  "case_status": "resolved",
  "row_version": 3,
  "review": {"id":51,"action":"approve","reason":"Đối tượng vẫn đủ thông tin để xác định cách gán nhãn theo guideline đang review.","actor":{"id":2,"display_name":"Reviewer demo"},"created_at":"2026-12-05T08:10:00.000Z"},
  "decision_revision": {"id":201,"case_id":101,"revision_no":1,"decision_text":"Áp dụng quy tắc đã được reviewer xác nhận cho tình huống này.","rationale":"Đối tượng vẫn đủ thông tin để xác định cách gán nhãn theo guideline đang review.","guideline_ref":"R01","approved_by":{"id":2,"display_name":"Reviewer demo"},"approved_at":"2026-12-05T08:10:00.000Z","supersedes_revision_id":null,"publication_status":"unpublished"}
}
```

Request_info/reject trả decision_revision=null. Ghi event/revision/case timestamps/row_version/audit cùng transaction. Mất quyền trả 403, trạng thái hoặc supersedes/version cũ trả 409; thiếu dữ liệu/cvat thật trả 422. Khi cập nhật quyết định, change_reason cần lưu trong audit payload, không thay rationale cũ.

GET `/cases/{case_id}/history?page=1&page_size=20` trả `{items,page,page_size,total}`, mỗi item `{review,decision_revision}` như response trên; thứ tự review.created_at_desc, id_desc, page_size tối đa 100. Không trả reference_notes/gold. CaseDetail latest_decision có publication_status, không đánh dấu can_reuse=true cho quyết định unpublished.

## 6. Hợp đồng release/export — T17/T18

### 6.1. Draft và publish

POST `/guideline-releases` body:

```json
{"project_id":1,"version_label":"v1","change_reason":"Bản phát hành đầu tiên đã qua review.","guideline_markdown":"# Quy tắc chung\nNội dung minh họa đã được người phụ trách xác nhận.","supersedes_release_id":null,"revision_ids":[201]}
```

Chỉ reviewer, cùng project, revision IDs không trùng case. Tạo draft và release_items snapshot từ revision, 201 trả ReleaseDetail. GET `/guideline-releases?project_id=1&page=1&page_size=20` sắp created_at_desc/id_desc; annotator chỉ thấy published, reviewer thấy cả draft, cùng list envelope. GET `/guideline-releases/{id}` trả ReleaseDetail; draft chỉ reviewer xem.

List trả metadata ReleaseDetail, bỏ `items` để tránh tải toàn bộ snapshots; GET detail mới có items. Version 1–40 ký tự, change_reason 1–10000, guideline_markdown 1–100000; draft có thể chưa chọn revision, nhưng publish phải có case và nội dung guideline không chỉ là khoảng trắng. Phần triển khai/bàn giao cụ thể ở [T17_HANDOFF.md](T17_HANDOFF.md).

ReleaseDetail gồm id/project_id/version_label/status/row_version/change_reason/guideline_markdown/supersedes_release_id/created_by/created_at/published_by/published_at/is_current/items. created_by/published_by là `{id,display_name}` hoặc null khi chưa publish. Mỗi item `{id,case_id,revision_id,snapshot}`; snapshot có shape `{schema_version:1,case:{...},decision:{...}}`. case chứa toàn bộ trường snapshot case/timestamps/project name/creator/attachments như DATA_MODEL, decision chứa id/case_id/revision_no/decision_text/rationale/guideline_ref/approved_by/approved_at/supersedes_revision_id. Không lưu publication_status/can_reuse biến động vào snapshot bất biến. Không dựa vào case detail hiện tại khi xem release.

PATCH `/guideline-releases/{id}` chỉ draft, nhận expected_version và tập con change_reason/guideline_markdown/revision_ids. Danh sách revision_ids nếu gửi là thay toàn bộ items của draft, không delta; version_label/project/supersedes không đổi, draft mới được tạo lại nếu chọn sai. HTTP 200 ReleaseDetail row_version+1. Published trả 409 IMMUTABLE_RELEASE.

POST `/guideline-releases/{id}/publish` body:

```json
{"expected_version":1,"expected_current_release_id":null,"acknowledged_removed_case_ids":[]}
```

Phải có ít nhất một item, tất cả revision mới nhất đã duyệt trong cùng project, ảnh/hash tồn tại, guideline chung không rỗng. expected_current_release_id và supersedes_release_id phải cùng trỏ current release (hoặc cả null khi đầu tiên). Nếu case bị bỏ khỏi bản trước, acknowledged_removed_case_ids phải đúng tập mã ID bị bỏ; backend trả lỗi chi tiết các ID cần xác nhận khi lệch. Không tự copy tất cả revision sang release mới.

HTTP 200 ReleaseDetail status=published, is_current=true. Transaction khóa ngắn: kiểm draft version/current pointer/revision → snapshot → published fields → project current pointer → first_usable_at còn null → audit. Tranh chấp trả 409; ảnh thiếu/hash sai trả 409 SNAPSHOT_SOURCE_MISSING; sai project hoặc item chưa được duyệt trả 422. Publish lại một release đã published trả 409 IMMUTABLE_RELEASE, không đổi timestamp.

T17 trả `REVISION_NOT_LATEST` khi có revision mới hơn draft; `RELEASE_NOT_CURRENT` khi expected current/supersedes lệch pointer; `REMOVAL_ACK_REQUIRED` kèm `fields[].required_case_ids` khi tập case bị bỏ chưa được xác nhận đúng; `INVALID_REVISION` cho revision thiếu/chưa approve/sai project/trùng case; `SNAPSHOT_INVALID` khi source snapshot không hợp lệ. Bản published chỉ thay `is_current` suy ra khi bản sau phát hành; content/tên/ngày trong snapshot và release bất biến.

### 6.2. Export

GET `/guideline-releases/{release_id}/export?format=markdown` hoặc `pdf`. Format sai 422; chưa login 401; draft 409 RELEASE_NOT_PUBLISHED; release không có 404. Thành công 200 với attachment filename được sanitize, Content-Type `text/markdown; charset=utf-8` hoặc `application/pdf`.

Nguồn duy nhất là ReleaseDetail snapshot và bytes ảnh bất biến; export có project/version/release_id, case_code, revision_no, câu hỏi, quyết định/lý do/quy tắc, người/ngày duyệt, ngày publish và nguồn ảnh. Thiếu ảnh/hash sai trả 409 SNAPSHOT_SOURCE_MISSING; không xuất một tài liệu có vẻ đầy đủ nhưng mất ảnh.

PDF nhúng ảnh và font TTF tiếng Việt. Markdown là file .md, ảnh dẫn đường link API ổn định theo attachment ID (cần đăng nhập); ghi rõ giới hạn offline. Markdown offline đóng gói ZIP ảnh là backlog, không giả hứa link ảnh private dùng được ngoài app. Bản lịch sử có nhãn lịch sử, không thay nội dung snapshot.

## 7. Hợp đồng reuse/ảnh hưởng — T20

POST `/reuse-events` body:

```json
{"release_item_id":401,"revision_id":201,"target_task_key":"cvat:example/task:8/job:20/frame:35/case:A","target_cvat_url":"https://cvat.example.org/tasks/8/jobs/20?frame=35","scene_key":"scene-example-002","application_note":"Đã dùng quyết định để xử lý tình huống mới này.","attempt_id":null}
```

Actor từ session; data_kind=pilot khi nối attempt thật được điều phối xác nhận, nếu không có attempt thì theo loại case nguồn demo/operational. Case mẫu đã duyệt/phát hành có thể được dùng trong pilot thật mà không đổi loại dữ liệu của case. target_task_key ổn định cho tình huống đích, không tạo giá trị ngẫu nhiên mỗi lần click; dự kiến kết hợp host/task/job/frame/case hoặc mã trial do Vũ cấp. Không dùng task Git T05/T09 làm task áp dụng annotation. Scene phải khác source_scene_key/tình huống nguồn; người dùng xác nhận thật, reviewer/pilot protocol kiểm độc lập, hệ thống không thể chứng minh scene độc lập chỉ bằng hai chuỗi khác nhau.

Chỉ current release published; release_item/revision phải khớp; pilot cần attempt phase=pilot/method=app cùng participant đã map vào user và cùng project. Lượt còn in_progress có thể ghi reuse trước khi chốt đáp án; báo cáo pilot chỉ đếm khi lượt valid/completed. Không nhận data_kind hay user_id từ client.

Khi liên kết attempt, scene_key của reuse phải khớp scene_key của attempt; không dùng một lượt của scene khác để tăng số reuse của cohort pilot. Sai scene trả 422 trước khi ghi event/audit. Retry đã tồn tại vẫn theo luật idempotency bên dưới.

201 trả `{id,user_id,release_item_id,revision_id,target_task_key,scene_key,application_note,attempt_id,data_kind,created_at,deduplicated:false}`. Cùng UNIQUE user/task/revision và cùng metadata nghiệp vụ trả 200 cùng event với deduplicated=true; created_at không đổi. Metadata khác cùng khóa trả 409 DUPLICATE_CONFLICT. Kiểm duplicate hiện có trước kiểm current release: retry của event đã ghi hợp lệ vẫn trả bản cũ khi current release đã đổi; insert mới từ bản cũ trả 409 RELEASE_NOT_CURRENT. Không tăng metrics khi chỉ GET case/ảnh.

GET `/decision-revisions/{revision_id}/impacted-tasks?page=1&page_size=20`: reviewer, 200 list envelope, item `{target_task_key,users:[{id,display_name}],first_used_at,last_used_at,scene_keys}`. DISTINCT task, gom các event liên quan revision; báo việc cần xem lại chứ không tuyên bố annotation sai. Không có reuse trả rỗng; revision không tồn tại 404.

## 8. Hợp đồng metrics — T20, UI T21

GET `/metrics?project_id=1&from=2026-12-01T00:00:00Z&to=2026-12-21T00:00:00Z&data_kind=operational`. Reviewer; project_id/from/to bắt buộc, from<to, data_kind=operational/pilot/demo. Pilot yêu cầu protocol_version, không gộp protocol. Cửa sổ `[from,to)` UTC, generated_at là thời điểm quan sát báo cáo.

Response luôn có `{project_id,from,to,data_kind,protocol_version,generated_at,operational,evaluation,reuse}`. data_kind=operational/demo có operational, evaluation=null; data_kind=pilot có evaluation, operational=null. protocol_version=null khi không đánh giá. reuse gồm event_count và distinct_source_case_count/distinct_target_task_count của cohort tương ứng.

Ví dụ chưa có log pilot (minh họa hợp đồng, không phải kết quả):

```json
{
  "project_id":1,
  "from":"2026-12-01T00:00:00.000Z",
  "to":"2026-12-21T00:00:00.000Z",
  "data_kind":"pilot",
  "protocol_version":"pilot-v0.1",
  "generated_at":"2026-12-05T08:00:00.000Z",
  "operational":null,
  "evaluation":{
    "baseline":{"n_total":0,"n_completed":0,"n_valid":0,"n_timed":0,"n_graded":0,"n_correct":0,"n_timed_out":0,"n_abandoned":0,"mean_seconds":null,"median_seconds":null,"accuracy":null},
    "pilot":{"n_total":0,"n_completed":0,"n_valid":0,"n_timed":0,"n_graded":0,"n_correct":0,"n_timed_out":0,"n_abandoned":0,"mean_seconds":null,"median_seconds":null,"accuracy":null},
    "time_reduction_ratio":null
  },
  "reuse":{"event_count":0,"distinct_source_case_count":0,"distinct_target_task_count":0}
}
```

Operational object: case_count, pending_count, first_decision_count, usable_count, mean_decision_seconds, median_decision_seconds, mean_answer_seconds, median_answer_seconds. Case cohort lọc theo created_at; latency approve/release tính đến generated_at, pending gồm chưa có first_usable_at dù đã được duyệt. Không cho rằng case rejected đã có câu trả lời dùng được. Mean answer chỉ case usable; mean decision chỉ case có first_decided_at; mẫu số công bố bằng các count tương ứng.

Evaluation cohort lọc theo attempt.started_at/protocol/data_kind và phase; n_total tất cả, n_completed outcome completed, n_valid is_valid=true, n_timed valid+completed có elapsed, n_graded trong tập n_timed và is_correct khác null, n_correct là số true trong n_graded. Accuracy=n_correct/n_graded; các timeout/abandoned công bố riêng. Mean/median theo n_timed; time_reduction_ratio=1-pilot_mean/baseline_mean chỉ khi hai mean có mẫu, baseline_mean>0, protocol đã được Vũ xác nhận và baseline dùng duy nhất một method (static_guideline hoặc mentor) so với app ở pilot; không dữ liệu thì null. Nếu trộn các baseline method trong cùng protocol, trả 422 yêu cầu tách cohort thay vì gộp mean.

Reuse operational/demo lọc event.created_at trong cửa sổ và đúng data_kind; reuse pilot theo cohort attempts valid+completed ở trên, không cắt thêm theo ngày event để tránh mất lượt kết thúc sát cửa sổ. Dedupe do UNIQUE trong database; count case khác count lượt. Tỷ lệ/timestamps chưa đo không thay bằng 0, UI hiển thị Chưa đo. Không trả gold, answer_text hoặc thông tin định danh người tham gia trong metrics.

## 9. Hợp đồng kiểm chứng và nhận bàn giao

| Ca kiểm sau khi có code | Task / TC | Kỳ vọng |
|---|---|---|
| Tạo multipart hợp lệ, restart, đọc lại | T09 / TC01 | Case và bytes ảnh còn; ID/metadata đúng |
| Thiếu question/file ảnh lỗi/ảnh quá lớn | T09 / TC01 | Lỗi đúng mã; không lưu case nửa chừng |
| q có/không dấu, token nhiều từ, tag/status kết hợp, page rỗng | T09/T14 / TC02 | Kết quả thật; không lọc giả frontend |
| Filter release trước module T17 | T09 | FEATURE_NOT_READY, không bỏ qua query |
| Annotator tự gọi approve, user inactive, sai CSRF | T10/T15 / TC04 | 401/403, không ghi review/revision |
| Hai review cùng expected_version | T10 / TC05 | Một thành công, một 409, chỉ một revision |
| r1/v1 rồi r2/v1.1, sửa display name/case làm việc | T17/T19 / TC06 | Snapshot v1 không đổi; effective đúng current release |
| Export v1/v1.1, ảnh thiếu, tiếng Việt | T18 / TC07 | Snapshot đúng, lỗi rõ, không silently bỏ ảnh |
| Reuse cùng key hai request/đồng thời; revision cũ | T20 / TC08–TC09 | Không đếm trùng; insert cũ bị chặn, truy task cũ được |
| Metrics 5 log đã biết và tập không có log | T20/T21 / TC10 | Count/mẫu số đối chiếu được; null đúng |
| Restore database và ảnh snapshot | T22/T30 / TC11 | Case, release, ảnh/hash khôi phục đủ |

Đây là ca kiểm dự kiến, chưa có kết quả test ứng dụng. Hòa review DTO/màn hình; Tùng review route review/release/export; Vũ review seed/timing semantics; Văn xác nhận điều chỉnh mốc nếu có. Chỉ ghi Done khi có review và evidence thật.
