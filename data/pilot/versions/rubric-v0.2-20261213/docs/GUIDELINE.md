# Guideline Gán Nhãn 2D Bounding Box — Người & Phương Tiện (ADAS)

> **Phiên bản:** v0.2 (Rubric dự án, 13/12/2026)  
> **Phạm vi MVP:** Bounding box 2D cho **Người (Pedestrian / Rider)** và **Phương tiện (Car, Truck, Bus, Motorcycle, Bicycle)** trong ảnh đường phố.

---

## 1. Quy tắc chung về Bounding Box 2D

1. **Khung bao khít (Tight Box):** Vẽ bounding box ôm sát phần nhìn thấy được của đối tượng, không chừa khoảng trống thừa quá 2–3 pixel.
2. **Phần bị che khuất (Occlusion):**
   - Nếu đối tượng bị che khuất một phần nhưng **vẫn nhận diện rõ** và phần nhìn thấy ≥ 20% kích thước ước lượng: **Vẽ box bao phần nhìn thấy** (không đoán/kéo dài box qua vùng bị vật cản che kín trừ khi có quy tắc riêng).
   - Nếu đối tượng bị che khuất > 80% (chỉ thấy một mảnh nhỏ không xác định được ranh giới): **Không vẽ** hoặc gắn cờ `ignore` theo quy tắc từng batch.
3. **Cắt mép ảnh (Truncation):**
   - Đối tượng bị cắt bởi mép khung hình nhưng phần nằm trong ảnh vẫn nhận diện rõ là người/xe: **Vẫn vẽ box** sát tới đúng mép ảnh.
4. **Kích thước tối thiểu (Small / Distant Objects):**
   - Chỉ gán nhãn các đối tượng có chiều cao hoặc chiều rộng ≥ **15 pixel** trên ảnh gốc: `max(width, height) >= 15`, không đo trên thumbnail và mắt thường phân biệt được loại đối tượng. Vật thể quá nhỏ/nhòe ở rất xa không thể xác định được là người hay cột mốc → **Không vẽ**.

---

## 2. Quy tắc cho nhóm Người (Person / Pedestrian / Rider)

| Tình huống | Quy tắc chuẩn | Căn cứ / Ghi chú |
|---|---|---|
| **R01 — Người đi bộ thông thường** | Vẽ 1 box `pedestrian` bao toàn thân (gồm cả ba lô/túi xách đang đeo sát người). | Không tính bóng đổ dưới mặt đường vào box. |
| **R02 — Người ngồi trên xe máy / xe đạp** | Tách làm **2 box riêng**: 1 box `rider` (người lái/ngồi sau) và 1 box `motorcycle`/`bicycle` (chiếc xe). | Nếu nhiều người ngồi sát nhau trên cùng 1 xe máy, vẽ từng box `rider` riêng nếu tách biệt được đầu/thân. |
| **R03 — Người trong ô tô / xe buýt** | **Không vẽ** `pedestrian` cho hành khách/tài xế ngồi bên trong khoang xe có kính chắn. | Xe ô tô chỉ vẽ 1 box `car`/`bus` bao cả xe. |
| **R04 — Hình người trên biển quảng cáo / thân xe buýt / màn hình** | **Không vẽ** `pedestrian`. | Đây là hình ảnh 2D giả, không phải người thật tham gia giao thông (tránh False Positive cho Robotaxi). |
| **R05 — Người phản chiếu qua gương / kính cửa hàng** | **Không vẽ** `pedestrian` đối với ảnh phản chiếu. | Chỉ gán nhãn đối tượng thực ngoài không gian đường phố. |
| **R06 — Người đẩy xe đẩy / xe nôi / xe lăn** | Vẽ box `pedestrian` cho người đẩy; nếu có em bé ngồi trên xe nôi tách biệt rõ thì vẽ thêm box `pedestrian` (hoặc theo tag nhóm quy định). | Xe đẩy/xe lăn không tính là phương tiện cơ giới. |

---

## 3. Quy tắc cho nhóm Phương tiện (Vehicles)

