# M14 — Guideline Decision Log App · Các mốc triển khai

Phân công đối chiếu ngày **03/12/2026** với [Google Sheets — tab Cong viec](https://docs.google.com/spreadsheets/d/1m2G86c2vRVnkY17Z9KEA75iBWuXUWj5J-uHEhPuJTVI/edit?gid=891297318#gid=891297318). Trạng thái, lịch, review và bằng chứng thực tế cập nhật trong Google Sheets; tài liệu repo ghi phạm vi công việc và tiêu chí. Khi đổi phân công, cập nhật bảng chung và các file này trong cùng đợt thay đổi.

Các mốc sau là kế hoạch, chưa phải xác nhận hoàn thành. Giờ dự kiến và phụ thuộc chi tiết ở [CONG_VIEC.md](CONG_VIEC.md); owner/reviewer ở [TEAM.md](TEAM.md).

## Tuần 1 · 30/11–06/12/2026 — Luồng đầu tiên

- **Trần Anh Văn:** [T01](CONG_VIEC.md#t01), [T02](CONG_VIEC.md#t02), [T03](CONG_VIEC.md#t03), [T13](CONG_VIEC.md#t13).
- **Nguyễn Huy Thiên Hòa:** [T04](CONG_VIEC.md#t04), [T08](CONG_VIEC.md#t08).
- **Đinh Hữu Minh:** [T05](CONG_VIEC.md#t05), [T09](CONG_VIEC.md#t09).
- **Tạ Xuân Anh Vũ:** [T06](CONG_VIEC.md#t06), [T11](CONG_VIEC.md#t11).
- **Nguyễn Thế Tùng:** [T07](CONG_VIEC.md#t07), [T10](CONG_VIEC.md#t10), [T12](CONG_VIEC.md#t12).

Điều kiện kiểm tra:

- T03 xác nhận phân công và thời gian; T04/T05 thống nhất màn hình, schema, API và công nghệ trước khi tích hợp.
- T06 có 10 case hợp lệ; T07 kiểm đúng job/frame CVAT.
- T08/T09/T10 nối được tạo case → review; T12 dùng API thật để tạo → duyệt → tìm → mở lại CVAT, chạy theo GUIDE trên máy thành viên khác. TC01–TC05 được kiểm theo phạm vi triển khai.
- T11 chốt protocol và đáp án tham chiếu trước pilot. T13 tổng hợp mốc 06/12 ở nơi lưu báo cáo riêng.

### Ghi nhận cục bộ của Văn ngày 05/12

- Làm trên nhánh `van`, chưa push phần việc của Văn.
- Đã tổng hợp phạm vi T01 theo kế hoạch hiện có, giữ bản báo cáo khởi động T02 ngoài repo và tạo mẫu thu xác nhận T03 chưa điền.
- Phần độc lập đã có: tài liệu phạm vi/luồng T01, lưu nguyên bản T02, đối chiếu phân công và mẫu xác nhận T03, danh mục bằng chứng và bản nháp đề nghị review cục bộ. Các đầu ra này chưa thay cho xác nhận hoặc nghiệm thu.
- T13 đang chờ đầu vào T12; chưa hoàn thành báo cáo kết quả mốc hoặc xác nhận nghiệm thu.
- Các đầu vào review T04/T06/T07/T11/T12 chưa được nhận trên checkout đã kiểm. Không kết luận tác giả chưa làm; không triển khai hoặc điền thay.
- Không tự đặt giờ bàn giao/cam kết cho thành viên; chờ phản hồi thật. Chi tiết người/task/đầu vào đang chờ ở [WEEK1_HANDOFF.md](docs/WEEK1_HANDOFF.md).

## Tuần 2 · 07–13/12/2026 — Beta, guideline và export

- **Trần Anh Văn:** [T25](CONG_VIEC.md#t25).
- **Nguyễn Huy Thiên Hòa:** [T14](CONG_VIEC.md#t14), [T19](CONG_VIEC.md#t19).
- **Đinh Hữu Minh:** [T17](CONG_VIEC.md#t17).
- **Tạ Xuân Anh Vũ:** [T16](CONG_VIEC.md#t16), [T23](CONG_VIEC.md#t23), [T24](CONG_VIEC.md#t24).
- **Nguyễn Thế Tùng:** [T15](CONG_VIEC.md#t15), [T18](CONG_VIEC.md#t18), [T22](CONG_VIEC.md#t22).

Điều kiện kiểm tra:

- Hòa hoàn thiện tìm kiếm T14 và lịch sử guideline T19; Tùng làm auth/phân quyền T15 bằng phần auth đã chuẩn bị, Minh làm revision/release T17 và review auth dự kiến. Điều chỉnh T15 do Văn chỉ đạo ngày 08/12; chưa xác nhận tích hợp hoặc Done.
- T18 xuất đúng snapshot, ảnh và tiếng Việt. Hòa kiểm lại export của Tùng.
- T16 nâng bộ case lên khoảng 30 case được review, có nguồn hợp lệ.
- T22 kiểm beta: TC04/TC06/TC07/TC11 cho quyền, phiên bản, export và khôi phục dữ liệu; có evidence và lỗi chặn được xử lý.
- T23 diễn tập beta theo protocol, có thể ghi log thủ công; không dùng số giả hoặc để lộ gold answer.
- Vũ chủ trì rà soát T24, Tùng review, Văn chốt phạm vi beta. T25 cập nhật mốc 10/12 và 13/12 ở nơi lưu báo cáo riêng.
- **Reuse/metrics T20 và dashboard T21 chuyển sang tuần 3.** Beta tuần 2 chưa cần hai phần này để rehearsal; pilot chính thức chờ T20. Không ghi beta đã có tính năng chưa triển khai.

## Tuần 3 · 14–20/12/2026 — Reuse, pilot và bàn giao

- **Trần Anh Văn:** [T31](CONG_VIEC.md#t31), [T33](CONG_VIEC.md#t33).
- **Nguyễn Huy Thiên Hòa:** [T21](CONG_VIEC.md#t21), [T27](CONG_VIEC.md#t27).
- **Đinh Hữu Minh:** [T20](CONG_VIEC.md#t20), [T28](CONG_VIEC.md#t28).
- **Tạ Xuân Anh Vũ:** [T26](CONG_VIEC.md#t26), [T29](CONG_VIEC.md#t29).
- **Nguyễn Thế Tùng:** [T30](CONG_VIEC.md#t30), [T32](CONG_VIEC.md#t32).

Thứ tự và điều kiện kiểm tra:

1. Minh hoàn tất T20 đầu tuần: reuse không tính trùng, truy vết task ảnh hưởng và API metrics từ log thật.
2. Hòa làm T21 sau T20; Vũ chạy pilot T26 khi T20/T23/T24 đủ điều kiện. Dashboard đối chiếu được mẫu số; khi chưa có dữ liệu ghi chưa đo.
3. T26 triển khai đầu/giữa tuần để còn thời gian T27/T28 sửa lỗi và T29 phân tích; giữ raw log, không sửa gold theo kết quả.
4. T30 chạy lại TC01–TC12 sau T20/T21/T27/T28, bao gồm reuse và metrics. Evidence/ngày kiểm đầy đủ; lỗi chặn đã đóng.
5. T31 chuẩn bị kịch bản demo và tài liệu riêng; T32 kiểm clone sạch trên máy khác, cập nhật hướng dẫn chạy và quay video dự phòng.
6. T33 chỉ tag/release đúng commit đã kiểm khi T30/T31/T32 hoàn tất; bàn giao giới hạn và backlog có owner.

## Công suất và quy tắc chốt mốc

| Thành viên | Tuần 1 | Tuần 2 | Tuần 3 | Tổng giờ task |
|---|---:|---:|---:|---:|
| Trần Anh Văn | 6 | 2 | 6 | 14 |
| Nguyễn Huy Thiên Hòa | 10 | 12 | 10 | 32 |
| Đinh Hữu Minh | 10 | 7 | 10 | 27 |
| Tạ Xuân Anh Vũ | 10 | 12 | 10 | 32 |
| Nguyễn Thế Tùng | 11 | 17 | 9 | 37 |

Sau điều chỉnh T15 ngày 08/12, Tùng có 17 giờ task dự kiến tuần 2, vượt giả định 12 giờ; cần Văn thống nhất lại tải/lịch, chưa tự cam kết giờ mới. Các thành viên khác xem bảng trên; Văn bao quát điều phối và review ngoài 14 giờ task trực tiếp. Đây là giả định cần thành viên xác nhận tại tab Nhan su. Khi có vướng hoặc thiếu công suất, cập nhật issue/Google Sheets và thống nhất điều chỉnh trước khi đổi cam kết.

Chỉ tính hoàn thành khi đạt tiêu chí task, reviewer khác owner xác nhận, có evidence/PR và ngày hoàn thành thực tế. Báo cáo và bản nộp mentor lưu riêng ngoài repo main.
