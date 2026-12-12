# Bàn giao kỹ thuật phần Vũ · 12/12/2026

Phạm vi T06/T16, T11, T20/T21, T23/T24, T26/T29. Đối chiếu trên `product` tại `bf7f4ff`. Người rà soát kỹ thuật của đợt bàn giao này là Codex.

## Kết quả đã kiểm

| Phần | Kết quả và bằng chứng |
|---|---|
| T06/T16 · Dữ liệu | Chạy lại `scripts/seed_data.py --check` được 30 case, 30 ảnh, 0 lỗi. 30 cảnh báo là trạng thái CVAT pending của seed. Việc kiểm URL CVAT thật thuộc T07. |
| T11 · Bộ đề | [PR #22](https://github.com/vanahtran/M14_Project_Management/pull/22) đã vào `product`, cập nhật bốn ảnh cùng câu hỏi, đáp án và nguồn. Vũ xác nhận phần chốt đã làm. Gắn bằng chứng xác nhận phiên bản protocol và đáp án dùng trong buổi đo vào hồ sơ nhóm. |
| T20 · TC08, TC09 | [PR #18](https://github.com/vanahtran/M14_Project_Management/pull/18) tích hợp reuse và truy task ảnh hưởng theo revision. Chạy lại test chống trùng và test tra task ảnh hưởng, gồm quyền reviewer và chặn release cũ. [PR #24](https://github.com/vanahtran/M14_Project_Management/pull/24) có bằng chứng Chrome QA cho gửi lặp và liên kết attempt. |
| T21 · TC10 | Chạy lại test metrics operational, pilot và trạng thái rỗng. [PR #23](https://github.com/vanahtran/M14_Project_Management/pull/23) ghi nhận dashboard khớp DB QA. |
| T23/T24 · Diễn tập và phạm vi | Có runbook và lượt diễn tập bộ đề. Đề xuất giữ beta ADAS 2D cho người và xe, luồng tạo/tìm/duyệt, xem phiên bản, xuất Markdown/PDF, ghi reuse và xem dashboard. Tạo và phát hành phiên bản qua API reviewer. Tùng review biên bản, Văn xác nhận phạm vi. |
| T26/T29 · Số liệu | Lượt diễn tập dùng tình huống văn bản và tra case qua GitHub. Chạy lại script phân tích trên CSV này cho 15/15 câu đúng mỗi điều kiện. Trạng thái số liệu chính thức là **Chưa đo**. Phép đo từng câu và reuse trên app để trống trong hồ sơ diễn tập. |

## Lệnh đã chạy

```bash
.venv/bin/python scripts/seed_data.py --check
.venv/bin/python -m pytest -q tests/test_reuse_metrics.py tests/test_reuse_regressions.py tests/test_reuse_attempt_ui.py tests/test_t28_rehearsal.py tests/test_t10_t18_integration.py
```

Kết quả nhóm test **27 passed, 12 skipped**. Mười hai test UI cần Node trong WSL. Báo cáo browser QA hiện có ở [biên bản Minh](MINH_REUSE_BROWSER_20261212.md). Lượt kiểm này chạy test tích hợp, phần nghiệm thu trên máy nhóm cần bằng chứng riêng.

## Điều kiện còn lại để nghiệm thu

- Tùng xác nhận TC08/TC09 và Hòa xác nhận TC10 trên môi trường nhóm, kèm SHA, task/revision, mẫu số và log hoặc ảnh.
- Đính kèm log rehearsal trên app nhóm. Tùng review T24, Văn chốt phạm vi và bản đề/đáp án dùng khi đo. [Checklist release](RELEASE_CHECKLIST.md)
- T26 cần raw log của người tham gia. T29 đối chiếu ID lượt, mã câu/mã người, thời gian dương, đáp án khóa và reuse có event thật trước khi tổng hợp. Báo cáo cho Văn phải có số người, số lượt hợp lệ, mẫu số và giới hạn mẫu. [Runbook](PILOT_RUNBOOK.md)
- CSV diễn tập, log người tham gia, báo cáo nộp và tệp có thông tin định danh lưu trong hồ sơ nhóm ngoài Git. Biên bản này lưu kết quả kỹ thuật và các mục còn chờ review.