| Tình huống | Quy tắc chuẩn | Căn cứ / Ghi chú |
|---|---|---|
| **V01 — Ô tô con / SUV / Bán tải** | Gán nhãn `car`. | Bao gồm cả gương chiếu hậu nhô ra nếu nhìn rõ. |
| **V02 — Xe tải / Xe ben / Container** | Gán nhãn `truck`. | Nếu xe đầu kéo + rơ-moóc gắn liền nhau, vẽ **1 box `truck` chung** cho cả tổ hợp. |
| **V03 — Xe buýt / Xe khách cỡ lớn** | Gán nhãn `bus`. | Không gán nhãn hình người in trên thân xe buýt. |
| **V04 — Xe máy / Xe tay ga / Xe máy điện** | Gán nhãn `motorcycle`. | Phân biệt với `bicycle` dựa vào cấu trúc động cơ/khung xe/biển số. |
| **V05 — Xe đạp / Xe đạp điện có bàn đạp** | Gán nhãn `bicycle`. | Kể cả xe đạp đang dựng trên vỉa hè không có người lái. |
| **V06 — Hàng xe đỗ xa / dính chùm (Crowd / Parked Row)** | Nếu tách được từng xe riêng lẻ thì vẽ từng box; nếu quá dày đặc ở xa không tách được ranh giới từng xe thì không đoán bừa từng chiếc nhỏ lẻ. | Ưu tiên độ chính xác ranh giới ở cự ly gần và trung bình. |

---

## 4. Quy tắc tạo Case hỏi trên M14 App

Khi gặp tình huống không chắc chắn trên CVAT:
1. **Tìm kiếm trước** trên M14 theo `tag` (ví dụ: `occlusion`, `reflection`, `rider`, `truncation`, `night`).
2. Nếu chưa có quyết định, tạo Case mới kèm:
   - Ảnh chụp rõ vùng tình huống khó (không chứa thông tin cá nhân nhạy cảm).
   - Link CVAT trỏ đúng `job_id` và `frame_id`.
   - Câu hỏi cụ thể (ví dụ: *"Người đi bộ bị cột đèn che 60% thân giữa có tách 2 box hay vẽ 1 box?"*).
3. Chỉ **Reviewer** mới có quyền chốt quyết định và gắn mã quy tắc (`R01`–`R06`, `V01`–`V06` hoặc bổ sung quy tắc mới).


## 5. Điều khoản batch v0.2 — 13/12/2026

Quyết định triển khai do Codex thực hiện theo ủy quyền Văn trong chat yêu cầu hoàn thành toàn bộ. Đây là rubric nội bộ M14, không tuyên bố chuẩn ngành ADAS. Các release/QA cũ giữ nguyên phiên bản.

- **R02/V04 — Cargo:** giỏ/thùng gắn cố định thuộc box xe; túi/đồ đeo sát người thuộc box người/rider. Nếu không xác định được điểm gắn từ ảnh, chuyển reviewer, không đoán từ màu hoặc khoảng cách.
- **R04 — Giả người:** không gán pedestrian cho hình in, biểu tượng hoặc ma-nơ-canh/vật trưng bày giả người. Người thật đứng cạnh vẫn được gán riêng. Vùng cần nhìn ở PILOT_02 là nhóm thân trưng bày quần áo trên xe kéo giữa ảnh, không phải mọi người quanh xe.
- **Blur/glare:** đối tượng nhòe nhẹ vẫn gán khi nhận dạng lớp và xác định ranh giới được. Ôm thân vật thể nhìn thấy, không bao quầng sáng đèn hoặc bóng đổ. Ranh giới mơ hồ chuyển reviewer/ignore theo batch.
- **V01 — Bán tải:** gán car cho bán tải đã nhận diện; mui/thùng bạt cao không tự tạo ngoại lệ truck. Batch khác muốn ngoại lệ phải định nghĩa trước và không áp ngược về bản cũ.
- **R06 — Xe lăn:** người ngồi xe lăn dùng pedestrian, box ôm phần người nhìn thấy. Không gộp phương tiện hỗ trợ vào box người, không gán xe lăn thành xe cơ giới. Người đẩy có box riêng nếu nhìn rõ.
- **Small object:** `max(width, height) >= 15 px` trên ảnh gốc và phải nhận dạng được lớp. Người gán ghi độ phân giải gốc; trường hợp sát ngưỡng chuyển reviewer.
- **Occlusion:** tỷ lệ 20% chỉ dùng khi có căn cứ ước lượng hình thể đủ rõ. Không có căn cứ hoặc ở sát ngưỡng thì chuyển reviewer; không biến số ước lượng tùy ý thành gold. Không áp tỷ lệ này cho phần ngoài khung hình mà không có căn cứ.

Câu phụ đuôi xe ADAS-026 đã bỏ trong seed phiên bản này. Gold chữ cái của bộ đề giữ nguyên vì các điều khoản mới làm rõ lựa chọn đang có; đây là bộ QA, chưa xác minh tương đương độ khó hoặc độc lập scene để đo hiệu quả người dùng.
