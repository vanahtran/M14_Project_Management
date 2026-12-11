# Minh — kiểm trực tiếp form reuse


Bổ sung cho [biên bản T28](T28_TECHNICAL_REHEARSAL.md), [bàn giao Minh](MINH_FINAL_HANDOFF.md) và [PR #24](https://github.com/vanahtran/M14_Project_Management/pull/24). Các ghi chú trước đó chưa có browser retest là trạng thái lịch sử.


## Kiểm trực tiếp trình duyệt — 12/12/2026


Kiểm head `13241199acf101702f785c1d354103c65ec86928` bằng Chrome khách, form thật + FastAPI + auth/session/CSRF thật, DB/ảnh QA riêng. Middleware chỉ trong tiến trình QA giữ phản hồi sau khi handler xử lý; không thay code auth/API/review/export hoặc DB đang dùng. Dữ liệu và attempt là fixture tổng hợp, không phải pilot người dùng.


- Double click Ghi nhận Reuse trong lúc chờ: chỉ một request.
- Hủy rồi mở lại: về chế độ thường, xóa/tắt attempt_id; chọn pilot và nhập lại mã tồn tại.
- Request cũ thành công trả muộn: form mới vẫn mở, nút đang ghi vẫn khóa; không đóng nhầm form mới.
- Request cũ lỗi scene 422 trả muộn: không hiện lỗi hoặc mở khóa form mới đang chờ.
- Phản hồi của request mới về: form đóng bình thường.
- Gửi lại đúng payload đã ghi: 200, không thêm event/audit.


Log 5 request: **201 → 201 → 200 → 422 → 201**. DB QA cuối có **3 reuse event / 3 reuse_recorded audit**, mỗi event gắn attempt_id=1; request sai scene không ghi dữ liệu. Hash DB đang dùng và hai DB demo cùng WAL/SHM trước/sau không đổi.


Chạy lại `tests/test_reuse_attempt_ui.py`, `tests/test_t28_rehearsal.py`, `tests/test_reuse_regressions.py`: **33 passed**, một cảnh báo TestClient/httpx. Toàn suite ở cùng code head từ lượt trước: **354 passed, 1 skipped, 71 subtests passed**; không ghi thành vừa chạy lại toàn suite ở lượt browser này. Không phát hiện lỗi mới cần sửa.


Evidence chi tiết cục bộ: `M14_Project_Reports/evidence/2026-12-12/minh-reuse-browser/` (summary.json, requests.jsonl, junit.xml, protected-before/after.json; DB/credentials không đưa lên Git). Các ảnh màn hình đã quan sát trong chat.


**Kết luận:** đủ bàn giao kỹ thuật T09/T17, T28-R01 và liên kết attempt UI. Còn điều phối/cấp attempt đúng participant/project/scene cho pilot thật, nghiệm thu máy nhóm/CVAT và các gate T26/T29/T30/T32; đây không phải approval của Văn/Hòa/Tùng. PR #24 đã merge vào product ngày 12/12/2026, commit bf7f4ff80491b6392cbc04e58c5b151d68d089c7. Đây là cập nhật trạng thái sau merge, không phải lượt chạy lại browser/test. Xem [chỉ mục evidence và checklist TC05/TC11](MINH_FINAL_HANDOFF.md) để chuẩn bị nghiệm thu trên SHA nhóm chốt.




## Tái kiểm bằng môi trường QA cách ly


1. Dùng DB/ảnh QA riêng; tạo fixture tổng hợp với auth thật: một case/review/release và một attempt thuộc tài khoản annotator, cùng project/scene. Không dùng seed pending hoặc DB đang dùng.
2. Đăng nhập Chrome, mở case đã phát hành → Áp dụng quyết định → chọn pilot và nhập mã attempt hiện có. Dùng scene-target-regression, task manual:browser-first, note Synthetic browser QA only, URL tùy chọn trống. Giữ phản hồi POST reuse sau handler; double click Ghi nhận.
3. Hủy/mở lại, xác nhận reset mode/attempt, rồi gửi task manual:browser-second với cùng attempt/scene/note. Cho success thứ nhất về trước success thứ hai: form mới vẫn mở và pending. Cho success mới về: form đóng.
4. Gửi lại payload task thứ nhất không đổi: 200, không thêm event/audit.
5. Gửi task manual:browser-invalid với wrong-scene-browser để backend trả 422, giữ phản hồi. Hủy/mở lại và gửi task manual:browser-third với scene hợp lệ. Cho lỗi cũ về trước success mới: form mới không nhận lỗi cũ, nút vẫn khóa; success mới về thì đóng.
6. Kiểm SQLite QA: ba task hợp lệ, mỗi event attempt_id=1; ba audit reuse_recorded; lượt sai scene không ghi. So sánh hash DB/WAL/SHM được bảo vệ trước/sau.


Đóng modal không hủy ghi ở server; retry muốn deduplicate phải giữ nguyên payload. Form chỉ liên kết attempt, không tạo/chấm/hoàn thành lượt. Screenshots được quan sát trong chat, không có file screenshot được commit. Đây là biên bản kết quả; log/JUnit chi tiết giữ cục bộ ở đường dẫn nêu trên. Bản cập nhật này chỉ thêm tài liệu, không sửa code sản phẩm.

