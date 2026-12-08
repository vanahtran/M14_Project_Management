# T05 — Kiến trúc và lựa chọn công nghệ

| Thuộc tính | Giá trị |
|---|---|
| Ngày soạn | 05/12/2026 |
| Owner | Đinh Hữu Minh |
| Reviewer theo phân công | Nguyễn Huy Thiên Hòa |
| Phối hợp | Tùng: review/export/tích hợp; Vũ: seed/protocol; Văn: phạm vi |
| Trạng thái | Bản thiết kế để review; chưa có xác nhận của Hòa/Tùng hoặc nghiệm thu T05 |
| Phạm vi thay đổi | Tài liệu T05; không triển khai T09 |

## 1. Phạm vi và đầu vào

M14 là web app dùng bên cạnh CVAT để thống nhất quyết định annotation cho bounding box người/phương tiện trong ảnh đường phố. MVP gồm kho case có tìm kiếm, tạo câu hỏi có ảnh/link CVAT, review theo role, guideline có phiên bản và export Markdown/PDF, ghi nhận Time-to-answer và reuse.

Thiết kế bám [GUIDE](../GUIDE.md), [TEAM](../TEAM.md), [T05/T09/T10](../CONG_VIEC.md), bộ [seed hiện có](../data/cases/seed_cases.json) và [protocol của Vũ](PILOT_PROTOCOL.md). Seed hiện có 30 case nháp; mốc T06 chỉ yêu cầu 10 case có nguồn được review. Số bản ghi không chứng minh task đã nghiệm thu.

Hai hợp đồng đi kèm: [DATA_MODEL](DATA_MODEL.md) quy định dữ liệu/ràng buộc; [API](API.md) quy định request/response/quyền. Nếu thay tên trường hoặc hành vi, sửa cả ba tài liệu trong cùng PR và ghi bên nhận ảnh hưởng.

## 2. Phương án được chọn trong bản T05

| Thành phần | Lựa chọn | Lý do và giới hạn |
|---|---|---|
| Runtime | Python 3.11, môi trường ảo riêng | Mốc tương thích để nhóm dùng cùng runtime; T09 kiểm trên máy khác trước khi khóa dependency |
| API | FastAPI + Pydantic | Validation, hợp đồng dữ liệu và OpenAPI; phù hợp phân chia router/service |
| ORM | SQLAlchemy, API kiểu 2.x, đồng bộ | Một session/request; transaction rõ; chưa cần async database |
| Migration | Alembic | Lưu lịch sử schema; SQLite dùng batch migration khi cần |
| Database | SQLite, foreign keys bật trên mỗi connection | Đủ cho pilot nhỏ trên một instance; không chia sẻ file database giữa máy thành viên |
| Frontend | HTML/CSS/JavaScript theo module | Giữ bản đồ file của Hòa; không thêm React/Next.js vào scope hiện tại |
| Web serving | FastAPI phục vụ `src/frontend/` và `/api` cùng origin | Một ứng dụng để chạy/demo; frontend chỉ gọi API qua `js/api.js` |
| Auth | Tài khoản nội bộ, mật khẩu băm Argon2id, session cookie | Không dùng role do client khai báo; không cần OAuth/JWT cho MVP |
| Ảnh | File trong thư mục dữ liệu bền, metadata/hash trong SQLite | Không lưu binary/base64 trong bảng case hoặc JSON API |
| Tìm kiếm | Chuỗi chuẩn hóa tiếng Việt + truy vấn có tham số | Đủ cho vài chục case; chưa cần FTS/vector database |
| Kiểm thử sau T05 | pytest, API test, kiểm thủ công UI/export | Chỉ báo đạt khi có kết quả thực chạy |
| Export sau T17 | Markdown; PDF bằng ReportLab với font TTF tiếng Việt | Tùng sở hữu T18; khóa phiên bản và kiểm ảnh/font tại T18, không cài dependency ở T05 |

