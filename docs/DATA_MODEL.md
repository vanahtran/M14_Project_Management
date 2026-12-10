# T05 — Data dictionary, ERD và quy tắc dữ liệu

Ngày 05/12/2026 · Owner: Đinh Hữu Minh · Reviewer: Nguyễn Huy Thiên Hòa.

**Trạng thái:** thiết kế chờ review, chưa có database/migration được triển khai. Phạm vi bảng được chia theo task; không yêu cầu tạo toàn bộ schema trong T09. Đọc cùng [ARCHITECTURE](ARCHITECTURE.md) và [API](API.md).

## 1. Quy ước

- PK `id`: INTEGER dương do database cấp, bất biến. ID API là số; `case_code` như `ADAS-001` là mã nghiệp vụ riêng, giữ khi import.
- FK mặc định `ON DELETE RESTRICT`; vô hiệu hóa user/project thay vì xóa lịch sử. Mọi connection SQLite bật foreign keys; không dựa riêng vào ORM.
- Thời gian: UTC, ISO 8601 có hậu tố `Z` ở API, độ chính xác millisecond; database lưu chuỗi chuẩn cùng định dạng. UI hiển thị giờ địa phương. Thời gian hệ thống do server cấp, không nhận timestamp duyệt/phát hành từ client.
- `TEXT` có giới hạn ở DTO; enum dùng `CHECK`; JSON lưu bằng kiểu JSON của SQLAlchemy, validate cấu trúc trước khi ghi. `NULL` khác chuỗi rỗng và khác số 0.
- `data_kind`: `demo`, `operational`, `pilot`. Import seed hiện tại luôn `demo`. Case người dùng tạo bình thường là `operational`; pilot chỉ ghi trong phiên đã được điều phối xác nhận. Client không tự nâng dữ liệu demo thành pilot.
- Nội dung gốc giữ dấu tiếng Việt. `search_text` là dữ liệu dẫn xuất theo thuật toán trong ARCHITECTURE, có thể rebuild, không phải nguồn export.
- Snapshot có `schema_version: 1`; có thể bổ sung migration định dạng về sau nhưng không sửa snapshot đã phát hành.

## 2. ERD

```mermaid
erDiagram
    users ||--o{ sessions : authenticates
    users ||--o{ edge_cases : creates
    projects ||--o{ edge_cases : contains
    edge_cases ||--o{ attachments : illustrates
    edge_cases ||--o{ review_events : reviewed
    users ||--o{ review_events : performs
    review_events ||--o| decision_revisions : approves
    edge_cases ||--o{ decision_revisions : versions
    projects ||--o{ guideline_releases : owns
    guideline_releases ||--o{ release_items : contains
    decision_revisions ||--o{ release_items : snapshots
    release_items ||--o{ reuse_events : applied
    users ||--o{ reuse_events : confirms
    answer_attempts o|--o{ reuse_events : supports
    projects ||--o{ answer_attempts : evaluates
    users ||--o{ activity_logs : acts
```

Self-FK: revision có `supersedes_revision_id`; release có `supersedes_release_id`. `projects.current_release_id` là con trỏ tới release đang áp dụng; không sửa trạng thái/content của bản lịch sử để chuyển con trỏ.

## 3. Nền tảng cho T09 và T10

### 3.1. `users`

| Trường | Kiểu / ràng buộc | Ý nghĩa |
|---|---|---|
| `id` | INTEGER PK | Identity nội bộ |
| `username` | TEXT NOT NULL UNIQUE, 3–64 | Chuẩn hóa lowercase, không dùng display name để đăng nhập |
| `display_name` | TEXT NOT NULL, 1–120 | Tên hiển thị |
| `password_hash` | TEXT NOT NULL | Argon2id; không xuất qua API/log |
| `role` | TEXT NOT NULL CHECK `annotator/reviewer` | Quyền server |
| `participant_code` | TEXT NULL UNIQUE, tối đa 40 | Mã ẩn danh nếu user tham gia pilot; không bắt buộc cho user thường |
| `is_active` | BOOLEAN NOT NULL DEFAULT true | Khóa tài khoản, session bị từ chối ngay |
| `created_at` | UTC NOT NULL | Server cấp |

