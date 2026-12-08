# T32 — Checklist clone sạch và video demo (pre-work)

- **Task:** T32 — Quay video demo và kiểm cách chạy. **Owner:** Nguyễn Thế Tùng. **Reviewer dự kiến:** Nguyễn Huy Thiên Hòa.
- **Trạng thái:** **Pre-work, chưa chạy trên máy khác.** T32 phụ thuộc T30; chưa có app hoàn chỉnh để clone/chạy. Tài liệu này chỉ là checklist, không phải evidence.
- **Điều kiện bắt đầu:** T30 đã đạt TC bắt buộc trên commit `product`; có lệnh cài/chạy/migration trong `GUIDE.md`.

**Giữ phân công cũ:** chưa chuyển T32 cho Văn; hoàn tất đợt trước trưa thứ Năm rồi mới tính việc sau. Giữ nguyên pre-work và trạng thái chưa nghiệm thu.

## 1. Chuẩn bị trước khi nhờ người khác

- [ ] Chốt commit SHA trên `product`; ghi ngày, người chuẩn bị.
- [ ] `GUIDE.md` có đủ: phiên bản Python/Node, lệnh tạo venv, cài dependency, biến môi trường mẫu, migrate, seed, chạy app, chạy test.
- [ ] Không có đường dẫn tuyệt đối/file riêng trên máy tác giả trong hướng dẫn.
- [ ] `.env.example` chỉ có tên biến, không có secret thật.
- [ ] `data/app.db`, `data/uploads/`, `work/`, backup không nằm trong git.
- [ ] Seed chạy lại được mà không tạo case trùng.
- [ ] Có tài khoản demo 2 role hoặc lệnh tạo tài khoản; mật khẩu không commit.

## 2. Máy kiểm phải sạch

- [ ] Thư mục clone mới, chưa từng chạy repo.
- [ ] Không copy `.venv`, `node_modules`, database, ảnh upload hoặc file cấu hình từ máy tác giả.
- [ ] Kiểm tra `git status` sạch sau clone.
- [ ] Ghi OS, phiên bản Python/Node, trình duyệt.

## 3. Các bước người kiểm chạy

```bash
git clone <repo-url> m14-check
cd m14-check
git switch product
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r src/backend/requirements.txt
python -m unittest discover -s tests -v
python scripts/seed_data.py --check
python -m uvicorn backend.app:app --reload
```

Mở frontend theo `GUIDE.md`, đăng nhập 2 role và chạy:

1. Tạo case có ảnh + câu hỏi + CVAT.
2. Reviewer yêu cầu bổ sung; owner resubmit.
3. Reviewer approve; kiểm revision/history.
4. Tìm/lọc case; mở lại CVAT.
5. Export release Markdown/PDF.
6. Backup/restore sang thư mục mới.

## 4. Evidence T32

| Trường | Ghi |
|---|---|
| Commit SHA | |
| Máy/OS/Python/Node | |
| Người chạy (khác owner) | |
| Thời điểm | |
| Lệnh đã chạy | |
| Kết quả từng bước | |
| Lỗi/hướng dẫn còn thiếu | |
| Link video demo | |
| Người xác nhận (Hòa) | |

Video quay sau khi các bước trên đạt: màn hình rõ, có tiếng hoặc phụ đề, mở được bằng trình phát thông thường, không chứa mật khẩu/token. Video lưu ngoài repo; chỉ dẫn link trong báo cáo.

## 5. Checklist T32

- [ ] T30 đạt.
- [ ] Hướng dẫn chạy đã cập nhật và không phụ thuộc máy tác giả.
- [ ] Người khác clone sạch chạy được.
- [ ] Video demo mở được, lưu ngoài repo.
- [ ] Hòa review T32.

Chưa có người khác chạy thành công thì T32 vẫn **chưa đạt**.
