# Hướng dẫn dự án M14

## Cách chạy hiện hành — 13/12/2026

App đã ghép đủ auth/case/review/release/export/reuse/metrics. Dùng [quickstart backend](src/backend/README.md) để clone sạch, đặt DB/ảnh/origin, migrate, tạo hai role, import và chạy server. M14 phục vụ luôn frontend; không cần Docker hoặc CVAT local. CVAT online có ba job/frame thật ở [CVAT_SETUP](docs/CVAT_SETUP.md).

Owner đã có form bổ sung/gửi lại case needs_info; backend giữ quyền/CSRF/version. Guideline tạo/publish bằng API reviewer, UI xem/lịch sử/export. [Rubric v0.2](data/pilot/versions/rubric-v0.2-20261213/README.md) tách riêng các đầu vào QA đã dùng, không ghi đè gold/snapshot cũ. Các đoạn pre-work bên dưới là lịch sử nếu khác quickstart hiện hành.


**Trạng thái 11/12/2026:** app đã đăng ký auth/case/review/release/export/reuse/metrics với migration `0003_t20`; các đoạn T05/T09/T17 bên dưới là lịch sử bàn giao. Chạy môi trường riêng theo [AUTH_HANDOFF.md](docs/AUTH_HANDOFF.md), cài dependency [backend](src/backend/README.md), chạy `alembic upgrade head` trước mở app, import theo [SEED_IMPORT.md](docs/SEED_IMPORT.md). App không tự đọc `.env`; phải đặt DATABASE_URL, UPLOAD_DIR, APP_ORIGIN trong shell. [Demo hiện hành](docs/DEMO_FLOW.md) và [release checklist](docs/RELEASE_CHECKLIST.md) ghi điều kiện và phần chưa nghiệm thu.

## Mục tiêu

Xây dựng web app giúp annotator, reviewer và người quản lý guideline lưu, tra cứu và thống nhất cách xử lý các tình huống khó khi gán nhãn. Mỗi quyết định cần có ảnh minh họa, lý do, người duyệt và phiên bản guideline để truy vết.

## Phạm vi MVP

Tập trung vào bounding box người và phương tiện trong ảnh đường phố, theo hướng dữ liệu ADAS.

1. Kho case có tìm kiếm.
2. Tạo câu hỏi với ảnh minh họa và liên kết CVAT.
3. Review và duyệt quyết định theo vai trò.
4. Guideline có phiên bản, xuất Markdown/PDF.
5. Ghi nhận thời gian trả lời và lượt tái sử dụng quyết định.

## Luồng sử dụng dự kiến

Gặp case khó trên CVAT → tìm quyết định cũ hoặc tạo câu hỏi → reviewer duyệt → cập nhật guideline → áp dụng lại trên CVAT.

CVAT dùng để gán nhãn; M14 quản lý câu hỏi và quyết định. Mỗi case lưu link tới đúng job/frame, ảnh đính kèm và câu hỏi. Bản đầu nhập link và ảnh thủ công. API CVAT chỉ xem xét khi luồng chính đã ổn.

Plugin trong CVAT, AI tìm kiếm nâng cao và viewer 3D thuộc roadmap sau MVP.

## T01 — Phạm vi bàn giao và tiêu chí đối chiếu

Bản tổng hợp phạm vi ngày 05/12/2026 từ GUIDE.md, CONG_VIEC.md và CHECKPOINTS.md đã có; các mốc/tiêu chí dưới đây là kế hoạch, không phải kết quả triển khai hoặc xác nhận của lead/reviewer.

| Phần MVP | Kết quả người dùng cần đạt | Task / nghiệm thu | Mốc kế hoạch |
|---|---|---|---|
| Kho case và tìm kiếm | Tìm lại theo từ khóa/project/tag/status/version, không dùng nhầm quyết định hết hiệu lực | T08/T09/T14; TC01/TC02 | Luồng cơ bản tuần 1; bộ lọc hoàn chỉnh tuần 2 |
| Câu hỏi và ngữ cảnh CVAT | Lưu ảnh, câu hỏi và link đúng job/frame; mở lại được; báo dữ liệu thiếu/link sai | T06/T07/T08/T09; TC01/TC03 | Tuần 1 |
| Review theo vai trò | Reviewer duyệt/từ chối có lý do, người/ngày/revision; annotator không tự duyệt qua API | T10/T15; TC04/TC05 | Review bản đầu tuần 1; auth hoàn chỉnh tuần 2 |
| Guideline và export | Phát hành snapshot bất biến; xuất Markdown/PDF đúng phiên bản, ảnh và tiếng Việt | T17/T18/T19; TC06/TC07 | Tuần 2 |
| Đo và tái sử dụng | Lưu lượt áp dụng không trùng, thời gian/độ đúng từ log thật; dashboard có mẫu số | T20/T21/T26/T29; xem tab Nghiem thu | Tuần 3 |

