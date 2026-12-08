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

## Bàn giao T17 và phần tích hợp còn lại

Trước khi sửa API, schema, phiên bản guideline hoặc ghép review/export, đọc:

- [Bàn giao T17](docs/T17_HANDOFF.md): API draft/publish, snapshot bất biến, helper và payload cho các thành viên.
- [Rà soát T17 sau tích hợp](docs/T17_POST_INTEGRATION_REVIEW.md): bằng chứng kiểm thử với auth thật, tương thích renderer và phần còn chờ ghép.
- Khi ghép module, đối chiếu thêm [hợp đồng API](docs/API.md), [auth chung](docs/AUTH_HANDOFF.md) và [adapter của Tùng](docs/TUNG_ADAPTER_HANDOFF.md).

Tài liệu bàn giao ghi trạng thái tại ngày/commit đã kiểm. Kiểm tra nhánh, commit và trạng thái PR trước khi kết luận; nếu thiếu file, tìm trên nhánh/PR chứa bàn giao, không suy ra chức năng chưa được làm. Phần rà sau tích hợp ban đầu được bàn giao ở PR #13 trên nhánh `minh`.

Các điểm cần xác minh khi làm tiếp, theo biên bản T17:

- **Review T10 — Tùng:** repository SQLite với transaction/CAS/audit và route review/history/resubmit chạy bằng auth thật.
- **Export T18 — Tùng:** repository lấy ReleaseDetail từ snapshot và bytes ảnh thật; đăng ký route Markdown/PDF, kiểm ảnh/hash trước khi trả file. Test renderer đã qua không chứng minh route export đã tích hợp.
- **Auth — Văn:** dùng chung session/CSRF/Origin đã có. Kiểm cách đăng ký router trước khi ghép; tránh đăng ký lại auth qua router tổng của Tùng.
- **Dữ liệu/T17 — Minh; UI — Hòa; reuse/metrics — Vũ:** giữ nguyên phần việc và code của các thành viên, chỉ thay đổi theo phạm vi người dùng giao.

Đối chiếu code đăng ký router/repository, `/api/health`, OpenAPI và test tích hợp để xác định phần đã chạy thật. Không bật capability hoặc ghi Done chỉ vì đã có tài liệu, factory, renderer hay fixture. Revision fixture trong test T17 không thay bằng chứng route review thật; nghiệm thu luồng UI/máy thành viên khác cần evidence riêng. Ghi đúng người thực hiện review: kết quả Codex tự rà không phải approval của Tùng.
