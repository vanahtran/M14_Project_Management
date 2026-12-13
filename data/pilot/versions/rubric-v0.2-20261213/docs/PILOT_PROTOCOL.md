# Phạm vi áp dụng bundle v0.2

Bộ này được chốt cho huấn luyện/diễn tập QA theo rubric m14-rubric-v0.2-20261213, không phải bằng chứng bộ đề tương đương. PILOT_03/04 cùng scene_group. Không dùng so sánh giữa hai tập hiện tại để suy ra hiệu quả app.

Nếu đo trên người dùng: phải có 3–5 người tham gia thật, thông tin đồng thuận giữ riêng, ma trận kỹ năng/số quyết định cân đối, phân bổ bộ/điều kiện/AB–BA khóa trước đo, và mỗi câu có thời gian nguyên dương. Chưa đủ các điều kiện thì không đánh dấu pilot chính thức hoàn thành. Agent QA có cohort riêng, không nhập vào tab Pilot người dùng.

# Quy Trình Đánh Giá Baseline & Pilot (M14 — T11)

> **Phiên bản:** v0.2 (Rubric QA và điều kiện đo người dùng)  
> **Mục tiêu:** Đo lường khách quan hiệu quả của **M14 Guideline Decision Log App** so với cách làm truyền thống (không có app) về **tốc độ xử lý ca khó**, **độ chính xác/nhất quán**, và **tỷ lệ tái sử dụng quyết định (Reuse)**.

---

## 1. Thiết kế thử nghiệm (Baseline vs. Pilot)

| Tiêu chí | Giai đoạn 1: Baseline (Không có App) | Giai đoạn 2: Pilot (Có M14 App) |
|---|---|---|
| **Công cụ hỗ trợ** | Chỉ dùng tài liệu `GUIDELINE.md` tĩnh (hoặc PDF thô). | Dùng Web App M14 (tìm kiếm case, xem quyết định + ảnh minh họa, ghi nhận reuse). |
| **Bộ câu hỏi** | Tập đề A (`Q_BASE_01`–`Q_BASE_05`, scene độc lập). | Tập đề B (`Q_PILOT_01`–`Q_PILOT_05`, khác ảnh; độ khó chưa được xác minh trong bundle QA này). |
| **Đối tượng tham gia** | 3–5 người ngoài nhóm (hoặc annotator mới), chia chéo thứ tự nếu cần để tránh học thuộc. | Cùng nhóm người tham gia (dùng mã ẩn danh `P01`, `P02`...). |

> **Nguyên tắc vàng:** Tuyệt đối **không chia sẻ đáp án khóa (`gold_answers.json`)** qua màn hình người tham gia và **không sửa đổi gold answer** theo kết quả làm bài của người thử nghiệm.

---

## 2. Các chỉ số đo lường (Metrics)

1. **Thời gian xử lý trung bình (giây / câu hỏi):**
   - Bấm giờ từ lúc người tham gia đọc xong tình huống trên ảnh đến khi chốt câu trả lời cuối cùng.
   - Ghi nhận bằng số nguyên dương (giây) vào cột `Thời gian (giây)` trên tab `Pilot`.
2. **Tỷ lệ đáp án đúng (Accuracy):**
   - So sánh câu trả lời với `gold_answers.json`: **Đúng = `1`**, **Sai = `0`**.
   - Nếu lượt chưa chấm thì **để trống** (không điền `0` giả). Điểm `0` thực tế vẫn là dữ liệu hợp lệ.
3. **Lượt tái sử dụng hợp lệ (Valid Reuse Count — chỉ áp dụng ở Pilot):**
   - Chỉ tính `Có reuse = Yes` khi người tham gia thực sự tìm thấy và áp dụng một `decision_revision` có sẵn trên M14 cho `task_id` đang làm.
   - **Chống ghi trùng:** Cùng một bộ `(Mã người, Task áp dụng, Decision revision)` chỉ được tính **1 lượt reuse hợp lệ**.

---

## 3. Quy trình thực hiện mỗi lượt test

1. **Chuẩn bị:**
   - Gán cho người tham gia một mã ẩn danh (`P01`–`P05`), tuyệt đối không đưa họ tên thật/email vào repo `main`.
   - Kiểm tra đồng hồ bấm giờ và mở sẵn giao diện M14 (với lượt Pilot) hoặc file Guideline tĩnh (với lượt Baseline).
2. **Thực hiện:**
   - Đưa từng câu hỏi trong `data/pilot/questions.json` (kèm ảnh minh họa).
   - Bắt đầu bấm giờ; nếu là lượt Pilot, người tham gia tự tìm kiếm quyết định trên M14 App và bấm ghi nhận reuse (nếu dùng lại quyết định cũ).
   - Dừng bấm giờ khi người tham gia chốt phương án gán nhãn.
3. **Ghi log & Xử lý ngoại lệ:**
   - Ghi ngay vào raw log: `ID lượt`, `Giai đoạn`, `Mã người`, `Mã câu hỏi`, `Thời gian (giây)`, `Câu trả lời`, `Decision revision` (nếu có), `Task áp dụng`.
   - **Nếu thiếu lượt / bỏ dở giữa chừng:** Ghi rõ lý do ở cột `Lỗi / câu hỏi thêm`, không điền số ước lượng; loại khỏi mẫu số trung bình hoặc báo cáo rõ số lượt hợp lệ trên tổng số lượt dự kiến (`N_valid / N_total`).

---

## 4. Lưu trữ & Bảo mật dữ liệu
- **Trong repo `main`:** Chỉ lưu `docs/PILOT_PROTOCOL.md`, `docs/PILOT_RUNBOOK.md`, `data/pilot/questions.json`, `scripts/analyze_pilot.py`.
- **Ngoài repo `main` (hoặc `work/` không commit):** Raw log có thông tin định danh người tham gia và file `gold_answers.json` khi đang chạy thử nghiệm.