### 3.2. `sessions`

| Trường | Kiểu / ràng buộc | Ý nghĩa |
|---|---|---|
| `id` | INTEGER PK | Không phải secret cookie |
| `user_id` | FK users.id NOT NULL | Chủ session |
| `token_hash` | TEXT NOT NULL UNIQUE | Hash token ngẫu nhiên, token gốc chỉ ở cookie |
| `csrf_token` | TEXT NOT NULL | Token CSRF ngẫu nhiên gắn session, lưu phía server để nhiều tab dùng cùng token |
| `created_at`, `expires_at` | UTC NOT NULL | Hết hạn tuyệt đối 8 giờ; expires sau created |
| `revoked_at` | UTC NULL | Logout thu hồi |

Không ghi token/CSRF/password vào activity log hoặc body lỗi. API chỉ trả CSRF token cho chính session đang xác thực theo API.md; không trả token_hash. Có CSRF token riêng lẻ không thay thế được session cookie.

### 3.3. `projects`

| Trường | Kiểu / ràng buộc | Ý nghĩa |
|---|---|---|
| `id` | INTEGER PK | Project annotation |
| `name` | TEXT NOT NULL UNIQUE, 1–100 | Ví dụ minh họa `ADAS-2D-Street` |
| `description` | TEXT NOT NULL DEFAULT empty | Phạm vi annotation |
| `is_active` | BOOLEAN NOT NULL DEFAULT true | Cho phép nhận case mới |
| `current_release_id` | FK guideline_releases.id NULL, T17 thêm | Bản hiện hành; phải cùng project và đã published |
| `created_at` | UTC NOT NULL | Server cấp |

Project ban đầu được import từ tên seed; không cần CRUD project UI trong T09. T17 thêm FK/con trỏ qua migration. Không nhận case mới vào project vô hiệu hóa; dữ liệu cũ vẫn đọc được.

### 3.4. `edge_cases`

| Trường | Kiểu / ràng buộc | Ý nghĩa |
|---|---|---|
| `id` | INTEGER PK | ID API |
| `case_code` | TEXT NOT NULL UNIQUE, 1–40 | Seed giữ `ADAS-001`; case mới dùng `CASE-` + mã ngẫu nhiên server cấp |
| `project_id` | FK projects.id NOT NULL | Phạm vi annotation |
| `created_by` | FK users.id NOT NULL | Actor thật, từ session/importer |
| `title` | TEXT NOT NULL, 1–200 sau trim | Tiêu đề |
| `description` | TEXT NOT NULL DEFAULT empty, tối đa 10000 | Bối cảnh bổ sung |
| `question` | TEXT NOT NULL, 1–10000 sau trim | Câu hỏi bắt buộc |
| `category` | TEXT NULL, tối đa 80 | Danh mục tùy chọn; không suy từ tag đầu tiên |
| `tags` | JSON NOT NULL DEFAULT [] | Tối đa 10 tag không trùng, mỗi tag 1–40 ký tự; trim/lowercase |
| `cvat_url` | TEXT NULL, tối đa 2048 | URL thật trong host allowlist T07; placeholder không vào trường này |
| `source_scene_key` | TEXT NOT NULL, tối đa 120 | Mã scene từ manifest nguồn; nếu chưa có dùng image: + hash ảnh đầu, không coi đó là xác nhận scene độc lập |
| `status` | TEXT NOT NULL DEFAULT open | CHECK `open/needs_info/resolved/rejected` |
| `row_version` | INTEGER NOT NULL DEFAULT 1, CHECK > 0 | Optimistic concurrency |
| `reference_notes` | JSON NULL | Đáp án/guideline tham chiếu seed; chỉ reviewer đọc |
| `import_metadata` | JSON NULL | Mã/tên nguồn, CVAT placeholder, source manifest; không xác thực identity |
| `data_kind` | TEXT NOT NULL | CHECK như mục 1 |
| `search_text` | TEXT NOT NULL | Dẫn xuất từ case và revision được phép tìm |
| `created_at`, `updated_at` | UTC NOT NULL | Thời điểm thật của thao tác |
| `first_decided_at` | UTC NULL | Lần đầu approve, không reset khi có revision mới |
| `first_usable_at` | UTC NULL, T17 dùng | Lần đầu case có trong release published, không reset |