Đây là lựa chọn thiết kế của bản T05, chưa phải tuyên bố cả nhóm đã phê duyệt. T09 sẽ khóa phiên bản dependency thực tế sau khi cài và kiểm tương thích, không dùng nhãn `latest` làm hướng dẫn tái lập.

Streamlit giảm công dựng UI nhưng không khớp phân công frontend/API hiện có. Next.js/Supabase thêm thay đổi về auth, hosting và tích hợp. PostgreSQL là lựa chọn chuyển đổi khi cần nhiều instance hoặc nhiều writer; chưa cần ở pilot một instance. SQLite phù hợp website lưu lượng nhỏ/vừa khi file dữ liệu ở cùng máy ứng dụng; số người đồng thời chịu được phải đo trên môi trường thật, không mặc định một ngưỡng bảo đảm.

## 3. Kiến trúc chạy dự kiến

```mermaid
flowchart LR
    B[Trình duyệt của thành viên] -->|HTTPS / giao diện| W[FastAPI / static frontend]
    B -->|JSON / multipart / session| R[API routers]
    W --- R
    R --> A[Identity và kiểm quyền]
    A --> S[Services / transaction]
    S --> D[(SQLite trên ổ bền)]
    S --> F[Ảnh trên ổ bền]
    S --> E[Export từ release snapshot]
    B -->|Mở link thủ công| C[CVAT job / frame]
```

Chỉ mount `src/frontend/` làm static. Không mount gốc repo, `data/`, database, `work/` hoặc thư mục backup. API trả ảnh qua endpoint có xác thực. CVAT là hệ thống ngoài; app chỉ lưu/hiển thị link hợp lệ, không gọi URL người dùng nhập để tải nội dung.

### Bản đồ module dự kiến, chưa phải file đã triển khai

**Điều chỉnh auth 08/12/2026 theo Văn:** Tùng sở hữu auth/T15, dùng phần đã chuẩn bị trên nhánh `tung`; Minh review dự kiến và giữ DB/model. Các ghi nhận Minh cung cấp auth trong thiết kế T05 bên dưới là phân công cũ; xem TEAM.md, CONG_VIEC.md và T09_HANDOFF.md cho điểm nối hiện hành.

| Module | Trách nhiệm | Owner |
|---|---|---|
| `src/backend/app.py`, `db.py`, `models.py`, `schemas.py` | Khởi tạo, connection, model, DTO | Minh |
| `src/backend/auth.py`, `routes/auth.py` | Session, current user, role dependency | Minh |
| `src/backend/routes/cases.py`, `services/case_service.py` | Case, filter, upload | Minh |
| `src/backend/routes/reviews.py`, `services/review_service.py` | Duyệt/yêu cầu bổ sung/từ chối | Tùng, dùng model/auth của Minh |
| `src/backend/routes/guidelines.py`, `services/version_service.py` | Release và snapshot | Minh, T17 |
| `src/backend/routes/exports.py`, `services/export_service.py` | Markdown/PDF | Tùng, T18 |
| `src/backend/routes/reuse.py`, `routes/metrics.py`, `services/reuse_service.py` | Reuse, ảnh hưởng, metrics | Minh, T20 |
| `src/frontend/js/api.js`, `cases.js` và các màn hình | Gọi API, form, trạng thái tải/rỗng/lỗi | Hòa |
| `scripts/seed_data.py`, backup/restore | Công cụ tích hợp, không phải API công khai | Tùng phối hợp Minh/Vũ |

Router validate request và quyền; service thực hiện nghiệp vụ; database giữ FK/UNIQUE/CHECK. Một service mutation commit một lần; lỗi phải rollback toàn bộ. Model và auth là interface dùng chung, Tùng không sửa song song với Minh khi chưa thống nhất.

## 4. Quy tắc nghiệp vụ thống nhất trong thiết kế

### 4.1. Case, quyết định và hiệu lực

