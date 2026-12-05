# Hướng dẫn cho AI làm việc trong repo M14

## Nhánh làm việc

- Mỗi thành viên dùng một nhánh riêng xuyên suốt dự án, đặt tên đơn giản theo tên mình, ví dụ `van`, `hoa`, `minh`, `vu`, `tung`.
- Nhánh của Văn là `van`. AI làm thay Văn tiếp tục trên nhánh này; không tạo nhánh mới theo tuần, giai đoạn hoặc Task ID.
- Nếu thành viên chưa có nhánh riêng, tạo từ `product` đã cập nhật. Nếu đã có thì dùng lại. Không yêu cầu tiền tố hay cú pháp tên nhánh.
- Quy trình chính: **làm trên nhánh riêng → commit/push nhánh riêng → mở PR vào `product` → review và merge vào `product`**.
- Nhánh đích là **`product`, không phải `main`**. Không push trực tiếp vào `main` hoặc `product`.
- Nếu người dùng nói “không push”, chỉ làm cục bộ trên nhánh riêng; không push hay mở PR.
- Giữ nguyên công việc đang có khi chuyển nhánh; không xóa hoặc ghi đè thay đổi của thành viên.

## Ví dụ cho Văn

Nếu đã có nhánh `van`:

```bash
git switch van
```

Chỉ khi chưa có nhánh riêng, tạo lần đầu từ `product`:

```bash
git fetch origin
git switch -c van origin/product
```

Khi được phép đẩy code, sau khi kiểm tra và commit:

```bash
git push -u origin van
```

Mở PR với **base: `product`**, **compare: `van`**. Các thành viên khác thay `van` bằng tên nhánh của mình. Sau mỗi đợt tích hợp, cập nhật thay đổi từ `origin/product` vào nhánh riêng và tiếp tục dùng nhánh đó.

## Tài liệu dự án

Đọc `README.md`, `GUIDE.md`, `RULES.md`, `TEAM.md`, `CONG_VIEC.md` và `CHECKPOINTS.md` để hiểu phạm vi, phân công và tiêu chí nghiệm thu. Hướng dẫn Git chi tiết ở `docs/GITHUB.md`.
