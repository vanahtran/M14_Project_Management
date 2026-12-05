# Quy tắc làm việc M14

## Nhận việc và review

- Mỗi task có ID, đầu ra, owner, reviewer, hạn, phụ thuộc và tiêu chí nghiệm thu.
- Mỗi thành viên dùng một nhánh riêng xuyên suốt dự án, đặt tên đơn giản theo tên mình như `van`, `hoa`, `minh`, `vu`, `tung`. Tạo lần đầu từ `product`; dùng lại cho các task và giai đoạn, không cần cú pháp hay tiền tố.
- Đẩy nhánh riêng lên remote, sau đó mở PR vào `product` (base: `product`, compare: nhánh riêng). Không push trực tiếp vào `product` hoặc `main`.
- Một PR giải quyết một thay đổi rõ ràng, kèm cách kiểm tra và bằng chứng.
- Reviewer phải khác tác giả; chỉ merge vào `product` sau khi đạt tiêu chí task.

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

## Bàn giao để review và xác nhận nhân sự

- Nhận task kèm xác nhận vai trò, reviewer và giờ sẵn có; Văn ghi nguồn và thời điểm xác nhận thật theo TEAM.md.
- Bài bàn giao ghi Task ID, commit/PR, bước chạy, kỳ vọng/thực tế, evidence và lỗi còn lại. Reviewer chỉ xác nhận commit đã kiểm; có sửa mới thì kiểm lại phần ảnh hưởng.
- Với mốc 06/12, dùng [checklist của Văn](docs/WEEK1_HANDOFF.md). Demo mô phỏng, file tồn tại hoặc test công cụ kế hoạch không thay bằng chứng nghiệm thu ứng dụng.
- Khi có chỉ dẫn “không push”, chỉ làm và kiểm tra cục bộ trên nhánh riêng; không push, tạo PR, merge nhánh tích hợp hay cập nhật dịch vụ ngoài repo cho đến khi được yêu cầu.

- Chỉ làm phần của Văn. Thiếu đầu vào từ thành viên khác thì báo Văn người/task/phần chưa nhận được và chờ; không làm thay hoặc điền kết quả giả. File chưa có trên checkout không chứng minh tác giả chưa làm.
- Không tự đặt lịch/cam kết, xác nhận nhân sự hoặc quyết định review cho người khác. Báo cáo chỉ dùng thông tin có nguồn kiểm chứng; phần phụ thuộc chưa có thì để chờ.
