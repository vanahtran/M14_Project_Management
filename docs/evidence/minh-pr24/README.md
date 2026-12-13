# Evidence Minh sau merge PR #24

Cập nhật trạng thái 12/12/2026: PR #24 đã merge vào product tại bf7f4ff80491b6392cbc04e58c5b151d68d089c7. Văn/Hòa/Tùng đồng ý qua tin nhắn theo xác nhận của Minh, đã ghi nguồn trên PR; không tạo GitHub Approve thay thành viên.

Đọc [bàn giao hiện hành, bảng evidence và checklist TC05/TC11](../../MINH_FINAL_HANDOFF.md) trước khi nghiệm thu. [Biên bản Chrome](../../MINH_REUSE_BROWSER_20261212.md) bổ sung double click/retry, đóng mở khi API pending và phản hồi success/422 cũ. Kiểm browser và 33 test liên quan đã chạy ở code head 1324119; full suite cùng head trước đó 354 passed, 1 skipped, 71 subtests. Không coi kết quả này là nghiệm thu lại trên SHA release.

Bản cập nhật sau merge chỉ sửa tài liệu bằng Chrome Browser Use: không chạy test/lệnh hoặc tác động DB. JSON cũ giữ nguyên số liệu/ngày/SHA. Checklist TC05/TC11 mới đang chờ SHA, môi trường nhóm, người/ngày kiểm, actual/log và xác nhận T30; không tích Đạt từ evidence lịch sử. Không upload DB/credential/session.

## Hồ sơ kỹ thuật lịch sử trước merge

**Mốc hiện hành:** xem `recheck-20261212.json` cho lượt kiểm lại sau T28 và commit đã kiểm. Các số 76/340 bên dưới được giữ làm lịch sử nhận review TC05/TC11; không phải kết quả toàn suite mới nhất. T28-R01 đã được sửa/test theo [biên bản diễn tập](../../T28_TECHNICAL_REHEARSAL.md); chỉ còn chờ các lỗi mới/nhận xét từ pilot thật.


Ngày 11/12/2026, Codex chạy theo yêu cầu Minh; không phải approval của Hòa/Tùng/Văn. Product cơ sở c60592f, head trước bổ sung b0685f4. Chỉ thêm ghi JSON tùy chọn trong test TC05; không thay code backend/UI sản phẩm.


- `run-summary.json`: commit, phạm vi, kết quả và giới hạn.
- `tc05-result.json`: hai reviewer qua cookie/CSRF/Origin thật cùng expected_version=1, response 201/409, resolved/version 2, một review/một revision. Giá trị count được ghi sau assertion DB tương ứng, không lấy từ phỏng đoán.
- `restore-result.json`: TC11 trên DB/ảnh tạm; 13 bảng giống nguồn trước login, hai release/revision/item; JSON snapshot/detail và Markdown giữ nguyên, bytes ảnh cùng SHA256; PDF tạo được, FK/integrity sạch, auth/quyền/CSRF/logout và reuse retry qua.


Lần chạy nhóm nhận review: **76 passed, 0 skipped** trong 21,76 giây, một cảnh báo dependency TestClient/httpx. Toàn suite trước bổ sung evidence writer: **340 passed, 1 skipped, 71 subtests passed** (skip symlink thiếu quyền Windows). Không gọi kết quả 76 là full suite.


Log/JUnit đầy đủ giữ ngoài repo ở `M14_Project_Reports/evidence/2026-12-11/minh-pr24-review/targeted.txt` và `junit.xml`. Đối chiếu DB đang dùng/demo và WAL/SHM với hash lần trước không đổi. Repo chỉ lưu số liệu/assertion tổng hợp, không có DB, session, password, cookie hoặc token. Lệnh tái chạy và checklist review ở [biên bản nhận bàn giao](../../MINH_REVIEW_20261211.md).


Chưa có visual retest hoặc nghiệm thu máy nhóm. Không xác minh job/frame CVAT thật từ URL fixture. Restore PDF kiểm xuất thành công, không cam kết bytes PDF giống nguồn. T28 vẫn chờ issue/log pilot thực. Bản evidence này đủ để reviewer đọc kết quả kỹ thuật và tái chạy, không đóng thay các gate người review/triển khai nhóm.

