# Phần việc của Văn — mốc 12:00 ngày 06/12/2026

Nhánh làm việc: `van`. Chỉ làm cục bộ; không push hoặc mở PR.

## Phần đã thực hiện và nguồn đối chiếu

| Task của Văn | Việc đã làm cục bộ | Giới hạn |
|---|---|---|
| T01 | Tổng hợp phạm vi và tiêu chí từ kế hoạch sẵn có vào GUIDE.md | Chưa có xác nhận phạm vi/review mới để chốt task |
| T02 | Sao chép nguyên bản báo cáo khởi động 03/12 vào thư mục báo cáo ngoài repo; đã kiểm hash trùng nguồn | Việc sao chép không xác minh lại các tuyên bố trong báo cáo lịch sử; chưa có evidence review/link chia sẻ được cung cấp |
| T03 | Tổng hợp phân công dự kiến từ TEAM.md/CONG_VIEC.md, tạo mẫu thu xác nhận chưa điền | Không xác nhận thay 5 thành viên; chưa chốt task |
| T13 | Chuẩn bị nơi lưu và ghi chú bằng chứng của phần Văn làm | Chờ đầu vào T12; chưa hoàn thành báo cáo kết quả mốc, chưa được review/nộp |

Không tự ấn định giờ bàn giao hoặc cam kết cho thành viên khác. Không dùng prototype tạo theo yêu cầu xem demo làm sản phẩm nhóm hay bằng chứng nghiệm thu.

## Phần độc lập đã chuẩn bị xong để nhận review

| Phần Văn có thể tự làm | Tài liệu/đầu ra | Trạng thái của phần tài liệu |
|---|---|---|
| T01: viết rõ MVP, ngoài phạm vi, luồng sử dụng và tiêu chí đã có | GUIDE.md và CHECKPOINTS.md | Đã soạn; chưa tự xác nhận phạm vi hoặc review |
| T02: lưu bản lịch sử và đối chiếu nguyên bản | Báo cáo 03/12 ngoài repo, danh mục bằng chứng có hash và nguồn | Đã lưu/đối chiếu file; không ghi đã chia sẻ hoặc được duyệt |
| T03: đối chiếu owner/reviewer khác nhau, giờ dự kiến và quy trình nhận task/nhánh | TEAM.md, CONG_VIEC.md, RULES.md; CSV xác nhận để trống phản hồi | Đã chuẩn bị; chưa xác nhận thay thành viên |
| T13: chuẩn bị cấu trúc ghi nhận bằng chứng và danh sách chờ | Ghi chú 06/12 ngoài repo và tài liệu này | Đã chuẩn bị phần độc lập; báo cáo kết quả vẫn chờ T12 |

Bản nháp đề nghị review nằm tại `work/van-review-request.md`, chỉ ở máy, chưa gửi hoặc tạo issue/PR. Danh mục bằng chứng cục bộ nằm tại `M14_Project_Reports/danh-muc-bang-chung-van.json`; chỉ liệt kê file thật và hash, không đưa ra kết luận nghiệm thu.

Các task chưa được đổi thành Done chỉ vì phần soạn tài liệu đã xong. Việc xác nhận, review, chia sẻ và kết quả ứng dụng phải có nguồn thực tế.

## Đầu vào chưa nhận được để Văn tiếp tục

Các mục dưới đây chỉ phản ánh checkout và nguồn đã kiểm ngày 05/12/2026. Không khẳng định thành viên chưa làm trên máy/nhánh riêng.

| Người phụ trách theo kế hoạch | Đầu vào chưa nhận được | Phần của Văn phải chờ |
|---|---|---|
| Hòa | T04: UI_FLOW.md và wireframe | Review T04 |
| Vũ | T06: 10 case, ảnh, nguồn/quyền, guideline; T11: protocol và bộ câu hỏi/đáp án theo quyền truy cập | Review T06/T11 |
| Tùng | T07: link CVAT thực tế và bằng chứng đúng job/frame; T12: bản tích hợp, commit, hướng dẫn chạy, log/video | Kiểm TC03, review T07/T12, tổng hợp T13 |
| Minh | T05: schema/API; T09: API case | Đầu vào cho nhóm tích hợp T12; Văn không triển khai thay |
| Cả 5 thành viên | Xác nhận vai trò, reviewer và giờ sẵn có có nguồn đối chiếu | Chốt T03 |
| Tùng, theo vai trò reviewer | Review T01/T02/T03/T13 | Chốt các task của Văn |

T08 của Hòa và T10 của Tùng cũng là phụ thuộc của T12; chưa nhận được code/evidence trên checkout đã kiểm. Khi cần các đầu vào này, báo Văn và chờ; không tự viết thay.

## Cách ghi nhận khi có đầu vào

Dùng [phiếu review trống](templates/REVIEW_RECORD.md). Ghi đúng commit/file được nhận, người thực sự kiểm, thời điểm, bước chạy, kết quả thực tế và bằng chứng. Không điền kết quả trước khi chạy hoặc xác nhận thay reviewer.

Mẫu `xac-nhan-nhan-su-06-12-2026.csv` trong thư mục báo cáo chỉ có dữ liệu phân công dự kiến; trường xác nhận, giờ thực tế và evidence vẫn để trống/chưa xác nhận. Chỉ cập nhật theo phản hồi thật.

## Công cụ hỗ trợ của Văn

```bash
python3 scripts/check_week1.py --output work/week1-audit.json
python3 -m unittest discover -s tests -p 'test_check_week1.py' -v
```

Công cụ kiểm metadata kế hoạch và file trên checkout, gồm báo cáo ngoài repo; không kết luận về tiến độ thực của người khác. `--require-artifacts` exit 1 khi thiếu file; không phải kết quả nghiệm thu ứng dụng. Mọi task vẫn `acceptance: not_assessed`.

Nguồn đối chiếu đã đọc: CONG_VIEC.md, TEAM.md, CHECKPOINTS.md và bản chụp các tab Google Sheets ngày 05/12 trong thư mục báo cáo riêng. Bảng chung tại lần đọc đó còn ghi “Chưa xác nhận” cho nhân sự, “Chưa chạy” cho TC01–TC05; đây là nội dung bảng, không phải xác nhận độc lập rằng chưa ai làm.

Phần soạn/lưu/đối chiếu độc lập của Văn đã chuẩn bị như bảng trên. Các bước xác nhận và báo cáo kết quả hiện chờ các đầu vào đã liệt kê. Không điền phần còn thiếu, không cập nhật bảng chung, không gửi tin nhắn hoặc thực hiện phần việc của người khác thay họ.