- Case có workflow `open`, `needs_info`, `resolved`, `rejected`; `resolved` nghĩa là reviewer đã có quyết định, không đồng nghĩa đã phát hành.
- Quyết định đã duyệt là một `decision_revision` bất biến, có snapshot câu hỏi/ảnh tại lúc duyệt. Sửa quyết định tạo revision mới, liên kết revision trước.
- Trong tuần 1, UI có thể hiển thị quyết định đã duyệt với nhãn **chưa phát hành** để demo review. Thư viện chính thức và reuse sau T17 chỉ dùng revision nằm trong release hiện hành của project.
- Release phát hành là một snapshot đầy đủ: quy tắc chung, case, quyết định, người duyệt, ảnh/hash và nguồn. Release mới có thể giữ revision cũ nếu reviewer xác nhận vẫn phù hợp; không tự coi tất cả revision cũ là hết hiệu lực.
- Export nhận `release_id` cố định. Sửa case, tên người hoặc guideline làm việc không được đổi tài liệu của release đã phát hành.
- Bản cũ vẫn xem/xuất được với nhãn lịch sử; không cho ghi reuse mới từ release không còn hiện hành. Khi một revision được thay thế, liệt kê task từng áp dụng revision đó để reviewer xem lại, không tự sửa annotation trong CVAT.

### 4.2. Role và phạm vi dữ liệu

MVP là một workspace của nhóm. Mọi tài khoản đã xác thực đọc được project/case trong workspace; chưa có đa tổ chức hoặc quyền riêng theo project. Có hai role `annotator` và `reviewer`; reviewer được phát hành guideline. Chưa xây màn hình quản trị tài khoản; khởi tạo tài khoản qua công cụ nội bộ, mật khẩu truyền ngoài Git.

Annotator chỉ sửa case mình tạo khi `open`/`needs_info`. Reviewer ghi review qua endpoint review, không sửa trực tiếp nội dung câu hỏi của người khác. Reviewer không duyệt case do chính mình tạo. Session, role và user active được kiểm trên server ở mọi thao tác.

Để T10/TC04 chạy được tuần 1, T09 cần cung cấp auth tối thiểu và dependency `get_current_user`/`require_reviewer`; T15 hoàn thiện quyền và bộ test. Đây là đề xuất thứ tự bàn giao để Hòa/Tùng review, không tự sửa giờ/task trong bảng nhóm. Nếu auth chưa có, route review phải đóng; không dùng header tự khai `X-Role` làm quyền tạm.

### 4.3. Sửa đồng thời và xử lý lỗi

`edge_cases.row_version` tăng sau mỗi lần sửa/upload/review. Client gửi `expected_version`; bản cũ trả `409 VERSION_CONFLICT` để tải lại. Duyệt, tạo revision, đổi trạng thái và audit cùng transaction. Phát hành release kiểm `expected_current_release_id` để tránh hai người ghi đè bản hiện hành.

File upload phải giới hạn kích thước, giải mã ảnh thật, tạo tên lưu phía server và không cho path traversal. Ghi file tạm rồi promote trước khi commit metadata; khi database rollback thì dọn file mới. Nếu process dừng đột ngột có thể còn file mồ côi; công cụ bảo trì kiểm metadata/hash để dọn, không xóa ảnh đang được snapshot tham chiếu.

### 4.4. Tìm kiếm và phiên bản

T09 hỗ trợ title/description/question; khi T10 có dữ liệu review, bổ sung decision_text/rationale của revision đã duyệt. `scope=all` dùng quản lý case; `scope=effective` dùng thư viện chính thức, chỉ tìm trong snapshot của release hiện hành. Chọn `release_id` cụ thể thì tìm trong snapshot của bản đó. Không trộn nội dung revision mới vào kết quả bản lịch sử.

