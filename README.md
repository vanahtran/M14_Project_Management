# M14 — Guideline Decision Log App

**Cập nhật 14/12:** `product` đã merge PR #33 tại `8095deb`; nhánh `van` chạy lại 376 test/71 subtest qua. [Hồ sơ phần Văn và đầu vào còn thiếu](docs/VAN_CLOSEOUT_20261214.md) đối chiếu Sheet, mẫu export, T03/T31/T33; pilot người dùng và GUI máy khác/video vẫn chờ, chưa release cuối.

Web app dùng bên cạnh CVAT để lưu, tìm kiếm và duyệt quyết định cho các tình huống khó khi gán nhãn. MVP tập trung vào bounding box người và phương tiện trong ảnh đường phố, theo hướng dữ liệu ADAS.

**Kết quả phần Văn 13/12:** [Biên bản hiện hành](docs/VAN_FINAL_CLOSEOUT_20261213.md): ba link CVAT online thật, rubric v0.2 riêng, đã sửa luồng bổ sung/gửi lại và lỗi response bộ lọc; 376 test/71 subtest qua (bản chốt retry ảnh). TC12 người dùng và điều kiện bàn giao còn lại được ghi đúng trạng thái.

**Điều phối hiện hành:** Văn review cuối toàn bộ task/TC theo chỉ đạo ngày 13/12; xem [hồ sơ phần Văn](docs/VAN_HANDOFF_20261213.md), môi trường QA, evidence và điều kiện nghiệm thu.

**Cập nhật 13/12/2026:** Đã rà toàn bộ nhánh nhóm; xem [biên bản tích hợp và đề xuất việc tiếp](docs/INTEGRATION_20261213.md). Suite trên `bf7f4ff` là 355 test và 71 subtest qua; lượt sau trên `12c69cb`/`75e7277` là **375 passed, 1 skipped, 71 subtests** (skip symlink Windows); còn nghiệm thu CVAT/máy nhóm/T30/T32.

**Cập nhật 11/12/2026 (lịch sử):** `product` đã tích hợp auth, UI/API case, review, release/snapshot, export, reuse và metrics/dashboard; nút reuse mới đã có. Các đoạn bàn giao cũ bên dưới ghi trạng thái lịch sử. Xem [kiểm tra và phần việc Văn](docs/VAN_CLOSEOUT_REVIEW.md), [demo hiện hành](docs/DEMO_FLOW.md) và [điều kiện release](docs/RELEASE_CHECKLIST.md). Chưa có nghiệm thu cuối, pilot thật hoặc xác nhận máy thành viên khác; tích hợp code chưa đồng nghĩa Done.

