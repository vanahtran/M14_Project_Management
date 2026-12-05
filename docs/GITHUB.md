# Làm việc với GitHub

Các mẫu đã được đặt trực tiếp trong `.github/` ở gốc repo, GitHub sẽ nhận diện sau khi các file này được commit lên nhánh mặc định.

- [Mẫu công việc](../.github/ISSUE_TEMPLATE/cong-viec.md)
- [Mẫu báo lỗi](../.github/ISSUE_TEMPLATE/bao-loi.md)
- [Mẫu pull request](../.github/PULL_REQUEST_TEMPLATE.md)

Tất cả thành viên bắt buộc theo luồng: nhận task → cập nhật `product` → tạo nhánh riêng → triển khai → kiểm tra → đẩy nhánh riêng lên remote → mở PR vào `product` → reviewer khác tác giả xác nhận → merge vào `product`. Dùng cùng Task ID trong issue và PR. Tên nhánh riêng tùy ý, không bắt buộc cú pháp hoặc Task ID.

## Tạo và đẩy nhánh riêng

Lưu hoặc commit việc đang làm trước khi chuyển nhánh. Khi nhánh `product` đã có trên remote:

```bash
git fetch origin
git switch product
git pull --ff-only origin product
git switch -c anhvan/T01-case-search
```

`anhvan/T01-case-search` chỉ là ví dụ; có thể thay bằng bất kỳ tên nhánh riêng nào. Nếu máy chưa có nhánh `product` cục bộ, dùng `git switch --track origin/product` thay cho `git switch product` ở lần đầu.

Sau khi kiểm tra và commit các file thuộc task:

```bash
git push -u origin HEAD
```

Trên GitHub, mở **Compare & pull request**, chọn **base: `product`**, **compare: nhánh riêng của bạn**. Ghi issue/Task ID, cách kiểm tra, bằng chứng và reviewer khác tác giả. Chỉ merge sau khi reviewer xác nhận và task đạt tiêu chí. Không push trực tiếp vào `product` hoặc `main`.

Sau khi merge, cập nhật lại `product` trước khi tạo nhánh cho task tiếp theo. Nếu remote chưa có `product`, trưởng nhóm cần khởi tạo nhánh tích hợp trước khi cả nhóm thực hiện luồng này.

Các file mẫu không thay đổi cài đặt GitHub. Trưởng nhóm có thể cấu hình bảo vệ `product` và `main` theo quyền của repo. Xem [quy tắc làm việc](../RULES.md).
