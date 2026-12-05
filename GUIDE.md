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

## Nguyên tắc triển khai và kiểm tra

- Annotator không được tự duyệt quyết định, kể cả qua API.
- Phiên bản guideline cũ phải giữ nguyên; export đúng snapshot được chọn.
- Chỉ sử dụng ảnh và dữ liệu được phép chia sẻ.
- Chưa đo thì ghi chưa đo; số liệu pilot phải có log gốc.
- Dùng cùng Task ID để liên kết workbook, issue, PR và bằng chứng kiểm tra.

## Bắt đầu làm việc

1. Đọc [phân công](TEAM.md), [công việc](CONG_VIEC.md) và [quy tắc](RULES.md).
2. Nhận task trên nhánh riêng theo tên thành viên, dùng xuyên suốt dự án. Minh dùng `minh`, tạo lần đầu từ `product`; khi đã có nhánh thì dùng lại.
3. Viết giao diện trong `src/frontend/`, backend trong `src/backend/`; thống nhất hợp đồng API trong `docs/` trước khi tích hợp.
4. Đặt dữ liệu mẫu trong `data/`, công cụ hỗ trợ trong `scripts/`, kiểm thử trong `tests/`. Thử nghiệm cá nhân dùng `work/`.
5. Commit/push nhánh riêng, mở PR vào `product` kèm cách kiểm tra để thành viên khác review. Không push trực tiếp vào `main` hoặc `product`. Quy ước này theo hướng dẫn AGENTS trên nhánh mặc định; một số tài liệu Git cũ trong bản tích hợp còn cần Văn đồng bộ.

## Thiết kế T05 — bản chờ review ngày 05/12/2026

Minh đã soạn bộ tài liệu thiết kế để Hòa review và Tùng/Vũ đối chiếu trước khi triển khai. Đây là phương án được chọn trong bản T05, chưa phải xác nhận cả nhóm đã chốt hoặc T05 đã Done.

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