Không lưu `latest_revision_id`; truy revision_no lớn nhất khi cần, tránh con trỏ kép và vòng FK ở T09. `status` do server workflow quản lý, không thuộc body tạo/sửa case. Case đã resolved/rejected không sửa nội dung qua PATCH; điều chỉnh quyết định đi qua review/revision mới. Không đổi project của case sau tạo.

### 3.5. `attachments`

| Trường | Kiểu / ràng buộc | Ý nghĩa |
|---|---|---|
| `id` | INTEGER PK | ID tải ảnh |
| `case_id` | FK edge_cases.id NOT NULL | Case sở hữu |
| `uploaded_by` | FK users.id NOT NULL | Actor thật |
| `storage_key` | TEXT NOT NULL UNIQUE | Tên tương đối do server sinh, không nhận đường dẫn client |
| `original_filename` | TEXT NOT NULL, tối đa 255 | Chỉ dùng hiển thị sau sanitize |
| `mime_type` | TEXT NOT NULL | CHECK image/jpeg hoặc image/png; kiểm bằng decoder |
| `size_bytes` | INTEGER NOT NULL CHECK > 0 | Tối đa 5 MiB/file |
| `width`, `height` | INTEGER NOT NULL CHECK > 0 | Tối đa 40 triệu pixel/ảnh |
| `sha256` | TEXT NOT NULL, 64 hex | Hash bytes đã lưu |
| `source_ref` | TEXT NOT NULL, 1–500 | Mục SOURCES hoặc bằng chứng nguồn do người tải cung cấp |
| `source_note` | TEXT NOT NULL, 1–2000 | Quyền sử dụng/attribution theo nguồn |
| `created_at` | UTC NOT NULL | Thời điểm lưu |

Một case tối đa 5 ảnh, tổng request tối đa 25 MiB bytes ảnh, kiểm thêm overhead multipart ở web server. Không thay bytes dưới một storage_key. Không cung cấp DELETE attachment trong MVP; ảnh đã nằm trong revision/release được giữ phục vụ export/restore. Metadata nguồn do reviewer xác nhận, không coi chuỗi `source_note` là bằng chứng pháp lý tự động.

### 3.6. `review_events` — Tùng triển khai T10

| Trường | Kiểu / ràng buộc | Ý nghĩa |
|---|---|---|
| `id` | INTEGER PK | Sự kiện review bất biến |
| `case_id` | FK edge_cases.id NOT NULL | Case được xử lý |
| `actor_id` | FK users.id NOT NULL | Reviewer từ session |
| `action` | TEXT NOT NULL | CHECK `approve/request_info/reject` |
| `reason` | TEXT NOT NULL, 1–10000 | Lý do bắt buộc cho mọi action |
| `from_status`, `to_status` | TEXT NOT NULL | Chuyển trạng thái được service kiểm |
| `created_at` | UTC NOT NULL | Server cấp |

### 3.7. `decision_revisions` — model bàn giao T10, bất biến/release hoàn thiện T17

