# Bundle rubric v0.2 — 13/12/2026

Bộ riêng được khóa trước lượt đo mới; chưa có lượt đo mới. Không thay bytes đề/gold/protocol gốc hoặc snapshot đã phát hành. Đọc docs/GUIDELINE.md và docs/PILOT_PROTOCOL.md trong bộ này. Đường dẫn image_ref dùng ảnh sẵn có tính từ gốc repo.

Validator: `.venv/bin/python scripts/validate_pilot_input.py <raw.csv> --cohort agent-demo --bundle-root data/pilot/versions/rubric-v0.2-20261213 --manifest data/pilot/versions/rubric-v0.2-20261213/manifest.json`.

Đây là rubric QA, chưa đủ thiết kế để so hiệu quả trên người. Seed có hai nội dung được sửa ADAS-008/026; không import đè DB cũ. Importer mặc định dùng bộ gốc; không tự chọn bộ mới.
