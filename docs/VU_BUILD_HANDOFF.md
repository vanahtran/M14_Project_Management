# Bàn giao kỹ thuật phần Vũ · 12/12/2026

Phạm vi T06/T16, T11, T20/T21, T23/T24, T26/T29. Code được kiểm tại `product` `bf7f4ff`. Codex thực hiện trực tiếp phần kiểm kỹ thuật TC08–TC10 theo yêu cầu của Vũ.

## Kết quả

| Phần | Kết quả và bằng chứng |
|---|---|
| T06/T16 · Dữ liệu | `scripts/seed_data.py --check` đọc 30 case, 30 ảnh, 0 lỗi. 30 cảnh báo là CVAT pending trong seed. Kiểm URL CVAT thật thuộc T07. |
| T11 · Bộ đề | [PR #22](https://github.com/vanahtran/M14_Project_Management/pull/22) đã vào `product`. Vũ xác nhận đã chốt phần bộ đề. |
| T20 · TC08 | Đạt trên DB SQLite test đã migrate. Gửi cùng payload lần đầu trả 201, gửi lại trả 200 và giữ event. Các test hồi quy kiểm gửi đồng thời, metadata khác và audit. [Test API](../tests/test_reuse_metrics.py) · [Test hồi quy](../tests/test_reuse_regressions.py) |
| T20 · TC09 | Đạt trên DB test. Reviewer tra revision 201 thấy đúng một task và đúng người ghi. Annotator bị chặn, revision lạ trả 404. [Test API](../tests/test_reuse_metrics.py) |
| T21 · TC10 | Đạt kiểm API và JavaScript. Fixture operational có một case, một reuse, thời gian trung bình 60 giây đến quyết định và 120 giây đến câu trả lời. Test kiểm mẫu số hai điều kiện, trạng thái rỗng, bộ lọc dashboard và phản hồi đến sai thứ tự. [Test API](../tests/test_reuse_metrics.py) · [Test dashboard](../tests/test_dashboard_regressions.py) |
| T23/T24 · Diễn tập và phạm vi | Có runbook và lượt diễn tập bộ đề. Theo xác nhận Vũ chuyển lại, Văn đã chốt phạm vi T24. Phạm vi bàn giao gồm ADAS 2D người/xe, tạo/tìm/duyệt, xem phiên bản, xuất Markdown/PDF, reuse và dashboard. Tạo và phát hành phiên bản qua API reviewer. |
| T26/T29 · Số liệu | Tái tính CSV diễn tập được 15/15 câu đúng mỗi điều kiện. Dữ liệu diễn tập dùng tình huống văn bản và tra case qua GitHub. Số liệu T26/T29 chính thức vẫn **Chưa đo**. |

## Kiểm chứng

Dùng Node Linux 22.16.0 trong thư mục bỏ qua của Git, cùng môi trường Python của dự án. Chạy nhóm test TC08–TC10, hồi quy reuse/dashboard, rehearsal và review/export được **43 passed**. Sau đó chạy toàn bộ suite được **355 passed, 71 subtests passed**, một cảnh báo deprecation của Starlette. Có kết quả browser QA đã lưu tại [biên bản Minh](MINH_REUSE_BROWSER_20261212.md). Lần kiểm này gồm API trên DB test và JavaScript trong test runner. Biên bản ghi nhận người thực hiện là Codex.

```bash
.venv/bin/python -m pytest -q tests/test_reuse_metrics.py tests/test_reuse_regressions.py tests/test_reuse_attempt_ui.py tests/test_dashboard_regressions.py tests/test_t28_rehearsal.py tests/test_t10_t18_integration.py
.venv/bin/python -m pytest -q
```

## Dữ liệu còn chờ

T26 cần raw log của người tham gia. Khi làm T29, đối chiếu ID lượt, mã câu/mã người, thời gian dương, đáp án khóa và reuse có event thật. Tổng hợp số người, số lượt hợp lệ, mẫu số và giới hạn mẫu để Văn rà. CSV diễn tập, raw log và báo cáo nộp lưu riêng ngoài Git. [Runbook](PILOT_RUNBOOK.md)
