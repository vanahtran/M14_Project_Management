# Sổ Tay Vận Hành Pilot & Diễn Tập Beta (M14 — T23 & T26)

> **Phụ trách:** Tạ Xuân Anh Vũ  
> **Mục đích:** Hướng dẫn từng bước để tổ chức diễn tập Beta (`T23`) và chạy Pilot chính thức (`T26`) một cách nhất quán, không làm lộ đáp án khóa và thu thập được raw log sạch.

---

## 1. Checklist chuẩn bị trước buổi chạy (Trước 24h)

- [ ] **Kiểm tra hệ thống:**
  - *Với Rehearsal Beta (`T23`):* Web app chạy được luồng Tạo → Tìm kiếm → Duyệt → Version → Export (chưa bắt buộc `T20` reuse API, có thể ghi log thủ công).
  - *Với Pilot chính thức (`T26`):* Đã có `T20` (API ghi nhận reuse & metrics) và `T22`/`T24` đã chốt phạm vi.
- [ ] **Kiểm tra dữ liệu:**
  - Đã seed đủ bộ case mẫu (`T06`/`T16`) lên hệ thống.
  - Chuẩn bị sẵn `data/pilot/questions.json` (tập đề Baseline & Pilot).
  - File `gold_answers.json` được khóa riêng trên máy điều phối, **tuyệt đối không mở trên màn hình chia sẻ**.
- [ ] **Mã hóa người tham gia:**
  - Gán mã ẩn danh `P01`, `P02`, `P03`... Danh sách đối chiếu tên thật lưu ở file riêng ngoài repo `main`.

---

## 2. Kịch bản điều phối một phiên test (Khoảng 20–25 phút / người)

### Bước 1: Giới thiệu & Khởi động (3 phút)
1. Giải thích ngắn gọn bối cảnh gán nhãn ADAS 2D (người & phương tiện).
2. Nhắc người tham gia: *Đo tốc độ và độ đúng của quy trình, không phải chấm điểm cá nhân; cứ thao tác tự nhiên như khi làm việc thật.*
3. Nếu là lượt **Baseline**: chỉ đưa file `GUIDELINE.md` (hoặc PDF) tĩnh.
4. Nếu là lượt **Pilot**: hướng dẫn nhanh 1 phút cách tìm kiếm theo từ khóa/tag và bấm ghi nhận reuse trên M14 App.

### Bước 2: Chạy lượt Baseline — 5 câu hỏi (`Q_BASE_01`–`Q_BASE_05`)
1. Gửi từng câu hỏi kèm ảnh minh họa.
2. Bắt đầu bấm giờ ngay khi người tham gia đọc xong đề bài.
3. Dừng bấm giờ khi người tham gia chốt đáp án cuối cùng (`A/B/C`).
4. Ghi ngay vào raw log: `ID lượt`, `Baseline`, `Mã người`, `Mã câu hỏi`, `Thời gian (giây)`, `Câu trả lời`.

### Bước 3: Chạy lượt Pilot — 5 câu hỏi (`Q_PILOT_01`–`Q_PILOT_05`)
1. Mở M14 App cho người tham gia tự thao tác.
2. Đưa từng câu hỏi; bấm giờ từ lúc đọc xong đề đến khi người tham gia tìm được quyết định trên M14 (hoặc tạo mới nếu chưa thấy) và chốt đáp án.
3. Ghi nhận thêm `Decision revision` đã dùng, `Task áp dụng`, và kiểm tra log reuse trên API (nếu chạy `T26`).

### Bước 4: Phỏng vấn nhanh & Ghi nhận lỗi thao tác (3 phút)
- Hỏi 2 câu ngắn:
  1. *Chỗ nào trên giao diện làm bạn mất thời gian tìm nhất?*
  2. *Thông tin quyết định trên app đã đủ rõ để áp dụng ngay chưa?*
- Ghi lại mọi lỗi UI/UX hoặc câu hỏi phát sinh vào cột `Lỗi / câu hỏi thêm` (và tạo GitHub Issue nếu cần sửa ở `T27`/`T28`).

---

## 3. Quy tắc xử lý sự cố trong buổi chạy

| Tình huống | Cách xử lý chuẩn |
|---|---|
| **Người tham gia bỏ dở giữa chừng** | Giữ nguyên các lượt đã hoàn thành; lượt bỏ dở ghi chú `"Bỏ dở / thiếu lượt"` ở cột `Lỗi`, **không điền số ước lượng**. |
| **App bị lỗi / treo khi đang bấm giờ** | Tạm dừng đồng hồ, ghi nhận lỗi thành issue cho `T27`/`T28`; nếu không khôi phục kịp, đánh dấu lượt không hợp lệ. |
| **Người tham gia hỏi gợi ý đáp án** | Không gợi ý đúng/sai; nhắc họ tự tra cứu trong `GUIDELINE.md` (Baseline) hoặc tìm trên M14 App (Pilot). |
| **Nghi ngờ trùng lượt reuse** | Vẫn giữ raw log gốc; script `scripts/analyze_pilot.py` và công thức tab `Pilot` sẽ tự động loại các lượt trùng `(Mã người, Task áp dụng, Decision revision)`. |

---

## 4. Sau buổi chạy
1. Lưu raw log gốc vào nơi lưu riêng ngoài repo `main` (hoặc `work/` không commit).
2. Chấm điểm `1` / `0` đối chiếu với `gold_answers.json` (chưa chấm thì để trống).
3. Chạy `python scripts/analyze_pilot.py <duong-dan-log>` để tổng hợp số liệu và kiểm tra giới hạn mẫu (`T29`).