| Trường | Kiểu / ràng buộc | Ý nghĩa |
|---|---|---|
| `id` | INTEGER PK | Revision được approve |
| `case_id` | FK edge_cases.id NOT NULL | Case nguồn |
| `review_event_id` | FK review_events.id NOT NULL UNIQUE | Event approve tương ứng |
| `revision_no` | INTEGER NOT NULL CHECK > 0 | UNIQUE(case_id, revision_no), bắt đầu 1 |
| `decision_text` | TEXT NOT NULL, 1–20000 | Nội dung xử lý |
| `rationale` | TEXT NOT NULL, 1–10000 | Lý do, bằng reason của event approve |
| `guideline_ref` | TEXT NOT NULL, 1–500 | Mã/quy tắc tham chiếu, không đồng nghĩa release_id |
| `approved_by` | FK users.id NOT NULL | Bằng actor của event approve |
| `approved_at` | UTC NOT NULL | Bằng thời điểm event approve |
| `supersedes_revision_id` | FK decision_revisions.id NULL | Cùng case, revision liền trước; NULL ở r1 |
| `case_snapshot` | JSON NOT NULL | schema_version; case_code/project_id/project_name/title/description/question/category/tags/cvat_url/source_scene_key/data_kind/created_at/updated_at; creator id/tên; danh sách attachment id/hash/nguồn; tên người duyệt tại lúc approve |

Revision được tạo chỉ khi approve thành công; không có revision draft hoặc status có thể sửa. Reference answer nháp nằm riêng trong reference_notes. T10 phải INSERT-only cho revision; T17 bổ sung/kiểm chứng các guard database chống UPDATE/DELETE và snapshot release. FK chéo bổ sung UNIQUE(id, case_id) để release_items xác thực revision thuộc case. Self-FK cùng case được bảo vệ bằng composite FK `(supersedes_revision_id, case_id)` và UNIQUE trên supersedes_revision_id khác NULL để không phân nhánh chuỗi revision.

## 4. Guideline release — T17, export dùng ở T18

### 4.1. `guideline_releases`

| Trường | Kiểu / ràng buộc | Ý nghĩa |
|---|---|---|
| `id` | INTEGER PK | Bản phát hành, không dùng chuỗi version làm FK |
| `project_id` | FK projects.id NOT NULL | Project |
| `version_label` | TEXT NOT NULL, 1–40 | UNIQUE(project_id, version_label); ví dụ v1, v1.1 |
| `status` | TEXT NOT NULL | CHECK draft/published; published không sửa thành draft |
| `row_version` | INTEGER NOT NULL DEFAULT 1 | CAS khi sửa/phát hành draft |
| `change_reason` | TEXT NOT NULL, 1–10000 | Lý do thay đổi |
| `guideline_markdown` | TEXT NOT NULL, 1–100000 | Quy tắc chung; copy nội dung tại lúc publish, không đọc file làm việc khi export |
| `supersedes_release_id` | FK guideline_releases.id NULL | Bản hiện hành mà bản mới thay thế, cùng project |
| `created_by` | FK users.id NOT NULL | Actor tạo draft |
| `creator_name` | TEXT NOT NULL | T17 giữ tên actor tại lúc tạo draft, không đọc lại tên live khi export |
| `created_at` | UTC NOT NULL | Thời điểm tạo |
| `published_by` | FK users.id NULL | NOT NULL khi published |
| `publisher_name` | TEXT NULL | T17 giữ tên actor tại lúc publish; NULL khi draft |
| `published_at` | UTC NULL | NOT NULL khi published |

Bản published và release_items tương ứng bất biến. `is_current` được tính từ projects.current_release_id, không ghi vào release. Publish transaction kiểm con trỏ hiện hành bằng expected_current_release_id; cập nhật con trỏ và first_usable_at cùng transaction. Composite FK `(supersedes_release_id, project_id)` → releases(id, project_id) và projects(current_release_id, id) → releases(id, project_id) bảo vệ cùng project; thêm UNIQUE(id, project_id) ở releases.

