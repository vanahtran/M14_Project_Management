# Hướng dẫn dự án M14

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

Repo hiện có tài liệu thiết kế và dữ liệu mẫu, chưa có mã nguồn ứng dụng. Phương án công nghệ được đề nghị chốt tại T05 nằm trong ARCHITECTURE; chưa có lệnh cài đặt, chạy hay test ứng dụng được kiểm chứng. T09 sẽ bổ sung phiên bản dependency đã kiểm, cấu hình môi trường, lệnh migration/chạy/test và cách lưu database/ảnh bền sau khi khởi tạo code. Không chạy các endpoint ví dụ trong API.md như thể server đã tồn tại.

## Tài liệu liên quan

- [Công việc và phân công](CONG_VIEC.md)
- [Sổ tay làm việc](docs/So_tay_dieu_hanh_M14.html)
- [Quy trình GitHub](docs/GITHUB.md)
