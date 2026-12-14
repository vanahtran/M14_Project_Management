# T10 — Hợp đồng lõi review (đã tích hợp vào product)

- **Task:** T10 — Xây reviewer flow ban đầu. **Owner:** Nguyễn Thế Tùng. **Reviewer hiện hành:** Trần Anh Văn (phân công 13/12); **reviewer gốc:** Đinh Hữu Minh.
- **Trạng thái:** **Backend đã merge vào `product` qua PR #14; chưa phải T10 Done.** Repository SQLite, audit, route review/history/resubmit và auth/CSRF thật đã chạy trong app. Evidence TC04/TC05 đã ghi trong [biên bản QA của Văn](VAN_FINAL_CLOSEOUT_20261213.md) và [evidence TC05 của Minh](evidence/minh-pr24/README.md); xác nhận nghiệm thu cuối của reviewer còn chờ.
- **Đã làm:** state machine thuần trong `src/backend/services/review_service.py`, 24 test trong `tests/test_reviews.py`, `SQLiteReviewRepository`, module đăng ký route và test tích hợp DB/auth thật; đã merge vào `product` qua PR #14.
- **Chưa làm:** xác nhận nghiệm thu cuối của reviewer hiện hành Văn; không tự chuyển task sang Done.
- **Ranh giới:** không sửa `models.py`, `db.py`, `auth.py` của Minh. Không thay hợp đồng trong [API.md](API.md) mục 5; tài liệu này chỉ mô tả cách triển khai hợp đồng đó.

**Bản sửa sau review PR #14 — Minh:** trước khi chốt approve (r1 hoặc revision mới) và resubmit, repository kiểm mọi file ảnh bằng size/SHA-256 sau CAS trong cùng transaction. Ảnh thiếu/sai hash trả `422 NOT_READY`; case status/version/first_decided_at và event/revision/audit đều rollback. Request_info/reject không bị chặn chỉ vì nguồn ảnh hỏng. Test hồi quy ở `tests/test_review_export_regressions.py`; chưa thay evidence nghiệm thu UI/máy nhóm.

## 1. Vì sao làm trước được

T05 đã chốt ba action, trạng thái và điều kiện approve. Phần dễ sai nhất là thứ tự kiểm tra, chuyển trạng thái, revision và mã lỗi — có thể test độc lập với database. Làm trước phần này giúp:

- Minh biết chính xác service cần model/auth/transaction gì để T09 không phải sửa lại.
- Hòa biết response và mã lỗi để dựng UI review.
- T12 có sẵn luồng review để chạy smoke test khi backend lên.

## 2. File và phạm vi

| File | Vai trò |
|---|---|
| `src/backend/services/review_service.py` | State machine thuần; không import FastAPI/SQLAlchemy, không đọc DB/network |
| `src/backend/services/review_workflow.py` | Protocol repository và điều phối transaction/CAS/audit |
| `src/backend/services/review_repository.py` | Adapter SQLite thật: case/ảnh/CVAT, revision, snapshot, history, resubmit |
| `src/backend/routes/reviews.py` | Router factory review/history/resubmit, dùng auth/CSRF do app truyền vào |
| `src/backend/integration.py` | Đăng ký route vào app T09/T17, bật capability `reviews` |
| `tests/test_reviews.py` | 24 test cho quyền, version, trạng thái, revision, validation |
| `tests/test_t10_t18_integration.py` | Test DB/auth/cookie/CSRF thật cho review và export |
| `src/backend/__init__.py`, `src/backend/services/__init__.py` | Đánh dấu package Python |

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

## 6. Transaction route T10 (đã ghép)

1. Lấy actor từ `get_current_user`; mutation đi qua `require_csrf` chung. Role reviewer được kiểm trong `plan_review`, không dùng `X-Role`.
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

## 7. Phần T09/T17 đã cung cấp

- [x] `get_current_user`, `require_csrf`; identity/role lấy từ session.
- [x] Model `edge_cases`, `attachments`, `review_events`, `decision_revisions`, `audit` đủ trường theo [DATA_MODEL](DATA_MODEL.md).
- [x] Helper transaction/conditional update theo `row_version`.
- [x] Query revision mới nhất và đếm attachment.
- [x] Validator CVAT phía server dùng `CVAT_ALLOWED_HOSTS` (T07).
- [x] Chỗ đăng ký router review và fixture DB cho test API.
- [x] `case_snapshot` do T10 build từ model hiện tại trước khi insert revision.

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
python -m pytest -q tests/test_reviews.py tests/test_t10_t18_integration.py
```

Test tích hợp dùng DB đã migrate, tài khoản Argon2, cookie/CSRF/Origin thật;
kiểm history/resubmit, hai reviewer đồng thời chỉ một revision và snapshot
không chứa reference_notes.

24 test state machine hiện có:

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
- [x] `routes/reviews.py` + transaction/audit thật.
- [x] Ghép `get_current_user`/`require_csrf` của T09 và đăng ký trong app.
- [x] Build `case_snapshot` và insert `decision_revisions`.
- [x] Test API thật với DB/auth/cookie/CSRF; đã merge vào `product` qua PR #14.
- [x] Evidence TC04/TC05: QA browser trong biên bản Văn; evidence TC05 chạy lại trên DB/auth/cookie/CSRF thật trong `docs/evidence/minh-pr24/`.
- [ ] Văn xác nhận nghiệm thu T10 (reviewer hiện hành); Minh đã review kỹ thuật nhưng không thay approval.

Chỉ đánh dấu T10 Done sau khi Văn xác nhận; không dùng pre-work hoặc QA kỹ thuật thay nghiệm thu.
