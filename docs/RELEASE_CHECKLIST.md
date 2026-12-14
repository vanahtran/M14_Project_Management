# T33 — Checklist phát hành và bàn giao, cập nhật 13/12/2026

**Đối chiếu 14/12:** [hồ sơ mới](VAN_CLOSEOUT_20261214.md) nhận PR #33 / `product` `8095deb`, suite 376 test/71 subtest qua và xác minh 12 mẫu export. Sheet đã ghi T07/T10/T18 hoàn thành từ 13/12; không cần mở lại phần ghép module. T03 chưa có xác nhận nhân sự, T31 chờ T29/rehearsal, T33 chờ T30/TC12 và T32 máy khác/video; chưa tạo tag/release.

Văn review cuối theo ủy quyền trong chat; Tùng giữ owner T30/T32. **Chưa tạo tag/release cuối.** [Biên bản hiện hành](VAN_FINAL_CLOSEOUT_20261213.md) là nguồn trạng thái; tài liệu trước đó ghi lịch sử.

| Điều kiện | Owner | Trạng thái thực |
|---|---|---|
| Phạm vi MVP/reviewer | Văn | Đã chốt: ADAS 2D, case/review/version/export/reuse/metrics; CVAT online, API reviewer cho publish; không mở AI/3D/plugin |
| VAN-R01–R03 | Văn chốt kỹ thuật, Vũ dữ liệu | Đã triển khai bundle rubric v0.2 riêng có manifest; chưa có lượt đo mới hoặc chứng minh bộ đề cân đối |
| VAN-R05 | Vũ; Văn review | Validator đã nhận; phải validate trước analyzer; reuse đối chiếu event/attempt thật |
| CVAT T07/TC03 | Tùng phần gốc; Codex xử lý theo Văn | Ba job/frame online 2833105 đã mở đúng ảnh; sidecar và backup có sẵn |
| Auth/beta T15/T22 | Văn | Test auth/quyền/CSRF, UI hai role, version/export/restore đã kiểm; không có lỗi chặn trong phần đã kiểm |
| Sửa lỗi UI | Codex theo Văn, Hòa giữ module | #30 bổ sung/resubmit và #31 search race đã sửa/retest, đóng qua PR #28 |
| T30 | Tùng tổng hợp; Văn review | TC01–TC11 đạt QA theo ma trận; TC12 người dùng còn thiếu |
| T26/T29 người dùng | Vũ | Chưa có raw log xác nhận; agent QA chỉ đưa phụ lục kỹ thuật, không trộn cohort |
| T31 | Văn | Báo cáo/kịch bản và rehearsal kỹ thuật đã có; chưa ghi Tùng tham gia hoặc có số liệu người dùng |
| T32 | Tùng | Clone sạch/venv riêng trên máy Văn, CI Ubuntu và lượt `75e7277` ngày 13/12 (375 passed, 1 skipped, 71 subtests, E2E HTTP); chưa có người khác chạy GUI/video theo tiêu chí |
| T03/hồ sơ lịch sử | Văn và từng thành viên | Đã tìm nguyên bản báo cáo 03/12, 06/12, 10/12 trong A-038 và giữ hash; còn xác nhận giờ/role/nộp thực, không điền thay |
| Backup/hướng dẫn | Văn tổng hợp | Đã backup/verify/restore 13 bảng, 6 ảnh, 3 release; quickstart được sửa và kiểm clone sạch |

## Quyết định release

Chưa coi đây là release đã nghiệm thu toàn bộ. Không tạo tag chính thức khi TC12/T32/đầu vào bắt buộc chưa đạt. Gói bàn giao ghi SHA/tree đã kiểm, hướng dẫn, evidence và backlog; không chứa credentials/DB thật. Phần kỹ thuật đã xong không thay số người tham gia, approval cá nhân hoặc xác nhận máy khác.

## Backlog cần nguồn thực

1. Vũ: pilot người dùng/raw log hoặc quyết định phạm vi đánh giá riêng thật của lead; không tự thay bởi agent.
2. Tùng/Hòa: người khác clone/chạy GUI, video thực và kết quả T32.
3. Từng thành viên/Văn: xác nhận giờ/role và bản gốc/link nộp lịch sử; không hồi tố bằng chứng mới.

Rubric và cách dùng số liệu agent đã được Codex chốt/thực hiện theo yêu cầu hoàn tất phần Văn; không còn để Văn quay lại chọn từng đề xuất.