Luồng đầy đủ: tạo case → reviewer quyết định → phát hành guideline → tìm lại → áp dụng trên CVAT và ghi reuse. Tuần 1 chỉ nghiệm thu luồng đầu tiên theo CHECKPOINTS.md; không yêu cầu version/export/metrics hoàn chỉnh ngay ngày 06/12.

**Ngoài phạm vi MVP theo hướng dẫn hiện có:** plugin trong CVAT, AI tìm kiếm nâng cao và viewer 3D. Bản đầu nhập link/ảnh thủ công; API CVAT chỉ xem xét sau khi luồng chính ổn. Không tự thay đổi phạm vi hoặc cam kết thay nhóm.

### Tình huống sử dụng để review phạm vi T01

Các bước dưới đây là mô tả yêu cầu từ kế hoạch, không phải kết quả chạy ứng dụng:

1. Annotator gặp tình huống khó về bounding box người/phương tiện trên CVAT và tìm trong kho case.
2. Nếu đã có quyết định phù hợp, mở lại ngữ cảnh và áp dụng quy tắc đã duyệt; hệ thống ghi nhận reuse khi phần đo được triển khai.
3. Nếu chưa có, annotator tạo câu hỏi kèm ảnh và link job/frame. Thiếu dữ liệu bắt buộc phải được báo rõ theo tiêu chí task.
4. Reviewer xem ngữ cảnh, ghi quyết định/lý do và duyệt hoặc yêu cầu bổ sung. Annotator không được tự duyệt qua API.
5. Quyết định đã duyệt được dùng làm đầu vào guideline có phiên bản; bản phát hành cũ phải giữ nguyên và export đúng bản được chọn.

T01 chỉ bàn giao phạm vi và tiêu chí, không xác nhận T04–T12 đã được triển khai. Thực hiện kiểm tra chạy thật sau khi nhận bài theo [phiếu review](docs/templates/REVIEW_RECORD.md).

**Điều kiện chốt T01:** Văn xác nhận phạm vi, Tùng review, có bằng chứng gắn với Task ID. Checklist nhận bài và đóng mốc ở [bàn giao tuần 1](docs/WEEK1_HANDOFF.md).

## Nguyên tắc triển khai và kiểm tra

- Annotator không được tự duyệt quyết định, kể cả qua API.
- Phiên bản guideline cũ phải giữ nguyên; export đúng snapshot được chọn.
- Chỉ sử dụng ảnh và dữ liệu được phép chia sẻ.
- Chưa đo thì ghi chưa đo; số liệu pilot phải có log gốc.
- Dùng cùng Task ID để liên kết workbook, issue, PR và bằng chứng kiểm tra.

## Bắt đầu làm việc

1. Đọc [phân công](TEAM.md), [công việc](CONG_VIEC.md) và [quy tắc](RULES.md).
2. Mỗi thành viên làm trên nhánh riêng theo tên mình, ví dụ `van`, xuyên suốt dự án. Chỉ tạo lần đầu từ `product`; sau đó dùng lại, không chia nhánh theo task hoặc tuần.
3. Viết giao diện trong `src/frontend/`, backend trong `src/backend/`; thống nhất hợp đồng API trong `docs/` trước khi tích hợp.
4. Đặt dữ liệu mẫu trong `data/`, công cụ hỗ trợ trong `scripts/`, kiểm thử trong `tests/`. Thử nghiệm cá nhân dùng `work/`.
5. Đẩy nhánh riêng lên remote rồi mở PR vào `product`, kèm cách kiểm tra để thành viên khác review. Chỉ merge vào `product` sau review; không push trực tiếp vào `product` hoặc `main`. Xem lệnh cụ thể trong [hướng dẫn GitHub](docs/GITHUB.md).

## Thiết kế T05 — bản chờ review ngày 05/12/2026

Minh đã soạn bộ tài liệu thiết kế để Hòa review và Tùng/Vũ đối chiếu trước khi triển khai. Đây là phương án được chọn trong bản T05, chưa phải xác nhận cả nhóm đã chốt hoặc T05 đã Done.

