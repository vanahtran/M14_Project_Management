# Hướng dẫn bắt buộc cho AI làm việc trong repo M14

## Quy tắc nhánh Git

- Quy tắc này áp dụng cho tất cả thành viên và AI thực hiện công việc thay thành viên.
- `product` là nhánh tích hợp chung của dự án.
- Mỗi thành viên phải tự tạo nhánh riêng từ `product` đã cập nhật trước khi sửa file. Không làm việc trực tiếp trên `main` hoặc `product`.
- Tên nhánh riêng tùy ý, không bắt buộc cú pháp, tiền tố, tên thành viên hoặc Task ID. Điều bắt buộc là nhánh đích tích hợp phải là `product`, không phải `main`.
- Commit và push lên nhánh riêng, sau đó mở pull request với **base: `product`**, **compare: nhánh riêng**.
- Chỉ merge vào `product` sau khi reviewer khác tác giả xác nhận và đạt tiêu chí task.
- **Không push, mở pull request hoặc merge vào `main`.** Không push trực tiếp vào `product`; mọi thay đổi công việc đi qua pull request từ nhánh riêng.
- Nếu đang ở `main` hoặc `product` và có thay đổi chưa commit, chuyển các thay đổi đó sang nhánh riêng trước khi commit/push; không xóa hoặc ghi đè công việc đang có.
- Không tự merge `product` vào `main`, đổi nhánh mặc định hoặc sửa cấu hình bảo vệ nhánh. Những việc này cần yêu cầu rõ ràng của người dùng.

## Luồng làm việc

Khi working tree sạch, cập nhật nhánh tích hợp rồi tạo nhánh riêng:

```bash
git fetch origin
git switch product
git pull --ff-only origin product
git switch -c codex/T03-branch-guidelines
```

Tên nhánh trong ví dụ chỉ để minh họa; có thể dùng bất kỳ tên nhánh riêng nào. Nếu máy chưa có `product` cục bộ, dùng `git switch --track origin/product` ở lần đầu.

Sau khi kiểm tra và commit các file thuộc task, đẩy nhánh riêng:

```bash
git push -u origin HEAD
```

Trước khi push, kiểm tra nhánh hiện tại bằng `git branch --show-current`; dừng nếu nhánh là `main` hoặc `product`. Khi mở pull request, luôn kiểm tra nhánh đích là `product`.

## Tài liệu dự án

Đọc `README.md`, `GUIDE.md`, `RULES.md`, `TEAM.md`, `CONG_VIEC.md` và `CHECKPOINTS.md` để hiểu phạm vi, phân công và tiêu chí nghiệm thu. Lệnh Git và quy trình review chi tiết nằm trong `docs/GITHUB.md`.
