# Rà soát cuối phần Vũ, 13/12/2026

Phạm vi T06/T16, T11, TC08–TC10 và T23/T26/T29. Căn cứ product `2ed4af4`, nội dung PR #25 đã tích hợp và [nhận xét VAN-R01–R03/R05](VAN_CLOSEOUT_REVIEW.md#vấn-đề-cần-khép-trước-khóa-pilot). Người thực hiện kiểm kỹ thuật là Codex theo yêu cầu của Vũ.

## Dữ liệu và nguồn ảnh

- Seed dry-run kiểm **30 case, 30 ảnh, 0 lỗi**, 30 trạng thái chờ xác minh CVAT. Case ID và tệp ảnh khớp bộ seed. Trạng thái của 30 case trong bộ nguồn là `draft_for_review`.
- Đối chiếu metadata Wikimedia Commons cho **40/40 ảnh** gồm 30 seed và 10 ảnh bộ đề. Cả 40 có tác giả và giấy phép khớp [bảng nguồn](../data/SOURCES.md). Bảy ảnh seed khớp byte gốc. 23 ảnh seed và 10 ảnh bộ đề còn lại khớp nội dung theo đối chiếu ảnh thu nhỏ và tỷ lệ khung hình. Các tệp này khác byte nguồn. CSV ngoài Git có URL nguồn, license, credit, SHA-256 và loại đối chiếu từng ảnh.
- 10 mã câu ghép được với đúng 10 đáp án, ảnh đọc được và case tham chiếu có trong seed. Việc ảnh có nguồn đúng xác nhận provenance. Các mô tả và cách gán còn cần người phụ trách xác nhận ở các hàng dưới.

## VAN-R01 — Mapping kỹ năng vào bộ đề

Bộ đề hiện có giữ nguyên cho phép tái chấm kết quả QA. Mapping không khẳng định hai bộ tương đương độ khó.

| Baseline | Kỹ năng chính | Pilot gần nhất | Khác biệt cần giữ trong phân tích |
|---|---|---|---|
| BASE_01 | Loại hình người trên biển báo | PILOT_05 | Biểu tượng sơn và nhận diện xe thật thay cho biển đứng. |
| BASE_02 | Tách rider khỏi phương tiện và tách hai người | PILOT_01 | Có thêm cắt mép và quầng đèn. |
| BASE_03 | Nhận diện người nhòe và xe cắt mép | PILOT_01, tương đồng một phần | Có yếu tố cắt mép, còn motion blur khác glare. |
| BASE_04 | Cắt mép khung của một SUV | PILOT_01, tương đồng một phần | Baseline có một đối tượng chính, Pilot có quyết định riêng cho rider và quầng đèn. |
| BASE_05 | Vẽ phần nhìn thấy khi người bị che | PILOT_03, PILOT_04 | Một câu về cột mảnh chia hình xe, một câu về xe bị che nặng và không định được biên. |
| Chưa có cặp tương đương | Giỏ gắn cố định và ma-nơ-canh | PILOT_02 | Có hai quyết định trong một câu. Cần tách hoặc tạo cặp cùng kỹ năng nếu dùng để so hiệu quả. |

Đề nghị ghi thứ tự vòng cho từng người, phân đều AB/BA nếu có thể. Với hai bộ đề cố định như hiện tại, đổi thứ tự giảm ảnh hưởng học trước, còn khác biệt bộ đề theo điều kiện vẫn tồn tại. Để so hiệu quả, cần bộ câu/ảnh cân đối hoặc thiết kế luân phiên bộ tình huống theo điều kiện và ghi phân bổ trước khi đo. Lượt agent hiện tại gồm 2 AB và 1 BA. Câu PILOT_03 và PILOT_04 dùng hai góc của cùng một bãi đỗ theo metadata, cần kiểm lại tính độc lập của scene nếu dùng để đánh giá trên người.

## VAN-R02/R03 — Quyết định đề nghị reviewer chốt

