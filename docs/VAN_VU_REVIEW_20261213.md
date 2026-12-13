# Văn nhận bàn giao Vũ — review kỹ thuật 13/12/2026

Codex thực hiện theo yêu cầu Văn “anh Vũ bàn giao này m làm tiếp đi”. PR được rà: **#27**, head `51770d56effc8b3153b3b8518cefb9bc9e946381`, base `product` `2ed4af4`. Gói ZIP nhận từ Văn có SHA-256 `4d9f610d7aa1c08cc2858b9b02be8e10ae8d031c390ddca33b375dd125ad6392`. Đây là kết luận kỹ thuật và phương án áp dụng trong hồ sơ; chưa ghi Văn đã ký nghiệm thu hoặc tự đổi tiêu chí Sheet.

PR #27 đã merge vào product tại `da339363860dd921bb8c6958eed08cbce276117b` sau review kỹ thuật. Các thay đổi rubric và phê duyệt nghiệm thu vẫn giữ trạng thái ghi dưới đây.

## Cập nhật sau ủy quyền hoàn tất phần Văn

Văn tiếp tục yêu cầu hoàn tất toàn bộ phần Văn khi đi có việc. Codex đã triển khai phương án rubric thành [bundle v0.2 riêng](../data/pilot/versions/rubric-v0.2-20261213/README.md), chốt dùng agent làm QA và giữ nguyên yêu cầu pilot người dùng. Các câu “chờ Văn chọn rubric” trong biên bản review ban đầu bên dưới là lịch sử; xem [kết quả hiện hành](VAN_FINAL_CLOSEOUT_20261213.md). Không sửa gold/release của lượt cũ hoặc ghi chữ ký cá nhân của Văn.

## Kết quả nhận và đối chiếu

- Nhận đủ báo cáo, CSV rà 30 case, CSV/JSON 40 nguồn ảnh, raw CSV/JSON agent, JUnit và kết quả validator/tái tính. Gói gốc và bản tái kiểm giữ ngoài Git tại `../M14_Project_Reports/van-review-vu-2026-12-13/`; không chạy script tải nguồn đi kèm ZIP.
- Hash **40/40 ảnh cục bộ** và tác giả/giấy phép/URL ghi trong SOURCES khớp bảng audit. Phân loại audit của Vũ: **7 exact_original, 33 visually_consistent**. Đợt này không gọi lại toàn bộ nguồn Wikimedia; không nâng 33 đối chiếu trực quan thành khớp byte gốc hoặc kết luận pháp lý về quyền dùng.
- Tái chạy validator và analyzer từ repo trên CSV: JSON kết quả **khớp hoàn toàn** hai file bàn giao. Đề/gold/protocol khớp fingerprint; cả 30 câu trả lời khớp lựa chọn trong JSON gốc và điểm chấm theo gold.
- Mỗi điều kiện **15/15 đúng**, 3 agent; có **6 khoảng thời gian theo vòng 5 câu**. Trung bình Baseline **13,064 giây/vòng**, Pilot **30,418666… giây/vòng** (làm tròn 30,419). CSV có **0 dòng thời gian từng câu**. Mốc đầu/cuối theo vòng khớp elapsed_ms.
- Kiểm riêng sau vòng trả lời: **15 event/15 task/5 revision**, **15 retry deduplicated**, mỗi revision **3 task ảnh hưởng**. ID event/task/revision/agent/câu khớp giữa CSV và JSON/API lưu trữ. Không gọi lại DB QA gốc trong lượt review này.
- JUnit tác giả: 41 test mục tiêu qua; full 439 testcase gồm 368 test + 71 subtest, không lỗi/skip. Lượt kiểm tích hợp trên `van` ban đầu có hai lỗi audit kế hoạch do thay reviewer ở PR #28, không phải lỗi ứng dụng Vũ; đã sửa audit và bổ sung hồi quy chính sách reviewer có khai báo rõ ràng. Lượt sau **369 passed, 71 subtests passed**, một cảnh báo dependency, 40,98 giây. Ruff hai file Python của PR #27 và git diff --check đạt.

Số tổng hợp máy đọc ở [evidence review](evidence/van-vu-review-20261213.json). Không commit raw log hoặc hồ sơ có thể chứa dữ liệu cá nhân.

