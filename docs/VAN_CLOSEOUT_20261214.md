# Văn — chốt hồ sơ kỹ thuật và đầu vào còn thiếu 14/12/2026

Codex thực hiện theo yêu cầu Văn làm nốt phần Văn trên nhánh `van`. Cơ sở kiểm là `product` `8095deb218ee57e5bf5ca0c244656c7acf5be0c2` (PR #33 đã merge); `van` được fast-forward từ `12c69cb`. Đây là cập nhật hiện hành; các hồ sơ 13/12 giữ nguyên evidence và ngày chạy cũ.

## Kết quả kiểm và nhận bàn giao

- Chạy lại toàn suite trên bản trên: **376 passed, 71 subtests passed**, 42,75 giây, không skip; một cảnh báo Starlette/httpx có sẵn. Python 3.11.18, Node 24.12.0; `pip check` sạch. Test dùng dữ liệu QA, không phải lượt người dùng hoặc GUI trên máy thành viên khác.
- Nhận PR #33: tài liệu và evidence T07/T10/T18/T30/T32, không có thay đổi runtime so với `12c69cb`. Review/export đã đăng ký qua `install_review_export(app)` và dùng auth chung; không cần ghép lại hoặc bật capability thủ công.
- Đã xác minh **12/12 file Markdown/PDF mẫu** tại `../M14_Project_Reports/final-closeout-20261213/` tồn tại và khớp SHA-256 trong manifest gốc. Gồm `before-release-{1,2,3}.{md,pdf}`, bốn file `guideline-…release-{1,2}.{md,pdf}` và `restored-release-3.{md,pdf}`. Có thể bàn giao các file mẫu này cho Tùng/Hòa; đường dẫn cục bộ không phải link chia sẻ đã gửi. Lượt này kiểm bytes/hash, không ghi thành lượt visual PDF mới.
- Log/JUnit và kiểm file mẫu ở `../M14_Project_Reports/van-closeout-20261214/`; [evidence tổng hợp](evidence/van-closeout-20261214.json) chỉ chứa kết quả không nhạy cảm.
- Audit kế hoạch không có lỗi phân công/phụ thuộc, nhưng `--require-artifacts` trả 1 vì T12 vẫn liệt kê `tests/test_smoke.py` chưa tồn tại. Các test integration thật đã có và suite qua; Tùng cần xác nhận bộ test nào là smoke chính thức rồi đồng bộ đường dẫn T12/T30. Không tạo file rỗng để làm audit xanh hoặc suy ra app chưa tích hợp từ tên file cũ.

## Đối chiếu bảng chung thực tế

Đọc trực tiếp [bảng M14](https://docs.google.com/spreadsheets/d/1m2G86c2vRVnkY17Z9KEA75iBWuXUWj5J-uHEhPuJTVI/edit) ngày 14/12; metadata sửa cuối `2026-12-13T08:26:58.081Z`.

- `Cong viec!A6:N39`: T01/T02/T05/T07/T08/T09/T10/T13/T14/T15/T17/T18/T19/T20/T21/T22/T24/T25 đang ghi **Đã xong / Đã duyệt**, ngày 13/12, evidence tại `12c69cb`. Đây là trạng thái đã có trên Sheet; lượt này không ghi mới approval hoặc đổi ngày/người review.
- `Nghiem thu!A6:M18`: TC01–TC11 ghi Đạt, người chạy **Codex (ủy quyền Văn)**; TC12 Bị chặn. Trạng thái này vẫn có giới hạn QA nêu trong [ma trận T30](T30_TEST_MATRIX.md), không suy thành pilot hoặc máy khác.
- `Nhan su!A6:N21`: cả năm người ở cả ba tuần vẫn Chưa xác nhận; 12 giờ/tuần là giả định, không phải giờ thực đã đồng ý.
- `Pilot!A6:O22`: phần đầu bảng chưa có lượt người dùng, summary Chưa đo; không quét hoặc suy đoán dữ liệu ngoài phạm vi đã đọc. TC12 và hồ sơ bàn giao hiện hành cũng chưa có raw log người dùng được xác nhận.
- Không sửa bảng chung trong đợt làm trên nhánh `van`. Các đoạn Git ghi T07/T10/T18 còn chờ Văn phải được đọc cùng trạng thái Sheet trên; không yêu cầu thành viên làm lại module đã tích hợp.

## Phần Văn đã xử lý và điều kiện để đóng

| Task | Kết quả hiện hành | Đầu vào còn thiếu |
|---|---|---|
| T01/T02/T13/T15/T22/T25 | Có hồ sơ và đã ghi hoàn thành trên Sheet; suite hiện hành qua, mẫu export có thật; bản gốc báo cáo được giữ riêng | Nguồn nộp/feedback mentor nếu cần xác nhận việc nộp; không ghi lại lịch sử theo lượt QA mới |
| T03 | Đã chuẩn bị phiếu tiếp nhận và đối chiếu bảng nhân sự | Xác nhận vai trò/task/giờ sẵn có thật của cả năm người, gồm Văn |
| T31 | Kịch bản năm phút đã cập nhật; báo cáo và lời dẫn 14/12 chuẩn bị ngoài repo; slide sáu trang 13/12 giữ nguyên là bản chuẩn bị | T29 người dùng từ Vũ; buổi diễn tập cùng Tùng, ID/môi trường/thời lượng và evidence thật; cập nhật slide số cuối sau đầu vào này |
| T33 | Đã nhận PR #33, kiểm lại bản hiện hành, lập danh sách thiếu theo owner và gói hồ sơ không chứa DB/credentials | T30 đủ TC12, kết quả T27/T28 sau pilot, T32 máy khác/video và T31 hoàn tất; sau đó mới chọn SHA cuối, tag/release |

## Phiếu đầu vào cần nhận

| Người / task | Cần gửi cho Văn | Điều kiện tiếp nhận |
|---|---|---|
| Vũ — T06/T16, T11/T23/T26/T29 | Xác nhận nội dung 30 case/rubric; bộ đo người dùng cân đối và manifest khóa trước đo; người tham gia được xác nhận, raw log và báo cáo có mẫu số, đối chiếu reuse thật | Rubric QA v0.2 đã có, không yêu cầu chọn lại; nếu dùng để so hiệu quả phải hoàn thiện thiết kế bộ đo. Validator qua trước analyzer; agent QA giữ riêng |
| Tùng — T12/T30/T32 | SHA kiểm, actual/evidence TC bắt buộc, bộ test smoke và đường dẫn đúng cho T12, biên bản người khác clone/chạy GUI, link video mở được; phối hợp rehearsal T31 | Không thay bằng clone kỹ thuật/CI sẵn có. T07/T10/T18 đã có trạng thái hoàn thành trên Sheet; mẫu export đã tìm thấy tại đường dẫn trên |
| Hòa — T04/T27, hỗ trợ TC07/T32 | Đồng bộ UI_FLOW với luồng/API hiện hành; kiểm chéo MD/PDF/UI trên bản nhóm; issue/retest sau pilot hoặc biên bản không phát sinh lỗi | T04 trên Sheet còn Cần sửa: UI_FLOW còn `pending/approved/rejected`, route `/review`, quyền anonymous dạng lựa chọn; phải đối chiếu trạng thái `open/resolved/needs_info/rejected`, form review trong chi tiết và auth thật trước chốt tài liệu |
| Minh — T28, hỗ trợ T30 | Kết quả review đồng thời/version/restore trên SHA nghiệm thu cuối; lỗi dữ liệu/quyền từ pilot và PR/retest, hoặc biên bản không phát sinh | QA Ubuntu cũ có giá trị theo SHA cũ; không ghi là kiểm GUI máy nhóm hoặc tự đóng T28 trước pilot |
| Từng thành viên, gồm Văn — T03 | “Tôi nhận [task/vai trò], sẵn có [giờ thực từng tuần], còn vướng [đầu vào]”, kèm nguồn/ngày xác nhận | Không dùng giờ dự kiến, commit code hoặc tên trong phân công thay xác nhận cá nhân |

Thứ tự khép: Vũ hoàn thiện bộ đo và pilot → Hòa/Minh xử lý hoặc ghi nhận kết quả sau pilot → Tùng tổng hợp T30, máy khác/video T32 → Văn nhận T29, rehearsal T31 và chốt T33. Có thể chuẩn bị máy khác/video kỹ thuật trước; chỉ đóng khi đủ các điều kiện hiện hành. Không tự gửi tin nhắn nhóm, nộp mentor, tạo tag hoặc release trong đợt này.
