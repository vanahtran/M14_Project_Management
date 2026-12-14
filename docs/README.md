# Tài liệu kỹ thuật M14

- [Minh — bàn giao phần hiện hành và demo 30 case](MINH_FINAL_HANDOFF.md).
- [Minh kiểm T09/T17, UI/auth/TC05/TC11 theo phân công ngày 11/12](MINH_REVIEW_20261211.md).
- [T28: lỗi từ diễn tập kỹ thuật và tự review liên phần](T28_TECHNICAL_REHEARSAL.md).

Lưu thiết kế dữ liệu, hợp đồng API, luồng giao diện và cách kết nối CVAT tại đây khi triển khai.

- [Bàn giao nhanh T05 cho Hòa và Tùng](T05_HANDOFF.md): đọc trước khi review công nghệ, schema và API.
- [Bàn giao T09: API case, ảnh, database và điểm ghép auth/review](T09_HANDOFF.md).
- [Bàn giao T17: guideline release, snapshot bất biến và tìm bản hiện hành/lịch sử](T17_HANDOFF.md).
- [T17 rà soát sau tích hợp product](T17_POST_INTEGRATION_REVIEW.md): auth cookie thật, compatibility renderer Markdown/PDF và các phần nhóm còn cần ghép.
- [T20/T21 tích hợp và sửa PR #15](T20_INTEGRATION_HANDOFF.md): bốn lỗi reuse, xung đột nhánh, test và migration `0003_t20`; [định nghĩa metrics](METRICS.md).
- [Cải tiến giao diện workspace](UI_POLISH_REVIEW.md): responsive, bộ lọc, bàn phím, kết quả kiểm Chrome và giới hạn UI còn dùng mock.
- [Tùng phản hồi T05](T05_TUNG_REVIEW.md): interface model/auth/review và các điểm cần Minh chốt trước T09/T10.
- [Hướng dẫn CVAT và kiểm link job/frame](CVAT_SETUP.md): cấu trúc link, allowlist và bằng chứng T07.
- [Hợp đồng lõi review T10](T10_REVIEW_CONTRACT.md): state machine, mã lỗi và trạng thái tích hợp product.
- [Seed dry-run và kế hoạch import T12](T12_SEED_IMPORT.md): map seed → DB, xử lý placeholder CVAT, transaction khi T09 lên.
- [Import seed vào SQLite](SEED_IMPORT.md): preview/apply 30 case, chống trùng, rollback và hướng dẫn chạy bằng user có sẵn.
- [Hợp đồng export T18](T18_EXPORT_CONTRACT.md): renderer Markdown/PDF từ release snapshot, mã lỗi và trạng thái tích hợp product.
- [Backup/restore SQLite và ảnh T22](T22_BACKUP_RESTORE.md): manifest hash, lệnh chạy và tiêu chí TC11.
- [Ma trận nghiệm thu TC01–TC12 T30](T30_TEST_MATRIX.md): QA kỹ thuật TC01–TC11, TC12 chờ dữ liệu người tham gia và Văn review cuối.
- [Checklist clone sạch và video T32](T32_CLEAN_CLONE_CHECKLIST.md): đã kiểm clone kỹ thuật tới `75e7277`; còn người khác chạy GUI/video và Văn nghiệm thu.

- [Sổ tay làm việc](So_tay_dieu_hanh_M14.html)
- [Quy trình GitHub](GITHUB.md)
- [Hướng dẫn chung](../GUIDE.md)

- [Bàn giao phần việc của Văn đến trưa 06/12](WEEK1_HANDOFF.md)

- [Mẫu nhận bài, review và phép kiểm CVAT](templates/REVIEW_RECORD.md)

## Điều phối và nhận bài

- [Phần Văn và đầu vào còn thiếu 14/12](VAN_CLOSEOUT_20261214.md): đã nhận PR #33, đối chiếu Sheet hiện hành, kiểm suite và file export; phiếu bàn giao theo từng owner trước T31/T33.

- [Hồ sơ phần Văn, QA và phiếu nghiệm thu](VAN_HANDOFF_20261213.md): Văn review cuối, người chạy kiểm giữ nguyên; báo cáo/slide/evidence lưu ngoài repo.

- [Kết quả phần Văn hiện hành](VAN_FINAL_CLOSEOUT_20261213.md): rubric đã chốt, CVAT online thật, hai lỗi UI đã sửa và ma trận actual QA.
