# Phiếu nhận bài và review

Mẫu dùng cho T01/T02/T03/T13 do Tùng review hoặc T04/T06/T07/T11/T12 do Văn review. Sao chép phiếu đã điền vào nơi lưu evidence riêng; không ghi thông tin cá nhân hoặc gold answer vào repo.

## Nhận bài

- Task ID:
- Owner:
- Reviewer (khác owner):
- Nhánh / commit SHA đầy đủ:
- Link PR (nếu được phép push):
- File hoặc link đầu ra:
- Thời điểm nhận (giờ Việt Nam):
- Người nhận:

## Kiểm tra

| Tiêu chí từ CONG_VIEC.md | Bước đã chạy / đầu vào | Kỳ vọng | Kết quả thực tế | Evidence / lỗi |
|---|---|---|---|---|
| Điền đúng tiêu chí task | | | Chưa kiểm | |

- Môi trường / phiên bản / lệnh chạy:
- Dữ liệu dùng thử và quyền sử dụng:
- Người thực sự chạy kiểm tra:
- Ngày giờ kiểm:
- Kiểm tra lại sau sửa ở commit:

## Kết luận của reviewer

- Quyết định: **Chưa review** (chỉ đổi thành “Yêu cầu sửa” hoặc “Đồng ý” sau khi kiểm).
- Lý do / lỗi còn lại:
- Người xử lý / hạn thống nhất:
- Người xác nhận / ngày giờ / nguồn xác nhận:

Không coi file tồn tại hoặc demo đổi role phía trình duyệt là bằng chứng API phân quyền. Với T12 cần link log/video luồng thật, commit đã chạy và bằng chứng máy thành viên khác chạy được.

## Phụ lục cho T03

Mỗi thành viên xác nhận riêng bằng nguồn có thể đối chiếu:

> Tôi nhận các task […], xác nhận reviewer […] cho từng task. Giờ sẵn có: tuần 1 […], tuần 2 […], tuần 3 […]. Vướng/phụ thuộc […]. Tên nhánh riêng […].

Ghi người xác nhận, thời điểm và nguồn/link. Chỉ sau khi đủ 5 xác nhận mới đề nghị Tùng review T03. Dùng bảng CSV ở thư mục báo cáo để tổng hợp; không tự đánh dấu thay thành viên.

## Phụ lục TC03 — Văn kiểm CVAT

| Case ID | Link thực tế | Job/frame kỳ vọng | Job/frame mở thực tế | Kết quả | Evidence |
|---|---|---|---|---|---|
| Case 1 | | | | Chưa chạy | |
| Case 2 | | | | Chưa chạy | |
| Case 3 | | | | Chưa chạy | |
| Link không hợp lệ | | Báo lỗi rõ ràng | | Chưa chạy | |

Chỉ ghi “Đạt” sau khi mở thật và đối chiếu; helper kiểm cú pháp URL không thay được phép kiểm này. Không đưa token hoặc link chứa thông tin truy cập bí mật vào evidence công khai.