Chuẩn hóa Unicode, bỏ dấu, đổi `đ` thành `d`, lowercase, gộp khoảng trắng; từ khóa nhiều token dùng AND, trong từng token tìm OR giữa các trường. Escape `%`/`_` khi dùng LIKE, bind mọi tham số. Cùng semantics khi có/không có dấu. Chưa làm semantic search, tìm gần đúng hoặc chấm điểm AI.

## 5. Seed và CVAT: tương thích dữ liệu của Vũ/Tùng

Importer sau T05 nhận nguyên cấu trúc `_schema_note` + `cases`, map theo mục 7 của [DATA_MODEL](DATA_MODEL.md). Không yêu cầu Vũ đổi dữ liệu trước khi nhóm review T05.

- `case_id` dạng `ADAS-001` là mã nghiệp vụ `case_code`, không phải PK số nội bộ.
- `reference_answer` và `guideline_ref` đi vào ghi chú review hạn chế quyền; không tạo approved revision, timestamp duyệt hoặc KPI giả.
- `created_by` là tên nguồn, không phải identity đăng nhập. Tài khoản chạy importer là actor thật.
- `TBD_PENDING_T07_...` được giữ trong metadata nguồn, `cvat_url=null`, UI hiện chưa có link thật. API nhập mới phải validate URL HTTP(S) và host CVAT trong cấu hình do T07 xác nhận; không mở placeholder.
- Ảnh seed phải có mục nguồn hợp lệ trong `data/SOURCES.md`; importer có manifest liên kết nguồn, file và hash. Nguồn hợp lệ/chấp thuận annotation do Vũ/reviewer xác nhận, không tự suy ra từ tên file.
- Pilot questions/gold không được tự đưa vào case library hoặc static app. `related_case_id` của câu hỏi pilot chỉ là gợi ý mapping, không phải bằng chứng reuse đã xảy ra.

## 6. Dữ liệu đo lường, chuẩn bị cho T20

Chốt thiết kế lưu được log từ đầu; chưa triển khai dashboard hoặc sửa protocol của Vũ trong T05.

| Chỉ số | Điểm bắt đầu/kết thúc và phạm vi |
|---|---|
| Operational Time-to-answer cho case mới | `edge_cases.created_at` → `first_usable_at`, khi lần đầu case được đưa vào release phát hành; báo thêm latency đến `first_decided_at` để phân biệt thời gian chờ phát hành |
| Thời gian trả lời baseline/pilot | Theo protocol v0.1 đang có: bắt đầu sau khi đọc xong câu hỏi, kết thúc khi chốt câu trả lời; `answer_attempts` giữ thời điểm, elapsed và cách đo |
| Reuse hợp lệ | Một lần xác nhận áp dụng revision có trong release hiện hành cho một task/scene khác; UNIQUE người + task áp dụng + revision |
| Case nguồn được tái sử dụng | Đếm DISTINCT case từ các reuse hợp lệ, bên cạnh tổng lượt reuse |

Không gộp latency case mới với thời gian tìm đáp án thành cùng một mean. Sự kiện demo bị loại khỏi báo cáo pilot; một lượt người tham gia thật áp dụng quyết định mẫu đã duyệt/phát hành vẫn có thể là sự kiện pilot, không đổi case nguồn thành dữ liệu thực tế. Mean/median phải đi kèm số lượt hoàn tất/tổng lượt, số sai/timeout; khi không có quan sát hợp lệ trả `null`, không trả thời gian 0.

Protocol hiện so guideline tĩnh với app, không đo quy trình hỏi mentor. Vũ/Văn cần xác nhận tên baseline, phân nhóm tương đương và cách ghi sự cố trước pilot chính thức; backend lưu `method`, `protocol_version` để không trộn các cách đo. Việc bấm giờ/chấm gold vẫn do Vũ sở hữu.

## 7. Cấu hình, triển khai và khôi phục dự kiến

