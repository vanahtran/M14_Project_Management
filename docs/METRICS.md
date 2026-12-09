# Định Nghĩa Chỉ Số & Truy Vết Mẫu Số (T20 / T21)

Tài liệu này mô tả chính xác công thức và mẫu số cho endpoint `GET /api/metrics` (`T20`) và màn hình Dashboard (`T21`).

## 1. Quy tắc chung
- **Không tự tạo số liệu giả:** Khi mẫu số bằng `0`, API trả `null` và giao diện hiển thị **`Chưa đo`**.
- **Cửa sổ thời gian:** `[from, to)` theo chuẩn UTC.
- **Tách biệt cohort (`data_kind`):** Không gộp chung `demo`, `operational` và `pilot`.

## 2. Chỉ số vận hành (`data_kind=operational` hoặc `demo`)
- `case_count`: Tổng số `edge_cases` trong project có `created_at` thuộc `[from, to)` và khớp `data_kind`.
- `pending_count`: Số case trong cohort chưa có `first_usable_at` (loại trừ `rejected`).
- `first_decision_count`: Số case trong cohort đã có `first_decided_at` (mẫu số của `mean_decision_seconds` và `median_decision_seconds`).
- `usable_count`: Số case trong cohort đã có `first_usable_at` (mẫu số của `mean_answer_seconds` và `median_answer_seconds`).

## 3. Chỉ số đánh giá Pilot (`data_kind=pilot`, bắt buộc `protocol_version`)
- Lọc `answer_attempts` theo `project_id`, `data_kind='pilot'`, `protocol_version`, và `started_at` trong `[from, to)`.
- Chia theo `phase` (`baseline` và `pilot`):
  - `n_total`: Tổng lượt ghi nhận.
  - `n_completed`: Lượt có `outcome='completed'`.
  - `n_valid`: Lượt có `is_valid=true`.
  - `n_timed`: Lượt hợp lệ, hoàn thành và có `elapsed_seconds` (mẫu số của `mean_seconds` và `median_seconds`).
  - `n_graded`: Lượt trong `n_timed` đã chấm `is_correct IS NOT NULL` (mẫu số của `accuracy = n_correct / n_graded`).
  - `time_reduction_ratio`: `1 - (pilot.mean_seconds / baseline.mean_seconds)` khi cả hai đều có mẫu và `baseline.mean_seconds > 0`; ngược lại là `null`.
- Không cho phép trộn nhiều `method` khác nhau trong cùng tập `baseline` hợp lệ của một `protocol_version` (trả `422`).

## 4. Chỉ số Reuse (`reuse`)
- **Chống ghi trùng:** Bảng `reuse_events` có ràng buộc `UNIQUE(user_id, target_task_key, revision_id)`.
- `event_count`: Tổng lượt reuse hợp lệ (đối với `pilot`, chỉ đếm các event gắn với `attempt` hợp lệ và đã hoàn thành).
- `distinct_source_case_count`: Số `case_id` nguồn khác nhau được tái sử dụng.
- `distinct_target_task_count`: Số `target_task_key` đích khác nhau đã áp dụng.
