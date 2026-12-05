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
2. Mỗi thành viên làm trên nhánh riêng theo tên mình, ví dụ `van`, xuyên suốt dự án. Chỉ tạo lần đầu từ `product`; sau đó dùng lại, không chia nhánh theo task hoặc tuần.
3. Viết giao diện trong `src/frontend/`, backend trong `src/backend/`; thống nhất hợp đồng API trong `docs/` trước khi tích hợp.
4. Đặt dữ liệu mẫu trong `data/`, công cụ hỗ trợ trong `scripts/`, kiểm thử trong `tests/`. Thử nghiệm cá nhân dùng `work/`.
5. Đẩy nhánh riêng lên remote rồi mở PR vào `product`, kèm cách kiểm tra để thành viên khác review. Chỉ merge vào `product` sau review; không push trực tiếp vào `product` hoặc `main`. Xem lệnh cụ thể trong [hướng dẫn GitHub](docs/GITHUB.md).

## Cài đặt và chạy

Repo hiện là khung thư mục và tài liệu, chưa có ứng dụng hoặc công nghệ được chốt. Vì vậy chưa có lệnh cài đặt, chạy hay test ứng dụng. Khi khởi tạo code, người phụ trách cần bổ sung phiên bản runtime, dependency, cấu hình môi trường, lệnh chạy và lệnh kiểm thử vào mục này.

## Tài liệu liên quan

- [Công việc và phân công](CONG_VIEC.md)
- [Sổ tay làm việc](docs/So_tay_dieu_hanh_M14.html)
- [Quy trình GitHub](docs/GITHUB.md)
