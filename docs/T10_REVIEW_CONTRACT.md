# T10 — Hợp đồng lõi review (chuẩn bị trước T09)

- **Task:** T10 — Xây reviewer flow ban đầu. **Owner:** Nguyễn Thế Tùng. **Reviewer:** Đinh Hữu Minh.
- **Trạng thái:** **Pre-work, chưa phải T10 Done.** T09 chưa có `models.py`, `db.py`, `auth.py` và app FastAPI trong `product`, nên route/transaction/audit chưa thể ghép.
- **Đã làm trước:** state machine thuần trong `src/backend/services/review_service.py`, 24 test trong `tests/test_reviews.py`, hợp đồng này.
- **Chưa làm:** adapter DB/session/auth thật, audit thực tế, API ghép T09 và evidence TC04/TC05. Router factory review/history/resubmit và bộ điều phối transaction thử với adapter mẫu đã có; xem [bàn giao adapter](TUNG_ADAPTER_HANDOFF.md).
- **Ranh giới:** không sửa `models.py`, `db.py`, `auth.py` của Minh. Không thay hợp đồng trong [API.md](API.md) mục 5; tài liệu này chỉ mô tả cách triển khai hợp đồng đó.

## 1. Vì sao làm trước được

T05 đã chốt ba action, trạng thái và điều kiện approve. Phần dễ sai nhất là thứ tự kiểm tra, chuyển trạng thái, revision và mã lỗi — có thể test độc lập với database. Làm trước phần này giúp:

- Minh biết chính xác service cần model/auth/transaction gì để T09 không phải sửa lại.
- Hòa biết response và mã lỗi để dựng UI review.
- T12 có sẵn luồng review để chạy smoke test khi backend lên.

## 2. File và phạm vi

| File | Vai trò |
|---|---|
| `src/backend/services/review_service.py` | State machine thuần; không import FastAPI/SQLAlchemy, không đọc DB/network |
| `tests/test_reviews.py` | 24 test cho quyền, version, trạng thái, revision, validation |
| `src/backend/__init__.py`, `src/backend/services/__init__.py` | Đánh dấu package Python |
| `src/backend/routes/reviews.py` | Router factory — chờ T09 cung cấp app/dependency/transaction |

Service không tự ghi DB. Nó trả `ReviewPlan`; route T10 chịu trách nhiệm ghi event/revision/case/audit trong một transaction.

## 3. Interface

### 3.1. Input

```python
plan = plan_review(case, actor, request, latest_revision=None)
```

| Kiểu | Trường | Ghi chú |
|---|---|---|
| `Actor` | `id`, `role` | Lấy từ session đã xác thực; không lấy từ body/header |
| `CaseState` | `id`, `status`, `row_version`, `created_by`, `attachment_count`, `has_real_cvat_link` | Route nạp từ DB + đếm ảnh |
| `DecisionRevisionRef` | `id`, `revision_no` | Revision mới nhất; `None` nếu chưa có |
| `ReviewRequest` | `expected_version`, `action`, `reason`, `decision_text`, `guideline_ref`, `supersedes_revision_id`, `change_reason` | Field approve có thể `None` với action khác |

`has_real_cvat_link` do route tính bằng validator CVAT phía server, dùng cùng allowlist `CVAT_ALLOWED_HOSTS` với T07. Placeholder `TBD_PENDING_T07_...`, URL sai host hoặc thiếu frame phải là `False`. Service không tự parse URL để tránh hai bộ luật lệch nhau. Bản Python dùng chung đã có tại `src/backend/services/cvat_url.py` (parity với helper JS T07).

### 3.2. Output

`ReviewPlan` gồm:

| Trường | Ý nghĩa |
|---|---|
| `case_id`, `action` | Case và action đã kiểm |
| `from_status`, `to_status` | Chuyển trạng thái để route ghi |
| `next_row_version` | `case.row_version + 1` |
| `review_event` | Draft để insert `review_events`, gồm actor/action/reason/from/to |
| `decision_revision` | Draft revision hoặc `None` |
| `change_reason` | Chỉ có khi approve cập nhật; route ghi vào audit, không sửa rationale cũ |
| `first_decision` | `True` chỉ ở approve lần đầu; route set `first_decided_at` |

Route tự cấp `id`, `created_at`, `approved_at` và build `case_snapshot` khi insert revision.

## 4. State machine

| Action | Từ trạng thái | Sang | Revision | Điều kiện bắt buộc |
|---|---|---|---|---|
| `request_info` | `open` | `needs_info` | Không | `reason`; không có decision field |
| `reject` | `open`, `needs_info` | `rejected` | Không | `reason`; không có decision field |
| `approve` lần đầu | `open` | `resolved` | `r1` | `reason`, `decision_text`, `guideline_ref`, ≥1 ảnh, CVAT thật; `supersedes_revision_id` và `change_reason` phải null |
| `approve` cập nhật | `resolved` | `resolved` | `rN` | `reason`, `decision_text`, `guideline_ref`, `supersedes_revision_id` đúng revision mới nhất, `change_reason` |

Các chuyển trạng thái khác trả `INVALID_STATE` (409). Approve lần đầu từ `needs_info` không hợp lệ: chủ case phải `resubmit` về `open` trước.

## 5. Mã lỗi và HTTP

