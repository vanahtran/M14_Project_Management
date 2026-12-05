# M14 — Guideline Decision Log App · Thành viên và phân công

Phân công đối chiếu ngày **03/12/2026** với [Google Sheets — tab Cong viec](https://docs.google.com/spreadsheets/d/1m2G86c2vRVnkY17Z9KEA75iBWuXUWj5J-uHEhPuJTVI/edit?gid=891297318#gid=891297318). Trạng thái, lịch, review và bằng chứng thực tế cập nhật trong Google Sheets; tài liệu repo ghi phạm vi công việc và tiêu chí. Khi đổi phân công, cập nhật bảng chung và các file này trong cùng đợt thay đổi.

## Vai trò và công việc

| Thành viên | Phạm vi phụ trách | Task |
|---|---|---|
| Trần Anh Văn | Điều phối, chốt phạm vi/ưu tiên, xác nhận phân công, review chung và bàn giao; báo cáo lưu riêng. | [T01](CONG_VIEC.md#t01), [T02](CONG_VIEC.md#t02), [T03](CONG_VIEC.md#t03), [T13](CONG_VIEC.md#t13), [T25](CONG_VIEC.md#t25), [T31](CONG_VIEC.md#t31), [T33](CONG_VIEC.md#t33) |
| Nguyễn Huy Thiên Hòa | Frontend: luồng màn hình, tạo/xem case, tìm kiếm, lịch sử guideline, dashboard và sửa lỗi UI. | [T04](CONG_VIEC.md#t04), [T08](CONG_VIEC.md#t08), [T14](CONG_VIEC.md#t14), [T19](CONG_VIEC.md#t19), [T21](CONG_VIEC.md#t21), [T27](CONG_VIEC.md#t27) |
| Đinh Hữu Minh | Backend: chốt công nghệ/schema/API, lưu trữ, xác thực/quyền, phiên bản, reuse/metrics và sửa lỗi dữ liệu. | [T05](CONG_VIEC.md#t05), [T09](CONG_VIEC.md#t09), [T15](CONG_VIEC.md#t15), [T17](CONG_VIEC.md#t17), [T20](CONG_VIEC.md#t20), [T28](CONG_VIEC.md#t28) |
| Tạ Xuân Anh Vũ | Case ADAS, guideline tham chiếu, protocol/pilot, rà soát beta và phân tích kết quả. | [T06](CONG_VIEC.md#t06), [T11](CONG_VIEC.md#t11), [T16](CONG_VIEC.md#t16), [T23](CONG_VIEC.md#t23), [T24](CONG_VIEC.md#t24), [T26](CONG_VIEC.md#t26), [T29](CONG_VIEC.md#t29) |
| Nguyễn Thế Tùng | CVAT, module review, tích hợp, export, công cụ backup/restore, QA và kiểm cách chạy/video. | [T07](CONG_VIEC.md#t07), [T10](CONG_VIEC.md#t10), [T12](CONG_VIEC.md#t12), [T18](CONG_VIEC.md#t18), [T22](CONG_VIEC.md#t22), [T30](CONG_VIEC.md#t30), [T32](CONG_VIEC.md#t32) |

## Phân bổ giờ dự kiến

| Thành viên | Tuần 1 | Tuần 2 | Tuần 3 | Tổng |
|---|---:|---:|---:|---:|
| Trần Anh Văn | 6 | 2 | 6 | **14** |
| Nguyễn Huy Thiên Hòa | 10 | 12 | 10 | **32** |
| Đinh Hữu Minh | 10 | 12 | 10 | **32** |
| Tạ Xuân Anh Vũ | 10 | 12 | 10 | **32** |
| Nguyễn Thế Tùng | 11 | 12 | 9 | **32** |

Đơn vị: giờ ước lượng cho các task được giao. Hòa, Minh, Vũ và Tùng mỗi người 32 giờ; không tuần nào vượt giả định 12 giờ/người. Văn có 14 giờ task trực tiếp, ngoài phần điều phối và review chung chưa được tách thành giờ riêng. T01/T02 là công việc lịch sử trong bảng và đã nằm trong tổng giờ của Văn.

Đây là kế hoạch ước lượng; từng thành viên cần xác nhận thời gian thực tế ở tab Nhan su. Không tự đánh dấu xác nhận hoặc hoàn thành thay người khác.

## Nhánh làm việc

Mỗi thành viên dùng một nhánh riêng theo tên mình, ví dụ `van`, `hoa`, `minh`, `vu`, `tung`, xuyên suốt các giai đoạn. Tạo lần đầu từ `product`; push nhánh riêng rồi mở PR vào `product`, không đưa thay đổi vào `main`. Không cần cú pháp hoặc chia nhánh theo tuần/task. Khi người dùng yêu cầu chỉ làm cục bộ thì chưa push hay mở PR.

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
- Minh quản lý `src/backend/models.py`, `db.py` và `auth.py`. Tùng làm module review ở T10 và export ở T18 qua hợp đồng đã thống nhất; không sửa các file lõi song song với Minh.
- Vũ quản lý case/guideline trong `data/`, `docs/` và protocol pilot; chủ trì T24, Văn chốt phạm vi.
- Tùng điều phối tích hợp/QA. Hòa kiểm lại export của Tùng; Minh kiểm review/restore; Văn kiểm CVAT/pilot theo tab Nghiem thu.
- Mỗi task có reviewer khác owner, ghi cụ thể trong [CONG_VIEC.md](CONG_VIEC.md). Chỉ giao việc tiếp theo khi đầu vào cần thiết đã đủ.

Bản đồ file code hiện theo **đề xuất** FastAPI/Python + SQLite và HTML/CSS/JavaScript thuần. T05 phải chốt với nhóm trước khi triển khai; nếu đổi stack, cập nhật lại bản đồ file ở bảng chung và repo.

Xem [các mốc](CHECKPOINTS.md), [hướng dẫn](GUIDE.md) và [quy tắc](RULES.md).
