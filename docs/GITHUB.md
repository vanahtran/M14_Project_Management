# Làm việc với GitHub

Các mẫu đã được đặt trực tiếp trong `.github/` ở gốc repo, GitHub sẽ nhận diện sau khi các file này được commit lên nhánh mặc định.

- [Mẫu công việc](../.github/ISSUE_TEMPLATE/cong-viec.md)
- [Mẫu báo lỗi](../.github/ISSUE_TEMPLATE/bao-loi.md)
- [Mẫu pull request](../.github/PULL_REQUEST_TEMPLATE.md)

Mỗi thành viên dùng một nhánh riêng theo tên mình, ví dụ `van`, `hoa`, `minh`, `vu`, `tung`, xuyên suốt các giai đoạn. Không cần cú pháp, tiền tố hoặc Task ID trong tên nhánh.

**Quy trình: nhánh riêng → push nhánh riêng → PR vào `product` → review và merge vào `product`. Nhánh đích là `product`, không phải `main`.** Dùng Task ID trong issue và PR để liên kết công việc.

## Làm trên nhánh riêng

Lưu hoặc commit việc đang làm trước khi chuyển nhánh. Nếu đã có nhánh của mình, tiếp tục dùng nhánh đó:

```bash
git switch van
```

Nếu chưa có, chỉ tạo một lần từ `product` đã cập nhật trên remote:

```bash
git fetch origin
git switch -c van origin/product
```

`van` là nhánh của Văn; các thành viên khác thay bằng tên nhánh riêng của mình. Không tạo lại nhánh theo từng task, tuần hoặc giai đoạn.

Sau khi kiểm tra và commit các file thuộc task, khi được phép push:

```bash
git push -u origin van
```

Trên GitHub, mở **Compare & pull request**, chọn **base: `product`**, **compare: `van`** (hoặc nhánh của bạn). Ghi issue/Task ID, cách kiểm tra, bằng chứng và reviewer khác tác giả. Sau review, merge vào `product`. Không push trực tiếp vào `product` hoặc `main`.

Sau mỗi đợt tích hợp, khi working tree sạch, cập nhật code chung vào nhánh riêng và tiếp tục làm trên nhánh đó:

```bash
git fetch origin
git switch van
git merge origin/product
```

Nếu có xung đột, xử lý và kiểm tra trước khi tiếp tục. Khi người dùng yêu cầu không push thì chỉ làm cục bộ, chưa push hoặc mở PR.

Các file mẫu không thay đổi cài đặt GitHub. Xem [quy tắc làm việc](../RULES.md).
