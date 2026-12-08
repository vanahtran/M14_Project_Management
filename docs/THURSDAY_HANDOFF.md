# Phần Văn trước trưa thứ Năm ngày 10 tháng 12

Đợt chuẩn bị kiểm ngày 08/12/2026: auth backend và trang đăng nhập đã có; QA phần độc lập đã chạy; báo cáo mốc đã soạn nháp ngoài repo. Chưa thể chốt luồng demo hoặc báo cáo kết quả cuối khi UI, review/export, CVAT và reuse/metrics chưa đủ đầu vào.

## Phần đã chuẩn bị của Văn

| Việc | Đầu ra | Trạng thái |
|---|---|---|
| Auth T15 | `backend/auth.py`, `manage_users.py`, `/api/auth/login/me/logout`, `/login.html`, JS auth dùng chung | 13 test auth và kiểm trình duyệt qua; chờ review/merge PR #12 |
| Tổ chức tích hợp | `DEMO_FLOW.md`, hợp đồng auth và danh sách nhận bài bên dưới | Có bước chạy và tiêu chí rõ; chưa nối thay module của thành viên |
| QA beta T22 | `TEST_MATRIX.md`, test restore DB app thật và evidence riêng | Phần độc lập qua; còn chờ review/export/UI, snapshot release và review chéo |
| Báo cáo T25 | `M14_Project_Reports/bao-cao-M14-10-12-2026.md` cạnh repo | Nháp cập nhật 08/12; chưa nộp, chưa được Tùng review, chưa có kết quả tương lai |

## Đầu vào cần nhận để làm tiếp

| Người | Phần chờ | Cần bàn giao cụ thể | Phần Văn tiếp tục sau khi nhận |
|---|---|---|---|
| Hòa | T08/T14/T19 | Commit/PR UI dùng API thật, multipart/DTO/error đúng backend, dùng auth chung; search/filter, lịch sử/chọn bản/nút export; bước chạy và lỗi còn lại | Chạy trình duyệt tạo → tìm → xem phiên bản → export, ghi TC01/02/06/07 |
| Tùng | T10 | Repository SQLite/transaction/CAS/audit và route review/history/resubmit hoạt động với auth thật, cách chạy/test | Kiểm hai role, tự duyệt bị chặn, review đồng thời một thành công/một 409; lấy revision cho T17 |
| Tùng | T18 | Repository export đọc release snapshot/bytes thật, route export được đăng ký và bước chạy; giữ auth riêng đã đăng ký | Kiểm đúng bản/ảnh/tiếng Việt, phối hợp Hòa review file |
| Tùng | T07 | Ba link thật, quyền truy cập cần thiết và evidence mở đúng job/frame | Văn đối chiếu và review CVAT; không dùng URL mẫu thay xác minh |
| Vũ | T20/T21 và rà 30 case | Commit/PR reuse/metrics/dashboard tối giản, log kiểm chống trùng/mẫu số; xác nhận rà nguồn/nội dung 30 case | Kiểm reuse/metrics và đưa kết quả thật vào demo/báo cáo |
| Minh | Review T15/T22 dự kiến và phối hợp seed | Review đúng commit auth/QA; xác nhận cách nhận seed trên API/DB T09 theo phần Minh đã nhận | Bổ sung evidence review độc lập, kiểm dataset nhóm và xử lý issue tích hợp đúng owner |

Backend T09/T17 của Minh đã có trong `product`; không chờ Minh viết lại. Nhánh Vũ có seed và công cụ/protocol trước đó, nhưng trên các ref đã kiểm chưa có T20/T21. Dữ liệu seed/ảnh không đồng nghĩa đã import vào app hoặc được review nội dung.

## Bằng chứng còn chờ

Các ref remote đã fetch: Hòa `fbc2669`, Minh `af5835b`, Tùng `61fa83d`, Vũ `b08b488`, product `90eeb08`. Chưa có commit mới từ các nhánh thành viên trong đợt kiểm này; không suy ra người đó chưa làm trên máy riêng.

App kiểm trên code `92aa87c` với auth thật báo schema `0002_t17`, auth/releases bật, reviews/exports/reuse/metrics tắt. OpenAPI chưa có route review/history/export/reuse. UI nghiệp vụ vẫn `USE_MOCK=true`. Kết quả chi tiết ở `TEST_MATRIX.md` và JSON evidence riêng.

## Nguyên tắc tiếp tục

Chỉ nhận bài có commit/PR, bước chạy, kỳ vọng/thực tế và lỗi còn lại. Có đầu vào thì Văn ghép cấu hình, chạy QA và ghi issue đúng owner; không tự viết repository, route hoặc UI nghiệp vụ thay thành viên. Không đăng ký nguyên khối `create_tung_router` vì auth đã được đăng ký riêng. Chưa có review độc lập thì không ghi Done, không tự hứa giờ bàn giao của người khác. Giữ phân công đợt hiện tại; chưa chia việc giai đoạn sau.

## Chốt phần độc lập của Văn

Auth có lối vào Đăng nhập từ trang chủ Văn trên desktop và mobile (commit `d76464f`), đã kiểm mở đúng `/login.html`. PR #12 đã chuyển sang sẵn sàng review, chưa có review độc lập và chưa merge. Rà remote lần cuối vẫn giữ các ref phía trên; chưa có đầu vào mới để chạy tích hợp toàn luồng. Báo cáo T25 vẫn là nháp hiện trạng chờ kết quả nhóm, không tự ghi Done.
