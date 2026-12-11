# T33 — Điều kiện phát hành và bàn giao M14

Văn chuẩn bị 11/12/2026; reviewer Tùng. **CHƯA ĐỦ ĐIỀU KIỆN RELEASE.** Checklist điều phối này giữ nguyên T30/T32 của Tùng, không thay bảng nghiệm thu chính thức.

| Điều kiện bắt buộc | Người bàn giao / kiểm | Trạng thái và evidence cần |
|---|---|---|
| Phạm vi T24, dữ liệu/protocol/gold chốt | Vũ / Tùng; Văn chốt phạm vi | Chờ biên bản và xử lý VAN-R01–R03 trong [review của Văn](VAN_CLOSEOUT_REVIEW.md) |
| CVAT thật | Tùng / Văn | Chờ 3 link, job/frame, ảnh kiểm |
| Pilot và phân tích T26/T29 | Vũ / Văn | Chờ raw log, người/lượt/mẫu số/giới hạn; chưa đo |
| Lỗi pilot T27/T28 | Hòa, Minh / Tùng | Chờ issue, sửa/retest hoặc biên bản không phát sinh lỗi |
| Nghiệm thu cuối T30 | Tùng / Văn | Chờ TC01–TC12 đạt trên SHA chốt; evidence/người/ngày; đóng lỗi chặn |
| Demo/báo cáo T31 | Văn / Tùng | Kịch bản sẵn; chờ T29 và chạy thử |
| Clone sạch/video T32 | Tùng / Hòa | Chờ máy khác chạy, hướng dẫn đã kiểm, link video mở được |
| Review phần Văn/hồ sơ | Minh kiểm T15/T22; Tùng kiểm điều phối | Chờ xác nhận có nguồn; Codex tự kiểm không thay approval |
| Hướng dẫn/backup/giới hạn | Văn tổng hợp từ owner | Đúng dependency/migration/origin/seed/tài khoản; backup DB+ảnh đúng bản, kiểm restore; không đóng gói password/DB thật |

## Hồ sơ release

| Trường | Giá trị hiện tại |
|---|---|
| SHA đã nghiệm thu | Chưa chốt; `cf9d907` chỉ là cơ sở kiểm kỹ thuật 11/12 |
| PR vào product / reviewer | Chờ PR bàn giao và review |
| Tag / ngày release | Chưa tạo |
| Link TC01–TC12 / môi trường / người kiểm | Chờ T30 |
| Báo cáo / slide / video ngoài repo | Chờ T29/T31/T32 |
| Backup/restore | Có tự kiểm T22 10/12; chờ kiểm chéo và bản đúng SHA release |
| Tùng review T33 | Chờ xác nhận |

Chỉ tag SHA `product` đã kiểm khi mọi điều kiện bắt buộc đạt. Có sửa sau nghiệm thu phải chạy lại phần ảnh hưởng và cập nhật SHA/evidence trước tag. Không ghi ngày hoàn thành tương lai.

## Backlog có owner

| Phần còn lại | Owner hiện tại | Điều kiện / ưu tiên |
|---|---|---|
| VAN-R01–R03, nguồn/ảnh/gold, raw log và phép đo | Vũ; Văn review | Chặn khóa pilot/công bố kết quả |
| VAN-R05: hợp lệ log và mẫu số T29 | Vũ; Văn review | Chặn nghiệm thu phân tích khi chưa có cách kiểm đầu vào |
| CVAT, luồng nhóm, clone sạch/video | Tùng; Văn/Hòa kiểm theo task | Chặn nghiệm thu/bàn giao |
| Lỗi pilot UI/backend | Hòa/Minh; Tùng review | Mọi lỗi chặn đóng trước release |
| Xác nhận nhân sự, link nộp/phản hồi mentor | Văn | Chờ nguồn thật, không cam kết giờ thay thành viên |
| Đồng bộ UI_FLOW với API theo T04 | Hòa; Minh đối chiếu | Đóng sai lệch trạng thái/trường/role trước bàn giao |
| UI tạo/publish guideline | Chưa phân công; Văn điều phối khi nhóm chốt | API đã có; demo dùng API thật, chưa thêm scope/owner UI |
| AI tìm kiếm, 3D, plugin/API CVAT nâng cao | Chưa phân công | Roadmap ngoài MVP, chưa lên lịch |