T17 thực tế trên SQLite: supersedes và release_items dùng FK ghép như thiết kế. Riêng current pointer dùng FK một cột + trigger INSERT/UPDATE bắt buộc target cùng project, đã published; cột nullable thêm trực tiếp để tránh rebuild bảng projects đang được T09 tham chiếu. Xem [SQLite ADD COLUMN](https://www.sqlite.org/lang_altertable.html#alter_table_add_column). Không tắt foreign_keys. Các trigger bất biến T09 được giữ nguyên. Tên creator/publisher được lưu riêng như trên để bản lịch sử không đổi attribution sau khi user đổi tên.

### 4.2. `release_items`

| Trường | Kiểu / ràng buộc | Ý nghĩa |
|---|---|---|
| `id` | INTEGER PK | Mục snapshot |
| `release_id` | FK guideline_releases.id NOT NULL | Release sở hữu |
| `project_id` | FK projects.id NOT NULL | Phục vụ FK chéo cùng project |
| `case_id` | FK edge_cases.id NOT NULL | UNIQUE(release_id, case_id) |
| `revision_id` | FK decision_revisions.id NOT NULL | Revision được chọn rõ ràng |
| `snapshot_json` | JSON NOT NULL | Case snapshot từ revision + decision/rationale/guideline_ref/approved_by/approved_at và tên hiển thị; schema_version=1 |
| `search_text` | TEXT NOT NULL | Chuẩn hóa nội dung snapshot này |

FK ghép `(release_id, project_id)` → releases, `(case_id, project_id)` → edge_cases, `(revision_id, case_id)` → revisions; thêm UNIQUE tương ứng ở bảng cha. Snapshot lấy từ revision cố định, không lấy câu hỏi/ảnh hiện tại. File bytes vẫn tham chiếu attachments bất biến bằng id/hash, không nhúng base64 vào JSON.

Release là tập đầy đủ, không phải delta. Khi publish, service so với release trước, liệt kê case bị bỏ/revision bị thay để reviewer xác nhận qua `acknowledged_removed_case_ids`. Mỗi case trong release mới dùng revision đã duyệt mới nhất tại thời điểm publish; nếu muốn thay quyết định cũ phải tạo revision mới trước. Các case không đổi vẫn giữ cùng revision. Không tự duyệt reference notes khi tạo release.

## 5. Reuse và phép đo — thiết kế cho T20

### 5.1. `answer_attempts`

| Trường | Kiểu / ràng buộc | Ý nghĩa |
|---|---|---|
| `id` | INTEGER PK | Một người trả lời một câu hỏi trong một lượt |
| `project_id` | FK projects.id NOT NULL | Phạm vi đo |
| `recorded_by` | FK users.id NOT NULL | Người ghi log thật |
| `participant_code` | TEXT NOT NULL, 1–40 | Mã ẩn danh; có thể là người ngoài không có tài khoản |
| `question_key`, `scene_key` | TEXT NOT NULL, 1–120 | Mã câu hỏi và scene độc lập; không suy độc lập từ tên file |
| `phase` | TEXT NOT NULL | CHECK baseline/pilot |
| `method` | TEXT NOT NULL | CHECK static_guideline/mentor/app |
| `protocol_version` | TEXT NOT NULL, 1–40 | Ví dụ pilot-v0.1; Vũ xác nhận |
| `attempt_no` | INTEGER NOT NULL DEFAULT 1 CHECK > 0 | Giữ lượt làm lại, không chọn lượt tốt nhất mà bỏ log cũ |
| `started_at`, `ended_at` | UTC NOT NULL / NULL | Thời gian thực của quan sát |
| `elapsed_seconds` | REAL NULL CHECK > 0 khi có | Thời lượng quan sát; không nhất thiết bằng chênh timestamp nếu protocol tạm dừng |
| `timing_source` | TEXT NOT NULL | CHECK server/manual_stopwatch |
| `pause_seconds` | REAL NOT NULL DEFAULT 0 CHECK >= 0 | Mô tả rõ khi có tạm dừng |
| `outcome` | TEXT NOT NULL | CHECK in_progress/completed/timed_out/abandoned |
| `is_correct` | BOOLEAN NULL | Chưa chấm là NULL; sai là false |
| `is_valid` | BOOLEAN NOT NULL DEFAULT true | Lượt lỗi vẫn giữ, loại thống kê có lý do |
| `exclusion_reason` | TEXT NULL | Bắt buộc nếu is_valid=false |
| `answer_text`, `note` | TEXT NULL, tối đa 10000 mỗi trường | Lưu riêng theo quyền reviewer, không phát gold |
| `data_kind` | TEXT NOT NULL | CHECK demo/pilot; baseline thật cũng data_kind=pilot, phân biệt bằng phase |
| `created_at` | UTC NOT NULL | Thời điểm nhập log, tách khỏi thời điểm quan sát |

UNIQUE(protocol_version, phase, participant_code, question_key, attempt_no). `ended_at >= started_at` khi có. Completed cần ended_at và elapsed_seconds dương. server timing dùng elapsed = ended-started-pause, manual_stopwatch giữ số quan sát và ghi cách đo; không thay log bằng số ước lượng. Pilot dùng method=app; baseline dùng static_guideline hoặc mentor. Quyền nhập/chấm kết quả do reviewer, T20 thống nhất với Vũ; T05 không thêm API thi/chấm điểm hoặc sửa gold.

### 5.2. `reuse_events`

| Trường | Kiểu / ràng buộc | Ý nghĩa |
|---|---|---|
| `id` | INTEGER PK | Sự kiện append-only |
| `user_id` | FK users.id NOT NULL | Người xác nhận áp dụng, từ session |
| `release_item_id` | FK release_items.id NOT NULL | Mục chính xác đã dùng |
| `revision_id` | FK decision_revisions.id NOT NULL | Phải bằng revision của release_item |
| `attempt_id` | FK answer_attempts.id NULL | Bắt buộc cho data_kind=pilot; cùng project, participant của user, phase=pilot, method=app |
| `target_task_key` | TEXT NOT NULL, 1–200 | Mã task/tình huống đích ổn định, không phải project chung |
| `target_cvat_url` | TEXT NULL, tối đa 2048 | Bằng chứng vị trí nếu có |
| `scene_key` | TEXT NOT NULL, 1–120 | Scene đích khác tình huống nguồn |
| `application_note` | TEXT NOT NULL, 1–2000 | Xác nhận dùng như thế nào; không ghi chỉ xem trang |
| `data_kind` | TEXT NOT NULL | Ngữ cảnh sự kiện: pilot từ attempt thật, nếu không có attempt thì demo/operational theo case nguồn |
| `created_at` | UTC NOT NULL | Server cấp |

UNIQUE(user_id, target_task_key, revision_id), bảo vệ cả request lặp/đồng thời. UNIQUE(id, revision_id) ở release_items và FK ghép bảo vệ revision_id khớp release_item. User/participant được map từ tài khoản đã xác thực, không nhận user_id trong body.

Service khóa transaction ngắn để kiểm release còn hiện hành tại lúc insert; release cũ trả 409. Request lặp đúng cùng payload trả bản ghi cũ, không tăng count; cùng khóa nhưng metadata khác trả 409. Dữ liệu demo lặp theo cùng UNIQUE vẫn chỉ một lượt. Một lượt pilot thật có thể áp dụng case mẫu đã được reviewer duyệt/phát hành: event là pilot theo attempt nhưng case nguồn vẫn demo; không tạo hoặc nâng cấp KPI cho các click demo trước đó. Nếu không có attempt thì event từ case demo luôn là demo; case nguồn loại pilot bắt buộc có attempt. Impact query join revision → reuse_events, lấy DISTINCT target_task_key và giữ cả lần áp dụng trước đây; không xóa event khi release thay đổi.

### 5.3. `activity_logs`

| Trường | Kiểu / ràng buộc | Ý nghĩa |
|---|---|---|
| `id` | INTEGER PK | Sự kiện append-only |
| `actor_id` | FK users.id NOT NULL | Actor thực |
| `entity_type`, `entity_id` | TEXT + INTEGER NOT NULL | Loại/ID đối tượng; polymorphic, service kiểm đối tượng tồn tại |
| `action` | TEXT NOT NULL | Ví dụ case_created/review_approved/release_published |
| `payload` | JSON NOT NULL | ID liên quan, thay đổi không bí mật, request_id |
| `created_at` | UTC NOT NULL | Server cấp |

Audit ghi trong transaction của mutation, không là nguồn duy nhất để tính KPI. Không log secrets, raw session hoặc gold. T09 chỉ cần event case/attachment; các task sau thêm action khi có nghiệp vụ.

## 6. Workflow và transaction bắt buộc

| Tình huống | Trạng thái/đầu ra | Ràng buộc |
|---|---|---|
| Tạo case và ảnh | open, row_version=1 | Một đơn vị nghiệp vụ; validation/file lỗi thì không trả thành công case thiếu ảnh |
| Chủ case sửa open/needs_info | Giữ status, row_version+1 | Không sửa project/actor/timestamps; ảnh cũ không bị ghi đè |
| Chủ case gửi lại | needs_info → open | Endpoint resubmit, có ảnh/câu hỏi hợp lệ |
| Reviewer yêu cầu bổ sung | open → needs_info | Lý do bắt buộc; review_event + case + audit atomic |
| Reviewer từ chối | open/needs_info → rejected | Lý do; không tạo revision |
| Reviewer duyệt | open → resolved | Có ảnh và CVAT thật; tạo r1 + event + first_decided_at + audit atomic |
| Reviewer cập nhật quyết định | resolved → resolved | Body phải chỉ đúng supersedes_revision_id mới nhất và change_reason; tạo rN, giữ snapshot case |
| Publish guideline | draft → published | Snapshot + current_release_id + first_usable_at + audit atomic, CAS cả draft và current release |
| Xác nhận reuse | Append event | Release hiện hành, đúng revision/project, scene/task mới, UNIQUE |

Review chỉ thực hiện bởi reviewer khác creator. Các thay đổi bắt đầu bằng kiểm expected_version; update có điều kiện, không read-then-write không khóa. Tranh chấp trả 409 và rollback. DB guard từ chối UPDATE/DELETE revision đã duyệt, release published và items của published release. Không có API xóa case/revision/release trong MVP.

Chỉ số `first_decided_at` đo phản hồi mentor; `first_usable_at` đo quyết định chính thức đã phát hành. Quyết định r2 chưa publish không làm r1 mất hiệu lực trong release hiện hành. Khi r2 được publish thì reuse mới dùng r2; lịch sử r1 vẫn giữ nguyên.

## 7. Hợp đồng import seed hiện có

| Trường seed của Vũ | Đích | Quy tắc |
|---|---|---|
| `_schema_note` | Metadata lần import | Không hiển thị như case |
| `case_id` | edge_cases.case_code | Giữ nguyên ADAS-xxx; PK nội bộ được cấp mới |
| `project` | projects.name → project_id | Get/create theo tên chuẩn; không hardcode ID |
| `title`, `question`, `tags` | Trường tương ứng | Validate giống API; description mặc định empty, category NULL |
| `image_path` | File được copy vào UPLOAD_DIR + attachments | Chỉ đọc dưới `data/images/` đã resolve; source manifest + hash bắt buộc |
| `cvat_link` | cvat_url hoặc import_metadata.cvat_link_pending | Placeholder → NULL, lưu nguyên để T07 bổ sung; không mở như URL |
| `reference_answer`, `guideline_ref` | reference_notes | Chỉ reviewer; không tạo decision_revisions |
| `status=draft_for_review` | status=open, data_kind=demo | Chưa duyệt, chưa phát hành; không tự đặt approved_at |
| `created_by` | import_metadata.source_author | created_by thật là tài khoản chạy importer |

Importer dự kiến là script T12, không endpoint công khai T09. Toàn bộ lần import dùng transaction và manifest được kiểm trước. Import cùng case_code + payload/hash nguồn giống hệt là no-op, không reset thời gian hoặc tạo ảnh trùng. Cùng mã nhưng nội dung khác trả conflict/report; không tự overwrite case đã sửa/duyệt. Chọn 10 case T06 bằng danh sách mã trong manifest, không sửa/xóa 20 case còn lại của Vũ.

`data/SOURCES.md` hiện là tài liệu nguồn, chưa có manifest máy đọc; T12 cần bổ sung mapping đường dẫn → source_ref/source_note cùng Vũ trước import. Đó là dữ liệu bàn giao cần làm, không phải tính năng đã có.

`questions.json` và `gold_answers.json` không được importer case đọc. Case demo có thời gian import thật nhưng bị loại khỏi KPI thực tế. Tạo dữ liệu pilot thực cần phiên riêng do Vũ điều phối; không đổi cờ demo thành pilot trên các seed đã làm quen.

## 8. Index, migration và phép tính

Index dự kiến: mọi FK; edge_cases(project_id,status,created_at,id); revisions(case_id,revision_no); releases(project_id,published_at); release_items(release_id,case_id); reuse_events(revision_id,created_at); attempts(project_id,phase,data_kind). Các UNIQUE phía trên cũng là index. Quét search_text chấp nhận cho pilot nhỏ; không dựng FTS trước khi có vấn đề hiệu năng được đo.

T09 tạo users/sessions/projects/edge_cases/attachments/activity_logs; T10 thêm review_events/revisions bằng migration Minh phối hợp Tùng; T17 thêm releases/items/current_release_id và first_usable_at; T20 thêm attempts/reuse. Không dùng `create_all` để thay migration trên dữ liệu đã tồn tại. T17 có thể cần rebuild bảng SQLite bằng Alembic batch, kiểm restore dữ liệu trước khi áp dụng.

Metrics mặc định data_kind=operational cho vận hành, data_kind=pilot cho đánh giá; luôn công bố bộ lọc. Operational TTA lấy mean/median(first_usable_at-created_at) trên case đã có first_usable_at, kèm tổng case trong cohort created_at, số chưa trả lời và latency first_decided_at. Không trộn demo. Pilot thời gian tính trên lượt valid, completed có elapsed; tỷ lệ đúng chỉ trên lượt đã chấm, báo thêm n_timed/n_graded/n_total, không coi NULL là false.

Reuse pilot chỉ đếm event nối tới lượt valid và completed trong protocol/khoảng thời gian được chọn; accuracy báo riêng, không tự coi reuse là đáp án đúng. Đếm lượt = COUNT events hợp lệ; số case nguồn = COUNT DISTINCT case_id; số task = COUNT DISTINCT target_task_key. Không có lượt thì count=0, thời gian/tỷ lệ không có mẫu số thì NULL.

TTA vận hành là elapsed toàn thời gian UTC, chưa trừ ngoài giờ làm việc; phải ghi rõ khi báo cáo. Cửa sổ thống kê `[from,to)` UTC, case cohort theo created_at, reuse operational/demo theo event.created_at, evaluation cohort theo attempt.started_at. Reuse pilot nối theo cohort attempts valid/completed thay vì cắt thêm theo event.created_at. Câu trả lời sau cửa sổ vẫn được tính cho cohort đến thời điểm generated_at, pending_count công bố riêng. T20 dùng cùng quy tắc với API.md.