| Mã | HTTP | Khi nào | UI nên làm |
|---|---:|---|---|
| `FORBIDDEN` | 403 | Không phải reviewer, hoặc reviewer là người tạo case | Ẩn nút review; báo thiếu quyền |
| `VERSION_CONFLICT` | 409 | `expected_version` cũ | Tải lại case/history rồi thử lại |
| `INVALID_STATE` | 409 | Action không hợp với trạng thái hiện tại | Tải lại; cập nhật nút theo `permissions` |
| `REVISION_CONFLICT` | 409 | `supersedes_revision_id` thiếu/sai revision mới nhất | Tải lại history; chọn đúng revision |
| `VALIDATION_ERROR` | 422 | Thiếu reason, decision_text, guideline_ref, change_reason; action/version sai kiểu; gửi decision field với request_info/reject | Hiển thị lỗi từng trường |
| `NOT_READY` | 422 | Approve lần đầu thiếu ảnh hoặc CVAT thật | Chỉ rõ ảnh/link cần bổ sung |

Route có thể trả thêm `details` nếu muốn, nhưng phải giữ `code` ổn định. Không đổi lỗi thành 200.

## 6. Transaction route T10 (khi T09 lên)

1. Lấy actor từ `get_current_user`; chặn sớm bằng `require_reviewer` nếu có. Không dùng `X-Role`.
2. Nạp case, đếm attachment, lấy revision mới nhất; tính `has_real_cvat_link`.
3. Gọi `plan_review(...)`; lỗi `ReviewError` map thẳng HTTP/status.
4. Trong một transaction:
   - `UPDATE edge_cases SET status=?, row_version=row_version+1, first_decided_at=COALESCE(first_decided_at, ?) WHERE id=? AND row_version=?`; nếu 0 dòng thì rollback và trả `VERSION_CONFLICT`.
   - Insert `review_events` với `created_at` do server cấp.
   - Nếu có `decision_revision`: insert `decision_revisions` với `revision_no`, `rationale=reason`, `approved_by=actor.id`, `approved_at=event.created_at`, `supersedes_revision_id`, `case_snapshot`. Revision là INSERT-only.
   - Nếu là approve cập nhật: ghi `change_reason` vào audit payload; không UPDATE revision cũ.
   - Commit.
5. Trả 201 với `case_id`, `case_status`, `row_version`, `review`, `decision_revision` (`null` với request_info/reject).

`first_decided_at` chỉ set ở approve lần đầu; `first_usable_at` để T17 publish. `revision_no` unique theo case; nếu insert đụng unique do tranh chấp, rollback và trả 409.

## 7. Minh cần cung cấp ở T09

- [ ] `get_current_user`, `require_reviewer`; identity/role lấy từ session.
- [ ] Model `edge_cases`, `attachments`, `review_events`, `decision_revisions`, `audit` đủ trường theo [DATA_MODEL](DATA_MODEL.md).
- [ ] Helper transaction/conditional update theo `row_version`.
- [ ] Query revision mới nhất và đếm attachment.
- [ ] Validator CVAT phía server dùng `CVAT_ALLOWED_HOSTS` (T07).
- [ ] Chỗ đăng ký router review và fixture DB cho test API.
- [ ] Xác nhận `case_snapshot` do T10 build từ model hiện tại trước khi insert revision.

## 8. Hòa cần ghép ở UI

- Dùng `permissions` từ server để hiện/ẩn action; không suy từ role lưu ở client.
- `request_info`/`reject`: gửi `expected_version`, `action`, `reason`; không gửi decision field.
- `approve` lần đầu: gửi `decision_text`, `guideline_ref`; `supersedes_revision_id` và `change_reason` để null.
- Approve cập nhật: gửi đúng `supersedes_revision_id` của revision mới nhất và `change_reason`.
- 409: tải lại case/history, không tự retry mù.
- 422: hiển thị lỗi cạnh trường; `NOT_READY` báo rõ thiếu ảnh/CVAT.
- Response `decision_revision=null` với request_info/reject; không render như đã duyệt.
- `resolved` có thể chưa publish; hiển thị nhãn “chưa phát hành” theo T17.

## 9. Test

```bash
python -m unittest discover -s tests -p "test_reviews.py" -v
```

24 test hiện có:

- Approve lần đầu tạo r1, trạng thái `resolved`, version tăng, `first_decision`.
- Approve thiếu ảnh/CVAT thật, sai role, creator tự duyệt, version cũ.
- `request_info` chỉ từ `open`; `reject` từ `open`/`needs_info`; cấm decision field.
- Approve cập nhật tạo rN, đúng `supersedes`, bắt buộc `change_reason`.
- Cấm approve từ `needs_info`/`rejected`, cấm revision trên case `open`.
- Reason/decision text/guideline ref bắt buộc, trim và giới hạn độ dài.
- Action lạ, version không phải số nguyên dương.
- Reviewer khác creator được phép.

Test không cần FastAPI, DB, session hay network.

## 10. Checklist T10

- [x] State machine thuần + mã lỗi ổn định.
- [x] Test quyền/trạng thái/revision/validation.
- [x] Hợp đồng input/output cho Minh và Hòa.
- [ ] `routes/reviews.py` + transaction/audit thật.
- [ ] Ghép `get_current_user`/`require_reviewer` của T09.
- [ ] Build `case_snapshot` và insert `decision_revisions`.
- [ ] Test API thật + evidence TC04/TC05.
- [ ] Minh review T10.

Chỉ đánh dấu T10 Done sau khi các mục trên có evidence thật, không dùng pre-work thay nghiệm thu.