T09 dự kiến có cấu hình `DATABASE_URL`, `UPLOAD_DIR`, `APP_ORIGIN`, `CVAT_ALLOWED_HOSTS`, `SESSION_TTL_HOURS`, `COOKIE_SECURE`, `MAX_UPLOAD_BYTES`. Mật khẩu/token không có giá trị mặc định được commit. Giá trị không bí mật mẫu và lệnh cài/chạy chỉ bổ sung sau khi kiểm trên máy thật.

Bản đầu chạy một instance, một process ứng dụng, database và ảnh trên ổ local bền của máy/VM đó. Mọi người dùng qua HTTP local hoặc HTTPS trên môi trường chia sẻ; không chạy database trên network drive/OneDrive và không dùng filesystem tạm của hosting cho dữ liệu. Nếu chọn host cần kiểm persistent volume, HTTPS, hạn mức và chi phí tại thời điểm triển khai. Không cam kết hosting miễn phí trong T05.

T22 cần backup database bằng SQLite backup API và copy manifest/ảnh bất biến, migration version; không chỉ copy file `.db` đang ghi. Restore vào môi trường thử, kiểm case/release/ảnh/hash, không ghi đè dữ liệu đang dùng. Khi cần nhiều instance hoặc ghi đồng thời vượt pilot, đánh giá PostgreSQL và object storage; migration không được làm mất revision/reuse.

Session cookie: `HttpOnly`, `SameSite=Lax`, `Secure` khi HTTPS; ID ngẫu nhiên đủ mạnh, database chỉ giữ hash của session token, hết hạn tuyệt đối 8 giờ, logout thu hồi. CSRF token được lưu trong session phía server để các tab dùng ổn định. Mutation dùng CSRF token gắn session và kiểm origin. Không bật CORS wildcard kèm credentials. API không trả password hash, session hash hoặc local storage path. Frontend render nội dung người dùng bằng text an toàn, không đưa question/decision vào innerHTML không qua xử lý.

## 8. Điều kiện review T05 và bàn giao

| Người | Cần đối chiếu | Trạng thái |
|---|---|---|
| Hòa, reviewer T05 | Bốn màn T04/T08 dùng được DTO, pagination, upload, lỗi và trạng thái chưa phát hành | Chưa có xác nhận |
| Tùng | Review transaction, auth dependency, snapshot/export contract, link CVAT | Chưa có xác nhận |
| Vũ | Mapping seed, nguồn ảnh, draft/reference answer, định nghĩa log pilot | Chưa có xác nhận |
| Văn | Thứ tự auth tối thiểu T09/T10, mốc beta/reuse và công suất nếu thay đổi | Chưa có xác nhận |

Chỉ đánh dấu T05 Done khi reviewer thực sự xác nhận và có evidence/PR theo quy tắc nhóm. T09 bắt đầu sau khi hợp đồng được thống nhất. T05 không tạo model, migration, endpoint, dependency runtime hoặc test ứng dụng; mọi ví dụ API đều là dữ liệu minh họa hợp đồng.

## 9. Tài liệu công nghệ đã đối chiếu ngày 05/12/2026

- [FastAPI: SQL databases](https://fastapi.tiangolo.com/tutorial/sql-databases/): tích hợp database SQL và session dependency.
- [SQLAlchemy: Session basics](https://docs.sqlalchemy.org/en/20/orm/session_basics.html): session/transaction; đây là tài liệu API 2.x tham chiếu, không là lockfile.
- [Alembic tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html): quản lý thay đổi schema.
- [SQLite: appropriate uses](https://sqlite.org/whentouse.html) và [foreign keys](https://www.sqlite.org/foreignkeys.html): giới hạn triển khai và bật ràng buộc.
- [SQLite backup API](https://sqlite.org/backup.html): snapshot database đang chạy.
- [OWASP session management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html): cookie và vòng đời session.
- [ReportLab: fonts](https://docs.reportlab.com/reportlab/userguide/ch3_fonts/): Unicode/TrueType; T18 vẫn phải kiểm font tiếng Việt và layout thực tế.
