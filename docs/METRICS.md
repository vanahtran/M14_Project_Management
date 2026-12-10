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
- Retry cùng payload, kể cả hai request đồng thời, trả cùng `id`/`created_at`: lượt tạo `201`, lượt trùng `200` và `deduplicated=true`; chỉ một event và một audit. Cùng khóa nhưng metadata khác trả `409 DUPLICATE_CONFLICT`, không ghi đè.
- Pilot phải nối attempt `data_kind=pilot`, cùng project, `phase=pilot`, `method=app`, và `attempt.participant_code` khớp `User.participant_code` không rỗng của session. `recorded_by` là người ghi log, có thể là reviewer ghi hộ; không dùng trường này để suy ra participant.
- Attempt demo bị từ chối `422`, không nâng thành pilot. Attempt pilot thật vẫn được dùng case mẫu đã duyệt/phát hành; loại dữ liệu case nguồn giữ nguyên.
- `target_cvat_url` khi có phải qua validator CVAT dùng allowlist trong Settings; danh sách rỗng từ chối mọi URL. Lỗi trả `422`, không lưu event/audit và không phản hồi credentials trong URL.
- Tạo mới chỉ dùng release published hiện hành, kiểm lại con trỏ sau khi lấy khóa ghi SQLite; event/audit cùng transaction. Retry đúng event cũ vẫn thành công sau khi có release mới; tạo lượt mới trên release cũ trả `409 RELEASE_NOT_CURRENT`.
- `event_count`: Tổng lượt reuse hợp lệ (đối với `pilot`, chỉ đếm các event gắn với `attempt` hợp lệ và đã hoàn thành).
- `distinct_source_case_count`: Số `case_id` nguồn khác nhau được tái sử dụng.
- `distinct_target_task_count`: Số `target_task_key` đích khác nhau đã áp dụng.

Xem [bàn giao tích hợp PR #15](T20_INTEGRATION_HANDOFF.md) và test hồi quy để kiểm tra các quy tắc này trên auth/review/export thật.
