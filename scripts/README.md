# Công cụ hỗ trợ

Đặt script nhập dữ liệu mẫu, xử lý link CVAT hoặc hỗ trợ kiểm tra tại đây. Mỗi script cần ghi cách chạy, đầu vào và đầu ra. Logic API chính đặt trong `src/backend/`. Công cụ hiện có:

## Import seed vào database — Minh

`import_seed.py` dùng normalizer `seed_data.py`, mặc định preview, chỉ ghi khi có `--apply`; yêu cầu `--db`, `--images`, `--user` rõ ràng. Có chống trùng, báo conflict và rollback DB/file mới; giữ demo/open, CVAT pending và reference notes, không tự duyệt. Xem [hướng dẫn đầy đủ](../docs/SEED_IMPORT.md). `seed_data.py` hiện có vẫn chỉ dry-run, không đổi hành vi.


## Kiểm tra chuẩn bị tuần 1

Dùng Python 3.9 trở lên, không cần cài thư viện ngoài. Từ gốc repo:

```bash
python3 scripts/check_week1.py --output work/week1-audit.json
python3 scripts/check_week1.py --require-artifacts --output work/week1-audit.json
```

Kiểm tra owner/reviewer, dependency thiếu/vòng lặp và các file bàn giao tuần 1. Chế độ mặc định exit 0 khi kế hoạch nhất quán; chế độ `--require-artifacts` exit 1 khi còn thiếu file hoặc báo cáo ngoài repo. Mặc định kiểm báo cáo tại `M14_Project_Reports/` bên cạnh repo; đổi nơi bằng `--reports-dir`. JSON liệt kê riêng task Văn làm và task Văn review. Không coi exit 0 hoặc file tồn tại là task đạt nghiệm thu. Xem giới hạn và cách chạy test ở [bàn giao tuần 1](../docs/WEEK1_HANDOFF.md).
