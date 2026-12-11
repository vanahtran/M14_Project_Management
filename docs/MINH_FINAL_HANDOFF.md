# Minh — bàn giao phần hiện hành

**Cập nhật 12/12:** thông tin bên dưới ghi mốc demo ban đầu. Bản kiểm mới nhất trên PR #24 và trạng thái sẵn sàng bàn giao xem [MINH_REVIEW_20261211.md](MINH_REVIEW_20261211.md) và [T28_TECHNICAL_REHEARSAL.md](T28_TECHNICAL_REHEARSAL.md). T28-R01 từ diễn tập kỹ thuật đã sửa và có hồi quy; tiếp tục chờ phát sinh từ pilot thật, không còn mô tả toàn bộ T28 là chưa có đầu vào. Codex đã tự rà các phạm vi Văn/Hòa/Tùng theo yêu cầu Minh, không ghi thay approval của tài khoản thành viên.

Đối chiếu product f89eab1 ngày 10/12/2026. PR #19 đã merge; nhánh minh đồng bộ product, gồm UI/API của Hòa và QA mới của Văn. Không thực hiện merge PR trong lần bàn giao này.

## Đã thực hiện

- T05/T09/T17: schema/API, case/upload/SQLite, revision và release snapshot đã merge.
- Importer 30 case: transaction/rollback/idempotency; scripts/seed_data.py --check tại product f89eab1 đạt 30 case/30 ảnh, 0 lỗi, 30 cảnh báo CVAT pending. Không coi placeholder là link thật hoặc evidence duyệt.
- T15/T22 review: auth/quyền/session/CSRF, restore hai revision/hai release/snapshot/ảnh/Markdown/PDF đã kiểm trên DB tạm. Lỗi path Windows, containment và restore đè cây backup đã sửa, thêm hồi quy và merge qua PR #19.
- Nhận seed Vũ vào bản demo riêng mới tại `%LOCALAPPDATA%/GuidelineHubDemo/M14-product-f89eab1`: sao chép nhất quán DB demo đã import bằng SQLite backup API, nâng schema 0002_t17 → 0003_t20, chạy preview/apply/rerun importer nguồn hiện hành. Hai lượt apply đều inserted=0, unchanged=30, copied_images=0. Không làm lại hoặc nhân đôi case đã nhập.
- Demo mới có 30 case open/demo, 30 ảnh, 0 review/revision/release; CVAT pending đủ 30. verification.json và preview/apply/rerun.json nằm ngoài repo cùng DB; start-demo.ps1 mở app loopback port 8014. Credentials annotator giữ kín trong demo-login.txt, không commit/chia sẻ công khai.
- Hash DB đang dùng, DB demo cũ và WAL/SHM không đổi so với evidence review trước. Không migrate DB đang dùng, không tự duyệt dữ liệu, không tạo tài khoản reviewer thay người điều phối.

## Nhận và kiểm trên máy nhóm

Văn xác nhận đường dẫn DB/ảnh demo nhóm thực sự dùng; bản demo mới hiện chỉ ở máy Minh, chưa phải xác nhận đã triển khai máy nhóm. Dùng hướng dẫn SEED_IMPORT.md nếu cần import vào DB nhóm khác. Không copy cookie/credential hoặc đẩy DB lên Git. Người điều phối cấp reviewer riêng; Tùng bổ sung link CVAT thật rồi reviewer khác owner mới duyệt/phát hành. Không dùng seed pending để giả lập nghiệm thu CVAT hay tự nâng dữ liệu demo thành pilot.

## Ranh giới còn lại

- Hòa/Vũ: xác nhận hành động UI ghi reuse nếu kịch bản yêu cầu; Minh cung cấp API/model và sửa lỗi backend có bước tái hiện.
- Tùng: link CVAT thật/evidence T07. Văn/Tùng: nghiệm thu nhóm/T22/T30, backup/restore trên DB nhóm và video/clone sạch theo phân công.
- T28 của Minh phụ thuộc pilot T26: tiếp nhận lỗi dữ liệu/quyền, tái hiện rồi sửa và thêm hồi quy. Không đánh dấu T28 Done trước pilot hoặc nhận thêm tính năng thay thành viên.
- Bảng Công việc/Nghiệm thu: gắn link PR #7/#10/#13/#16/#18/#19 và evidence T15/T22/demo phù hợp; ghi người thực kiểm. Lần này không cập nhật Google Sheets hoặc gửi tin nhắn thay nhóm; không ghi approval của thành viên khi chỉ có Codex tự kiểm.
