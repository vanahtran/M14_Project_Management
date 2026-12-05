# Kiểm thử

Đặt kiểm thử luồng tạo–duyệt–tìm, phân quyền, phiên bản và export tại đây; kiểm thử gắn với framework có thể nằm cạnh module tương ứng trong `src/`.

Ưu tiên kiểm tra annotator không tự duyệt qua API, phiên bản cũ không bị sửa và export đúng snapshot. Bổ sung lệnh chạy vào GUIDE.md khi có bộ kiểm thử. Hiện chưa có test ứng dụng. Có test riêng cho công cụ kiểm tra kế hoạch của Văn:


```bash
python3 -m unittest discover -s tests -p 'test_check_week1.py' -v
```

Bộ test này kiểm tra việc phát hiện tự review, dependency sai/vòng lặp và tránh tính file rỗng là đầu ra. Kết quả không thay TC01–TC12 của ứng dụng.
