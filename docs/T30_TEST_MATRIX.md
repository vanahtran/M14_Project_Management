# T30 — Ma trận kiểm kỹ thuật hiện hành 13/12/2026

Tùng giữ owner tổng hợp T30; Văn review cuối. Codex thực hiện lượt kiểm dưới đây theo ủy quyền hoàn tất phần Văn, không gán thao tác cho thành viên khác. Cơ sở nhánh van/PR #28; SHA/tree sau merge ghi tại gói bàn giao và Sheet. App QA và restore riêng tại 127.0.0.1:8034/8035, schema 0003_t20; CVAT là online task 2833105.

Đã kiểm đủ bước kỹ thuật TC01–TC11 trên môi trường này; TC12 thiếu dữ liệu người tham gia. **Chưa chốt T30 toàn bộ hoặc release cuối.** Các tài liệu/test pre-work cũ không thay bảng actual này.

| TC | Kết quả | Actual/evidence |
|---|---|---|
| TC01 | Đạt QA | Tạo case bằng UI, thiếu câu hỏi báo lỗi; tải ảnh thật/link CVAT thật; reload còn dữ liệu. Case 6 và ảnh giữ đúng sau restore. |
| TC02 | Đạt QA | Đổi nhanh project/tag/status sau sửa trả 2 case; q không có trả 0; xóa lọc 6; chọn v1 trả 5. Hồi quy response cũ thành công/lỗi không ghi đè. |
| TC03 | Đạt QA online | Mở ba job 4821127/4821128/4821129 thuộc task 2833105; frame 0/1/2 và ảnh ADAS-001/011/030 đúng trong CVAT online. |
| TC04 | Đạt QA | Auth/cookie/CSRF/Origin thật; anon 401, annotator review 403, thiếu CSRF 403; UI annotator không có form duyệt. Test auth/role trong suite đã qua. |
| TC05 | Đạt QA | UI request_info v2 → owner bổ sung v3 → resubmit open v4 → reviewer approve resolved v5, history có actor/ngày/lý do/revision. Test đồng thời 201/409, một event/revision. |
| TC06 | Đạt QA | v1/v1.1 khác revision; UI chọn v1 giữ quyết định cũ; publish bản QA thứ ba qua API thật, JSON/Markdown ba release giữ nguyên sau restore. |
| TC07 | Đạt QA | Tải MD/PDF v1/v1.1 từ nút UI. Mỗi PDF 5 ảnh/5 trang, có tiếng Việt; đã xem toàn bộ trang render. Ảnh/hash thiếu bị chặn trong integration tests. |
| TC08 | Đạt QA | UI ghi reuse cùng payload hai lần, DB chỉ có một event cho task CVAT frame 2. Năm event demo riêng giữ nguyên; race/rollback kiểm bằng tests. |
| TC09 | Đạt QA | Endpoint impacted-tasks của revision cũ trả task đã ghi; đối chiếu revision thay thế. Hồ sơ Vũ 5 revision ×3 task cũng tái tính khớp. |
| TC10 | Đạt QA | Năm event demo chuẩn: dashboard/API đúng 5 case/5 event/5 task; tính tay mean từ timestamp khớp làm tròn API. Cohort pilot rỗng hiện Chưa đo 0/0. |
| TC11 | Đạt QA | Backup/verify/check-only/restore vào đích mới: 13 bảng giống từng hàng trước login, 6 ảnh cùng hash/bytes, 3 release/detail/Markdown đúng; app restore và PDF dùng được. |
| TC12 | Bị chặn | Không có raw log/người tham gia thật được xác nhận. Agent QA có báo cáo riêng, không được ghi thành pilot người dùng hoặc tự đổi tiêu chí. |

## Nguồn và giới hạn

- [Biên bản phần Văn](VAN_FINAL_CLOSEOUT_20261213.md), [evidence JSON](evidence/van-final-closeout-20261213.json).
- Log/JUnit, DB count/hash, before/after export và bản báo cáo ở `../M14_Project_Reports/final-closeout-20261213/`; DB/credentials/backup QA ở work, không commit.
- Full suite 376 test/71 subtest qua. [Minh QA Ubuntu](MINH_QA_20261213.md) độc lập trên product 2ed4af4/da33936; không gọi là đã kiểm hai bản sửa UI mới.
- Lượt 13/12 trên commit code `75e7277`: full suite **375 passed, 1 skipped, 71 subtests** (skip symlink Windows) và E2E core qua; không thay actual TC01–TC11. TC12 vẫn thiếu raw log/người tham gia thật.
- Targeted trên code tương đương `12c69cb` (`75e7277`): nhóm auth/review/release/backup-restore/T28 **111 passed, 28 subtests** trong 51 giây; là kiểm kỹ thuật, không thay nghiệm thu nhóm hoặc actual TC12.
- Khi có dữ liệu TC12, thu raw log ngoài repo theo [PILOT_PROTOCOL](PILOT_PROTOCOL.md)/[PILOT_RUNBOOK](PILOT_RUNBOOK.md): mã người, mã câu hỏi, phase/method, thời điểm/elapsed, câu trả lời, reuse, task/revision; chỉ tổng hợp aggregate vào repo, không commit PII hoặc gold.
- Các bước browser đã quan sát trong chat. Không tự tạo tên file screenshot/video chưa lưu.
- T32 cần bằng chứng người khác chạy/GUI/video theo tiêu chí gốc. Agent QA vẫn giữ riêng, không nhập vào tab Pilot người dùng.

Chỉ đóng T30 khi TC12 và các lỗi chặn/đầu vào bắt buộc còn lại đạt; không thay tiêu chí để tự chốt Done. Có sửa runtime mới sau lượt này phải kiểm lại phần ảnh hưởng và ghi SHA/evidence mới.

Bản chốt tải ảnh giữ metadata khi API trả delta; regression backend/auth DTO thật FAIL trước/PASS sau. Browser evidence trước đó giữ riêng theo SHA, xem biên bản phần Văn.