| Mục | Hiện trạng | Đề xuất cho bản guideline kế tiếp |
|---|---|---|
| PILOT_02 và ADAS-007 | V04 phân loại xe máy. Gold và case dùng thêm quy tắc giỏ cố định. R04 chưa nêu ma-nơ-canh. | Bổ sung vào V04 rằng giỏ/thùng gắn cố định thuộc box xe. Đồ mang trên người thuộc box rider theo quy tắc nhóm. Bổ sung vào R04 rằng hình người in, biểu tượng và vật trưng bày giả người không gán pedestrian. Xác nhận đối tượng quanh xe kéo trên ảnh PILOT_02 bằng vùng chỉ định. |
| BASE_03 và PILOT_01 | Gold cần giải thích motion blur hoặc glare bên cạnh các quy tắc cắt mép. | Nêu rõ vẫn gán đối tượng nhòe nhẹ khi nhận dạng và thấy đủ ranh giới. Box ôm thân thật của xe và bỏ quầng đèn. Gắn điều khoản vào guideline trước khi khóa gold cho cohort mới. |
| ADAS-008 | Case hiện ghi truck cho bán tải thùng bạt. V01 ghi bán tải thuộc car. | Theo V01 dùng car khi nhận diện là bán tải. Thiết lập ngoại lệ truck bằng tiêu chí hình thể/cấu hình đã chốt theo batch. Tránh dùng riêng chiều cao mui bạt để đổi lớp. |
| ADAS-026 | Case gộp người ngồi và xe lăn vào pedestrian. R06 hiện nói về người đẩy. Ảnh tổng quan cho thấy người ngồi xe lăn, còn mô tả xe cắt mép cần xác định lại vùng. | Reviewer chọn cách vẽ nhất quán cho người dùng xe lăn và ghi rõ phạm vi box, bao phần người nhìn thấy hay cả phương tiện hỗ trợ. Chỉ giữ phần câu hỏi về xe nếu xác định được đối tượng trên ảnh gốc. |
| Ngưỡng kích thước và che khuất | Guideline ghi 12–15 px và 20% nhìn thấy. Chưa có ngưỡng theo batch và cách đo nhất quán. | Cố định một ngưỡng pixel cho batch, đo trên ảnh gốc. Ghi cách ước lượng phần diện tích đối tượng nhìn thấy, và chuyển reviewer khi ở sát ngưỡng hoặc ranh giới mơ hồ. |

Các điểm này là đề xuất đã rà, đang chờ Văn chấp thuận làm thay đổi rubric. Giữ nguyên guideline và gold dùng cho lượt QA đã chạy. Khóa lại phiên bản đề, gold và protocol trước lần đo mới nếu nhóm áp dụng thay đổi.

## TC08–TC10 và T23/T26/T29

- Đã chạy lại nhóm test reuse, task ảnh hưởng, metrics, dashboard, form attempt và rehearsal trên code `2ed4af4`. **41 test đạt**. Dữ liệu test nằm trên SQLite riêng.
- Hồ sơ agent đã tái đối chiếu đủ 30 câu, **15/15 đúng ở mỗi điều kiện**, thời gian theo 6 vòng. 15 event reuse là bước QA riêng sau vòng trả lời. Cả 15 retry khử trùng. API ghi 5 revision, mỗi revision có 3 task ảnh hưởng. Báo cáo agent lưu ngoài Git.
- Với lượt người tham gia, trạng thái **chưa có raw log xác nhận**. T23 có runbook và diễn tập QA bằng agent. Số mục T26/T29 theo protocol người tham gia chờ dữ liệu của cohort tương ứng hoặc quyết định của Văn về phạm vi đánh giá.
- T29 thêm bộ kiểm đầu vào độc lập cho VAN-R05. Kiểm mã người/câu, ID lượt, trùng theo người/câu, số giây dương, đáp án, giai đoạn, khóa SHA-256 và dữ liệu reuse theo cohort. Kiểm cấu trúc reuse cần đối chiếu API khi nghiệm thu.

```bash
.venv/bin/python scripts/validate_pilot_input.py <raw-log.csv> --cohort agent-demo
.venv/bin/python scripts/validate_pilot_input.py <raw-log.csv> --cohort human --manifest <manifest-da-khoa.json>
.venv/bin/python scripts/analyze_pilot.py <raw-log.csv>
```

Mỗi dòng có một mã lượt và một mã câu thuộc giai đoạn. Cohort người dùng mã ẩn danh P01 trở lên. Dòng bỏ dở ghi lý do và để trống đáp án, điểm, thời gian, reuse. Manifest có khóa `hashes` với SHA-256 của `questions`, `gold` và `protocol`, do nhóm xác nhận trước buổi đo. Đối chiếu số reuse đã khai với event thật trước khi công bố. Khi gặp lỗi kiểm đầu vào, script trả lỗi để người điều phối sửa bản phân tích dựa trên log gốc.

## Văn review

Xác nhận các quy tắc còn mở, cách dùng bộ đề và phạm vi T26/T29. Đối chiếu log kỹ thuật với SHA và môi trường dùng cho nghiệm thu. Hồ sơ ngoài Git bao gồm raw CSV/JSON, báo cáo tóm tắt, checklist nguồn ảnh và log kiểm.