Hòa và Tùng đọc trước [trang bàn giao T05 ngắn gọn](docs/T05_HANDOFF.md) để nắm endpoint dùng ngay, ranh giới module và các điểm cần phản hồi.

| Tài liệu | Nội dung dùng để bàn giao |
|---|---|
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | FastAPI + SQLite + SQLAlchemy/Alembic; frontend HTML/CSS/JS cùng origin; auth, lưu ảnh, phân chia module và thứ tự tích hợp |
| [DATA_MODEL.md](docs/DATA_MODEL.md) | ERD, trường/PK/FK, workflow, revision/release bất biến, mapping seed và dữ liệu KPI |
| [API.md](docs/API.md) | DTO/request/response/lỗi, multipart upload, search/filter, quyền và hợp đồng review/release/reuse theo từng task |

T05 chỉ thay đổi tài liệu. T09 mới triển khai API lưu/đọc case; Tùng triển khai review T10 theo model/auth thống nhất với Minh. Auth tối thiểu cần được bàn giao trước khi mở route review, T15 hoàn thiện phân quyền. T17/T18/T20 triển khai release/export/reuse theo các mốc đã giao; mô tả trong tài liệu không có nghĩa chức năng đã hoạt động.

Điểm cần nhóm xác nhận: Hòa đối chiếu bốn màn hình và DTO; Tùng đối chiếu review/upload/snapshot; Vũ đối chiếu seed/nguồn ảnh/timing protocol; Văn xác nhận thứ tự bàn giao nếu ảnh hưởng lịch. Chưa có xác nhận thì không tự đánh dấu Done hoặc cập nhật nghiệm thu thay người khác.

## Cài đặt và chạy

**Cập nhật auth của Văn:** xem [AUTH_HANDOFF.md](docs/AUTH_HANDOFF.md) cho phần auth SQLite đã nối dựa trên code Tùng, lệnh tạo tài khoản và APP_ORIGIN. Ghi nhận Văn/Tùng phụ trách auth trong các bản bàn giao cũ không thay chỉ đạo mới nhất; lần này không chia lại task khác, không xác nhận tích hợp review/export/UI.

Ngày 08/12/2026, Minh xác nhận dùng T05 đã merge làm cơ sở T09. Theo phân công mới được cung cấp: Tùng phụ trách auth theo điều chỉnh của Văn ngày 08/12/2026; Minh làm API case/ảnh/database; review của Tùng, reuse/metrics của Vũ. Đây là ghi nhận phạm vi triển khai, không phải tự xác nhận review/nghiệm thu thay thành viên.

T09 đã có backend FastAPI và migration SQLite; cách cài/chạy/test và điểm nối auth ở [T09_HANDOFF.md](docs/T09_HANDOFF.md) hoặc [backend README](src/backend/README.md). API có tạo/list/detail/patch case, tìm kiếm và upload/đọc ảnh. Endpoint có bảo vệ vẫn trả 401 khi chưa tích hợp auth của Tùng; chưa có luồng người dùng thật xuyên UI/auth/review. Frontend Hòa hiện là prototype mock và cần ghép đúng DTO/multipart.

T17 đã thêm API draft/publish guideline, snapshot bất biến và tìm bản hiện hành/lịch sử; chạy `alembic upgrade head` lên `0002_t17`. Xem [T17_HANDOFF.md](docs/T17_HANDOFF.md) cho payload, helper ghép review/export và kiểm thử. T17 tiếp tục dùng auth callback của Văn và DecisionRevision do review của Tùng tạo; không có login/review/export/reuse/metrics mới trong đợt này.

Tài liệu T05 ở trên là bản thiết kế lịch sử; trạng thái module thực tế và các giới hạn tích hợp xem bàn giao T09/T17. Health chỉ bật releases sau T17; các endpoint export/reuse trong thiết kế vẫn chờ module tương ứng được tích hợp.

## Tài liệu liên quan

Nhập bộ 30 case demo bằng [công cụ import seed](docs/SEED_IMPORT.md): mặc định preview, chọn DB/UPLOAD_DIR/user đã có và thêm `--apply` để ghi. Công cụ giữ CVAT pending, không tự duyệt và không nhập lại case trùng.

- [Công việc và phân công](CONG_VIEC.md)
- [Sổ tay làm việc](docs/So_tay_dieu_hanh_M14.html)
- [Quy trình GitHub](docs/GITHUB.md)
