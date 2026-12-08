# Kiểm thử

Đặt kiểm thử luồng tạo–duyệt–tìm, phân quyền, phiên bản và export tại đây; kiểm thử gắn với framework có thể nằm cạnh module tương ứng trong `src/`.

Ưu tiên kiểm tra annotator không tự duyệt qua API, phiên bản cũ không bị sửa và export đúng snapshot. Bổ sung lệnh chạy vào GUIDE.md khi có bộ kiểm thử. Hiện có test cho state machine review T10, validator CVAT, seed dry-run T12, export T18, backup/restore T22 và công cụ kiểm tra kế hoạch của Văn:

```bash
python3 -m unittest discover -s tests -p 'test_auth_service.py' -v
python3 -m unittest discover -s tests -p 'test_reviews.py' -v
python3 -m unittest discover -s tests -p 'test_cvat_url.py' -v
python3 -m unittest discover -s tests -p 'test_cvat_links.py' -v
python3 -m unittest discover -s tests -p 'test_seed_data.py' -v
python3 -m unittest discover -s tests -p 'test_exports.py' -v
python3 -m unittest discover -s tests -p 'test_backup_restore.py' -v
python3 -m unittest discover -s tests -p 'test_check_week1.py' -v
python3 -m unittest discover -s tests -v
```

Test auth chỉ kiểm lõi token/session/CSRF, chưa có login hay database thật. Test T10 không cần FastAPI/DB/session; test T12 không ghi DB; test T18 dùng snapshot mẫu; test T22 dùng SQLite/ảnh tạm. Test T07 cần Node.js vì chạy trực tiếp `src/frontend/js/cvat-link.js`; nếu thiếu Node, nhóm test này được skip. Test kiểm tra việc phát hiện tự review, dependency sai/vòng lặp và tránh tính file rỗng là đầu ra. Kết quả không thay TC01–TC12 của ứng dụng.
