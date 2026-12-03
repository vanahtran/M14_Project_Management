# Quy tắc làm việc M14

## Nhận việc và review

- Mỗi task có ID, đầu ra, owner, reviewer, hạn, phụ thuộc và tiêu chí nghiệm thu.
- Làm việc trên nhánh riêng, ví dụ `codex/T01-case-search` hoặc nhánh theo quy ước của nhóm.
- Một PR giải quyết một thay đổi rõ ràng, kèm cách kiểm tra và bằng chứng.
- Reviewer phải khác tác giả; chỉ merge sau khi đạt tiêu chí task.

## Trạng thái

Chưa bắt đầu → Đang làm → Chờ review → Đã xong. Khi bị chặn, ghi nguyên nhân, người cần hỗ trợ và hạn xử lý.

Chỉ tính hoàn thành khi đạt tiêu chí nghiệm thu, reviewer xác nhận, có bằng chứng và ngày hoàn thành. Cập nhật hướng dẫn khi thay đổi cách cài đặt hoặc chạy.

## Dữ liệu và kết quả

- Chỉ commit dữ liệu mẫu được phép chia sẻ; dữ liệu lớn hoặc riêng tư để ngoài Git.
- Dùng `work/` cho thử nghiệm và file tạm trên từng máy.
- Số liệu pilot phải có log gốc; chưa đo thì ghi chưa đo.
- Không commit mật khẩu, token, môi trường ảo hoặc thư mục dependency.
- Báo cáo và bản nộp mentor lưu riêng ngoài repo main.

## Cấu trúc chung

Đặt code ứng dụng trong `src/`, công cụ hỗ trợ trong `scripts/`, kiểm thử trong `tests/`, tài liệu kỹ thuật trong `docs/`. Không tạo thêm thư mục dự án M14 lồng bên trong.
