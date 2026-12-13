# M14 — Guideline Decision Log App · Thành viên và phân công

Phân công đối chiếu ngày **03/12/2026** với [Google Sheets — tab Cong viec](https://docs.google.com/spreadsheets/d/1m2G86c2vRVnkY17Z9KEA75iBWuXUWj5J-uHEhPuJTVI/edit?gid=891297318#gid=891297318). Trạng thái, lịch, review và bằng chứng thực tế cập nhật trong Google Sheets; tài liệu repo ghi phạm vi công việc và tiêu chí. Khi đổi phân công, cập nhật bảng chung và các file này trong cùng đợt thay đổi.

## Phân công hiện hành — 13/12/2026

Theo chỉ đạo Văn trong chat: “để cho t review hết cũng được”, sau đó yêu cầu thực hiện phần Văn. **Văn review cuối và chốt nghiệm thu toàn bộ T01–T33/TC01–TC12**, kể cả hồ sơ do Văn phụ trách; đây là thay đổi reviewer theo chỉ đạo, không phải ghi nhận đã duyệt. Người triển khai/chạy kiểm thử giữ nguyên. Review đã có vẫn giữ tác giả/ngày cũ, không đổi thành approval của Văn. Kết quả Codex phải ghi đúng Codex tự kiểm.

| Người | Phần tiếp tục thực hiện | Reviewer cuối |
|---|---|---|
| Tùng | T07 CVAT thật; T30 tổng hợp TC01–TC12; T32 clone sạch/video; hỗ trợ review/export | Văn |
| Hòa | UI tạo/tìm/review/version/reuse/dashboard; kiểm export; đồng bộ UI_FLOW và sửa lỗi T27 | Văn |
| Minh | API/DB; kiểm review đồng thời, auth, version và restore; sửa lỗi T28 | Văn |
| Vũ | Rà 30 case/nguồn/gold/protocol; kiểm reuse/metrics; raw log và phân tích T23/T26/T29 | Văn |
| Văn | Chốt bản/môi trường/phạm vi; review cuối; xác nhận nhân sự, báo cáo, demo T31 và bàn giao T33 | Văn chốt theo chỉ đạo; Codex không tự ghi đã duyệt |

Không đổi owner, giờ/hạn hoặc tiêu chí pilot. Phạm vi MVP giữ 2D người/xe, link CVAT và ảnh thủ công; AI/3D/plugin nằm ngoài MVP. Tạo/publish guideline qua API reviewer hiện có; UI tạo/publish chưa được giao thêm. Xem [hồ sơ điều phối hiện hành](docs/VAN_HANDOFF_20261213.md). Các phân công/reviewer trong phần lịch sử bên dưới phản ánh thời điểm cũ.

## Lịch sử phân công đến trước trưa thứ Năm 10/12/2026

Theo bảng Văn đã gửi và chỉ đạo mới nhất: hoàn tất đợt này rồi mới tính việc tiếp; không chuyển thêm task tương lai để giảm tải. Ghi nhận trước đó chuyển toàn bộ auth cho Tùng và T32 cho Văn được rút lại. Giữ code đã merge, chỉ sửa lại phân công.

| Người | Phần đã gửi, giữ nguyên |
|---|---|
| Văn | Auth T15 dựa trên code Tùng; tổ chức tích hợp T12 và QA tổng/beta T22; báo cáo T25. |
| Hòa | UI tạo/xem case T08 bằng API thật, phối hợp màn review, tìm kiếm/bộ lọc T14, lịch sử/chọn phiên bản/nút export T19. |
| Minh | API case/upload/DB/seed T09; revision/phát hành guideline T17; model và hợp đồng API dùng chung. |
| Vũ | Reuse/metrics T20 và dashboard tối giản T21; rà bộ 30 case hiện có, không mở rộng thêm. |
| Tùng | Review T10; export Markdown/PDF T18; xác minh link CVAT T07. Auth dùng chung là đầu vào phối hợp với Văn. |

Không đổi code review/export của Tùng hoặc nhận làm thay thành viên. Auth backend của Văn đã ở PR #12 chờ review; chưa tính cả luồng nhóm Done. Hòa/Minh/Tùng/Vũ bàn giao phần mình để Văn tích hợp và kiểm thật. Chưa phân công lại task sau mốc này; T30/T32 giữ owner cũ là Tùng, không chuyển sang Văn trong lần này.

## Task và ước lượng

Owner/reviewer cụ thể ở CONG_VIEC.md và bảng chung. Các nhãn tuần/giờ cũ chỉ là ước lượng từ kế hoạch gốc; chưa tính lại tải theo đợt trước trưa thứ Năm, không coi là giờ thành viên đã cam kết. Tiêu chí mốc hiện hành là bảng đã gửi phía trên. Chỉ thay trạng thái khi có evidence/review thật.

## T03 — Tiếp nhận xác nhận thực tế

Đối chiếu ngày 05/12/2026: tab Nhan su vẫn ghi **Chưa xác nhận** cho cả 5 người ở tuần 1. Các giờ trên là ước lượng task; 12 giờ/người/tuần trong bảng chung là giả định công suất. Không coi việc có tên trong phân công là đã đồng ý.

| Thành viên | Task tuần 1 | Giờ task dự kiến | Reviewer cho task của người này | Xác nhận vai trò/giờ/reviewer |
|---|---|---:|---|---|
| Trần Anh Văn | T01/T02/T03/T13 | 6 | Tùng | Chờ xác nhận và evidence |
| Nguyễn Huy Thiên Hòa | T04/T08 | 10 | Văn (T04), Minh (T08) | Chờ xác nhận và evidence |
| Đinh Hữu Minh | T05/T09 | 10 | Hòa | Chờ xác nhận và evidence |
| Tạ Xuân Anh Vũ | T06/T11 | 10 | Văn | Chờ xác nhận và evidence |
| Nguyễn Thế Tùng | T07/T10/T12 | 11 | Văn (T07/T12), Minh (T10) | Chờ xác nhận và evidence |

Mỗi người trả lời đủ: “Tôi nhận [Task ID], xác nhận reviewer [tên], sẵn có [số giờ từng tuần], vướng/phụ thuộc [nếu có]”. Văn ghi người xác nhận, thời điểm, nguồn/link và điều chỉnh giờ nếu khác kế hoạch vào tab Nhan su; Tùng review T03 sau khi đủ 5 xác nhận. Không tự điền thay thành viên.

Mỗi thành viên dùng một nhánh riêng theo tên mình, ví dụ `van`, `hoa`, `minh`, `vu`, `tung`, xuyên suốt các giai đoạn. Tạo lần đầu từ `product`; push nhánh riêng rồi mở PR vào `product`, không đưa thay đổi vào `main`. Khi người dùng yêu cầu chỉ làm cục bộ thì chưa push hay mở PR.

## Bắt đầu ngay

| Thành viên | Task đầu tiên | Bàn giao trước khi code/tích hợp |
|---|---|---|
| Văn | T03 | Xác nhận owner, reviewer và giờ tham gia; cập nhật TEAM.md/RULES.md |
| Hòa | T04 | docs/UI_FLOW.md và wireframe bốn màn hình |
| Minh | T05 | docs/ARCHITECTURE.md, docs/API.md, docs/DATA_MODEL.md; chốt công nghệ với nhóm |
| Vũ | T06 | 10 case có nguồn/quyền sử dụng, ảnh và quy tắc tham chiếu |
| Tùng | T07 | docs/CVAT_SETUP.md và kiểm đúng ba link job/frame |

## Ranh giới phối hợp

- Hòa sở hữu giao diện trong `src/frontend/`. Minh thống nhất hợp đồng API với Hòa trước khi ghép luồng.
- Minh quản lý `src/backend/models.py` và `db.py`. Văn phụ trách auth T15; Tùng sở hữu review T10 và export T18; nối auth vào `configure_auth` của T09, không sửa các file lõi song song với Minh.
- Vũ quản lý case/guideline trong `data/`, `docs/` và protocol pilot; chủ trì T24, Văn chốt phạm vi.
- Văn tổ chức tích hợp/QA trong đợt hiện tại. Hòa kiểm lại export của Tùng; Minh kiểm review/restore; Văn kiểm CVAT/pilot theo tab Nghiem thu.
- Mỗi task có reviewer khác owner, ghi cụ thể trong [CONG_VIEC.md](CONG_VIEC.md). Chỉ giao việc tiếp theo khi đầu vào cần thiết đã đủ.

Bản đồ file code hiện theo **đề xuất** FastAPI/Python + SQLite và HTML/CSS/JavaScript thuần. T05 phải chốt với nhóm trước khi triển khai; nếu đổi stack, cập nhật lại bản đồ file ở bảng chung và repo.

Xem [các mốc](CHECKPOINTS.md), [hướng dẫn](GUIDE.md) và [quy tắc](RULES.md).
