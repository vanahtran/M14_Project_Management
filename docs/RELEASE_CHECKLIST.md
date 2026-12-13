# T33 — Điều kiện phát hành và bàn giao M14

Cập nhật 13/12/2026. Văn review/chốt cuối toàn bộ theo chỉ đạo trong chat; Tùng chủ trì T30/T32. **Chưa đủ điều kiện tạo release/tag.** Cơ sở ứng dụng `2ed4af4`; [hồ sơ kiểm và nhận bài](VAN_HANDOFF_20261213.md).

| Điều kiện | Người bàn giao | Trạng thái |
|---|---|---|
| Phạm vi MVP/T24 | Vũ tổng hợp, Văn chốt | MVP 2D/link thủ công giữ nguyên; mapping/rubric đã được Codex rà cụ thể tại VAN_VU_REVIEW_20261213.md; Văn cần chốt rubric/bộ mới |
| CVAT thật/T07 | Tùng | Chờ ba link/quyền/ảnh job-frame; seed vẫn 30 pending |
| Dữ liệu T06/T16, protocol T11 | Vũ | Seed dry-run 30/30 hợp lệ kỹ thuật; cần review nội dung/nguồn/gold |
| Pilot/T26 và phân tích T29 | Vũ | Raw agent đã nhận/tái tính khớp; VAN-R05 có validator qua review. Sheet Pilot người dùng chưa đo; cần cohort/log người dùng hoặc quyết định đổi phạm vi |
| UI/backend T27/T28 | Hòa/Minh | Giữ các fix đã merge; nhận lỗi/retest mới hoặc biên bản không phát sinh lỗi |
| Nghiệm thu cuối/T30 | Tùng tổng hợp | Chờ Văn chốt đủ TC01–TC12 trên SHA/môi trường, đóng lỗi chặn |
| Demo/báo cáo/T31 | Văn | Có kịch bản/nội dung, báo cáo 13/12; chờ số T29 và rehearsal thật |
| Clone sạch/video/T32 | Tùng, Hòa hỗ trợ | Chờ máy thành viên khác chạy và link video |
| Hồ sơ và xác nhận | Văn | Chờ role/giờ thật, link báo cáo gốc/nộp/feedback và xác nhận cuối |
| Backup/hướng dẫn | Tùng/Minh cung cấp, Văn tổng hợp | QA restore 13/12 đã qua; cần bản backup đúng SHA/dữ liệu phát hành |

## Phiếu quyết định release

- SHA ứng viên: `2ed4af4f52a0b1c576a69d67e8fcca6027b0a64e`.
- SHA đã nghiệm thu: chưa chốt. Thay đổi ứng dụng sau kiểm phải retest phần ảnh hưởng.
- Người chốt: Văn; trạng thái: chưa xác nhận release.
- TC/evidence/ngày/môi trường: điền sau lượt T30; không lấy ngày chạy test làm ngày nghiệm thu.
- Tag/ngày release: chưa tạo; chỉ tạo sau các điều kiện bắt buộc đạt.
- Báo cáo/slide/video/raw log: ngoài repo; link dùng được cần bàn giao trước phát hành.
- Bản backup: gồm DB + bytes ảnh, đã verify/restore; credentials không đóng gói.

## Backlog có owner

| Việc | Owner |
|---|---|
| CVAT, nghiệm thu T30 và clone sạch/video | Tùng |
| Đồng bộ UI_FLOW/API, kiểm export và sửa lỗi UI | Hòa |
| Review/version/auth/restore và sửa lỗi dữ liệu/quyền | Minh |
| Guideline/gold phiên bản mới và pilot người dùng; raw agent/validator đã bàn giao | Vũ |
| Xác nhận, review cuối, báo cáo/demo và release | Văn |
| UI tạo/publish guideline | Chưa giao thêm; demo dùng API reviewer hiện có |
| AI tìm kiếm/3D/plugin CVAT | Ngoài MVP, chưa lên lịch |