Cấu trúc theo cách làm quen thuộc của các lab Day07/Day09: đọc hướng dẫn, nhận việc, triển khai, kiểm tra và review. Đã có backend T09 cho case/ảnh/database, T17 cho guideline release/snapshot và các module pre-work của nhóm. Xem [bàn giao T09](docs/T09_HANDOFF.md) để cài/chạy và [bàn giao T17](docs/T17_HANDOFF.md) để ghép phiên bản; còn cần ghép auth của Văn (PR #12), UI của Hòa và review/export của Tùng trước khi demo luồng người dùng đầy đủ. Frontend hiện vẫn có chế độ mock được đánh dấu riêng.

Xem [bàn giao phần Văn trước trưa thứ Năm](docs/THURSDAY_HANDOFF.md) để biết phần đã kiểm và đầu vào đang chờ; [auth](docs/AUTH_HANDOFF.md) có cách chạy trang đăng nhập riêng.

## Bắt đầu từ đâu?

1. Đọc [GUIDE.md](GUIDE.md) để hiểu phạm vi và cách bắt đầu.
2. Xem [TEAM.md](TEAM.md), nhận việc trong [CONG_VIEC.md](CONG_VIEC.md).
3. Theo [RULES.md](RULES.md) và các mốc [CHECKPOINTS.md](CHECKPOINTS.md).
4. Viết code đúng thư mục và mở PR theo [hướng dẫn GitHub](docs/GITHUB.md).

## Lấy dự án về máy

Máy cần có Git và trình soạn thảo như VS Code. Mở Terminal tại thư mục muốn lưu dự án:

```bash
git clone https://github.com/vanahtran/M14_Project_Management.git
cd M14_Project_Management
```

Nếu đã clone repo, lưu hoặc commit việc đang làm rồi cập nhật nhánh tích hợp `product`:

```bash
git fetch origin
git switch product
git pull --ff-only origin product
```

## Nhóm làm việc như thế nào?

1. Xem [TEAM.md](TEAM.md) để biết phần phụ trách. Phân công hiện là dự kiến, cần cả nhóm xác nhận.
2. Chọn việc từ [CONG_VIEC.md](CONG_VIEC.md), tạo issue bằng mẫu **Công việc M14**. Ghi Task ID, owner, reviewer, hạn và tiêu chí nghiệm thu.
3. Mỗi thành viên dùng nhánh riêng theo tên mình xuyên suốt dự án, ví dụ `van`. Chỉ tạo lần đầu từ `product` đã cập nhật; nếu đã có thì dùng `git switch van`. Không chia nhánh theo task hoặc tuần:

   ```bash
   git switch -c van
   ```

4. Viết code đúng thư mục. Thống nhất dữ liệu và API trong `docs/` trước khi ghép frontend với backend. Ghi cách chạy vào [GUIDE.md](GUIDE.md).
5. Kiểm tra thay đổi, chỉ thêm các file thuộc task, rồi commit và đẩy nhánh:

   ```bash
   git status
   git add <cac-file-thuoc-task>
   git diff --cached
   git commit -m "T01: them tim kiem case"
   git push -u origin van
   ```

   Thay `<cac-file-thuoc-task>` bằng đường dẫn file thực tế, không nhập nguyên dấu `< >`; thay `van` bằng tên nhánh của bạn.

6. Trên GitHub, mở **Compare & pull request**, chọn **base: `product`** và **compare: nhánh riêng của bạn**; liên kết issue, ghi cách kiểm tra và chọn reviewer khác tác giả. Sau review và merge vào `product`, cập nhật thay đổi từ `origin/product` vào nhánh riêng rồi tiếp tục dùng nhánh đó cho các task tiếp theo. Mọi thành viên đều đẩy nhánh riêng lên remote rồi tích hợp vào `product` qua PR; không push trực tiếp vào `product` hoặc `main`.

| Phần việc | Thư mục chính | Phụ trách dự kiến |
|---|---|---|
| Giao diện và luồng thao tác | `src/frontend/` | Nguyễn Huy Thiên Hòa |
| API, dữ liệu, quyền, phiên bản | `src/backend/` | Đinh Hữu Minh |
| Case ADAS và guideline tham chiếu | `data/`, `docs/` | Tạ Xuân Anh Vũ |
| CVAT, export, kiểm thử và triển khai | `scripts/`, `tests/`, phối hợp `src/` | Nguyễn Thế Tùng |
| Phạm vi, ưu tiên và điều phối | Các tài liệu kế hoạch ở gốc | Trần Anh Văn |

Khi vướng, ghi vào issue: nguyên nhân, tác động, người cần hỗ trợ và thời điểm cần xử lý. Chỉ đánh dấu xong khi đạt tiêu chí task và được reviewer xác nhận.

## Cấu trúc

```text
M14_Project_Management/
├── README.md             # Điểm bắt đầu
├── GUIDE.md              # Phạm vi, hướng dẫn cài đặt/chạy khi có code
├── RULES.md              # Quy tắc làm việc và review
├── TEAM.md               # Thành viên và phân công
├── CHECKPOINTS.md        # Các mốc và tiêu chí kiểm tra
├── CONG_VIEC.md          # Công việc cần triển khai
├── .github/              # Mẫu issue và PR
├── docs/                 # Thiết kế, quy trình, sổ tay
├── src/
│   ├── frontend/         # Giao diện ứng dụng
│   └── backend/          # API và logic xử lý
├── data/                 # Dữ liệu mẫu được phép chia sẻ
├── scripts/              # Công cụ hỗ trợ
├── tests/                # Kiểm thử
└── work/                 # File tạm trên từng máy, bỏ qua bởi Git
```

Mỗi thư mục có README giải thích cách dùng. Các lệnh cài đặt, chạy và kiểm thử sẽ được bổ sung vào GUIDE.md khi nhóm chốt công nghệ và khởi tạo code.

Báo cáo và bản nộp mentor lưu riêng ngoài repo main. Không có thư mục `submission/` hoặc file báo cáo trong cấu trúc này.