## VAN-R01 — Cách dùng hai bộ đề

**Chấp nhận mapping của Vũ như phân tích khác biệt kỹ năng**, không coi đó là chứng minh hai bộ tương đương độ khó. Áp dụng trong báo cáo hiện tại:

1. Bộ đã chạy chỉ dùng mô tả QA agent; không kết luận app làm nhanh hơn/chậm hơn cho người dùng hoặc tăng độ đúng dựa trên hai bộ này.
2. Giữ nguyên bytes đề/gold/protocol để tái tính. File `_note` cũ nói tương đương/scene độc lập là phát biểu lịch sử chưa được xác minh, không dùng làm kết luận trong báo cáo. [Manifest](../data/pilot/manifests/agent-qa-20261212.json) ghi fingerprint lúc review, không giả thành đã khóa trước khi đo.
3. Nếu đo hiệu quả tiếp: Vũ chuẩn bị bộ mới có ma trận kỹ năng, số quyết định/câu và độ khó cân đối; tách câu cargo/ma-nơ-canh hoặc tạo cặp cùng cấu trúc. Gộp PILOT_03/04 vào cùng nhóm scene khi đánh giá độc lập vì cùng bãi đỗ; không tính thành hai scene độc lập chỉ do khác ảnh.
4. Khóa phân bổ bộ/điều kiện và thứ tự AB/BA trước đo; với số người lẻ ghi rõ phân bổ, không gọi 2 AB/1 BA là cân bằng hoàn toàn. Ghi từng lượt thời gian theo câu đúng protocol.

VAN-R01 đã có hướng xử lý cho báo cáo agent; điều kiện để dùng bộ mới đo hiệu quả vẫn chờ Vũ bàn giao và Văn duyệt phiên bản mới.

## VAN-R02/R03 — Phương án rubric cụ thể cho bản tiếp theo

Đây là bản đề xuất đủ cụ thể để Văn chốt và Vũ triển khai; **không ghi đè guideline/gold/seed của lượt QA cũ**. Việc áp dụng cần một bộ phiên bản mới được khóa riêng.

| Mục | Phương án review | Việc Vũ cần bàn giao trước lần đo mới |
|---|---|---|
| Giỏ/thùng cố định | Thuộc box xe; đồ đeo sát người thuộc box người/rider. Không suy ra thùng cố định chỉ từ màu hoặc đứng gần xe. | Bổ sung V04/R02, chỉ rõ vùng giỏ/thùng ở ADAS-007 và PILOT_02. |
| Ma-nơ-canh/biểu tượng | Không gán pedestrian cho hình in, biểu tượng hoặc mô hình giả người; vẫn gán người thật đứng cạnh. | Bổ sung R04 và vùng đích trên ảnh. Ảnh PILOT_02 đã xem cho thấy thân trưng bày quần áo trên xe kéo ở vùng giữa; không coi toàn bộ người quanh xe là ma-nơ-canh. |
| Blur/glare | Gán khi vẫn nhận dạng lớp và xác định ranh giới đủ rõ; box theo thân vật thể nhìn thấy, bỏ quầng đèn/bóng. Không đủ ranh giới thì chuyển reviewer/ignore theo batch. | Gắn điều khoản blur/glare vào rubric, đối chiếu BASE_03/PILOT_01 rồi khóa gold mới. |
| ADAS-008 bán tải mui cao | Theo V01 chọn `car` khi nhận diện là bán tải; riêng mui/thùng bạt cao không đủ căn cứ đổi thành truck. | Sửa reference answer và guideline_ref trong bộ kế tiếp; nếu batch muốn ngoại lệ phải mô tả tiêu chí nhận dạng trước, không hồi tố. |
| ADAS-026 xe lăn | Đề xuất box `pedestrian` chỉ bao phần người nhìn thấy; xe lăn không gán thành xe cơ giới và không tự gộp vào box người. | Bổ sung R06, cung cấp ví dụ box/vùng đích để Văn duyệt. Tách quy ước người ngồi xe lăn khỏi người đẩy. |
| Câu phụ đuôi xe ADAS-026 | Ảnh đã xem chỉ lộ một phần xe ở sát trái; không có cơ sở từ ảnh để xác nhận “≥20%”. | Bỏ câu phụ khỏi bản đo mới hoặc bổ sung vùng/căn cứ đủ rõ và review lại; không giữ khẳng định định lượng hiện tại làm gold. |
| Kích thước tối thiểu | Đề xuất cố định `max(width, height) ≥ 15 px` trên ảnh gốc cho batch mới, kèm yêu cầu nhận diện được lớp. Không đo trên thumbnail hoặc ảnh UI đã co. | Ghi đúng tiêu chí/batch/resolution và ví dụ sát ngưỡng; không dùng khoảng 12–15 px tùy người. |
| Che khuất ≥20% | Chỉ dùng tỷ lệ khi có căn cứ xác định vùng nhìn thấy và ước lượng hình thể đủ rõ; sát ngưỡng hoặc thiếu căn cứ thì reviewer quyết định, không tự chấm bằng số đoán. | Ghi phương pháp/ ví dụ; không dùng câu mơ hồ làm gold đánh giá. |

Trạng thái R02/R03: đã review và có đề xuất cụ thể; chưa ghi Văn đã phê duyệt rubric mới. Owner dữ liệu vẫn Vũ. Sau khi Văn chốt, Vũ tạo guideline/questions/gold/protocol phiên bản mới và manifest SHA-256 **trước** phiên đo tiếp theo. Chưa có bộ mới thì chưa mở cohort đo hiệu quả mới.

## VAN-R05 — Kiểm đầu vào T29

PR #27 thêm validator riêng, có 13 ca kiểm. Chấp nhận giải pháp này cho bước kiểm trước phân tích: chặn thiếu/trùng ID, câu/giai đoạn sai, thời gian 0/âm/NaN/Infinity, điểm sai gold và trộn cohort; cohort human buộc có manifest khớp. Giữ invariant: lỗi đầu vào không xuất summary có thể dùng công bố.

`analyze_pilot.py` vẫn là bộ tổng hợp, **không tự thực thi validator**. Quy trình điều phối bắt buộc chạy validator thành công trước analyzer; không gọi riêng analyzer trên raw log chưa kiểm. Kiểm reuse đúng event/attempt vẫn cần đối chiếu API/DB, không suy ra từ cột tự khai. Manifest agent nhận sau QA không thay manifest khóa trước đo của cohort mới.

```bash
.venv/bin/python scripts/validate_pilot_input.py <raw.csv> --cohort agent-demo --manifest data/pilot/manifests/agent-qa-20261212.json
# Chỉ chạy bước tiếp nếu validator exit 0:
.venv/bin/python scripts/analyze_pilot.py <raw.csv>
```

## Phạm vi T23/T26/T29 và báo cáo cuối

**Tiếp nhận kết quả agent làm bằng chứng QA kỹ thuật**, gồm cấu trúc log, chấm đáp án, tìm qua API, kiểm reuse/dedupe/impacted tasks. Phụ lục báo cáo ghi rõ agent, API, dữ liệu tổng hợp, thời gian theo vòng và reuse kiểm riêng sau lượt trả lời.

Giữ nguyên mục tiêu người tham gia trong Sheet/protocol hiện hành. Không điền 3 agent thành 3 người dùng, không đưa số vòng vào cột giây/câu, không nhập 15 reuse bổ sung như reuse trong lúc giải câu hỏi. TC12 và phần pilot người dùng T23/T26/T29 tiếp tục chờ dữ liệu hoặc quyết định thay đổi phạm vi thật của Văn. Đợt này chưa thay tiêu chí đó và chưa tự chuyển task/TC sang Done.

## Bàn giao sau review

- Có thể tích hợp PR #27 về code kiểm đầu vào và tài liệu kỹ thuật; rubric đề xuất đang chờ không chặn merge công cụ validator.
- Vũ không phải chạy lại lượt QA agent cũ chỉ để lấy cùng số liệu; chỉ cần tái kiểm khi thay code/phát hiện sai lệch. Việc tiếp theo của Vũ là bộ phiên bản mới theo lựa chọn rubric cuối và pilot người dùng nếu giữ mục tiêu Sheet.
- Văn cần chốt phương án rubric phía trên và xem nghiệm thu nhóm. Tùng tiếp tục CVAT/T30/T32; Hòa/Minh tiếp tục kiểm chéo theo phân công.
