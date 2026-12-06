# T05 — Tùng phản hồi hợp đồng model/auth/review

- **Người review:** Nguyễn Thế Tùng (owner T10/T12).
- **Bản đọc:** `origin/minh` commit `63c3515` (`T05: sync product and add concise handoff for Hoa and Tung`), PR #3.
- **Trạng thái:** **Đồng ý hướng triển khai; chưa phải xác nhận Done.** Còn các điểm cần Minh chốt ở mục 6 trước khi T09/T10 sửa song song.
- **Không ghi:** thông tin cá nhân, gold answer, hay evidence giả. Phản hồi này chỉ chốt interface kỹ thuật.

## 1. Đồng ý

- Python 3.11 + FastAPI/Pydantic + SQLAlchemy/Alembic + SQLite; frontend HTML/CSS/JS cùng origin.
- Ảnh lưu file, metadata/hash trong DB; không nhúng base64 vào case/JSON.
- Session cookie, role kiểm phía server; không dùng `X-Role` hay role client khai báo.
- Tách `routes/reviews.py` + `services/review_service.py`; Tùng sở hữu, Minh cung cấp `db.py`, `models.py`, `auth.py`.
- `resolved` chưa chắc đã publish; T17 mới tạo release snapshot, T18 export theo `release_id`.

## 2. Model interface T10/T12 cần

Đề nghị Minh chốt đúng các trường sau trong `models.py` (tên có thể khác nhưng phải map 1-1):

| Bảng | Trường T10/T12 dùng | Ràng buộc |
|---|---|---|
| `users` | `id`, `role`, `is_active`, `display_name` | `role ∈ annotator/reviewer`; inactive không đăng nhập/không review |
| `sessions` | `user_id`, `csrf_token_hash`, `expires_at`, `revoked_at` | Identity lấy từ session, không từ body |
| `projects` | `id`, `name` | `name` unique để importer get/create |
| `edge_cases` | `id`, `case_code`, `project_id`, `created_by`, `status`, `row_version`, `first_decided_at`, `first_usable_at`, `cvat_url`, `reference_notes`, `import_metadata`, `data_kind`, timestamps | `status` CHECK 4 trạng thái; `row_version > 0`; `case_code` unique |
| `attachments` | `id`, `case_id`, `storage_key`, `sha256`, `size_bytes`, `width`, `height`, `source_ref`, `source_note` | `sha256` 64 hex; `storage_key` unique; không lộ path |
| `review_events` | `id`, `case_id`, `actor_id`, `action`, `reason`, `from_status`, `to_status`, `created_at` | `action` CHECK 3 action; INSERT-only |
| `decision_revisions` | `id`, `case_id`, `review_event_id`, `revision_no`, `decision_text`, `rationale`, `guideline_ref`, `approved_by`, `approved_at`, `supersedes_revision_id`, `case_snapshot` | `UNIQUE(case_id, revision_no)`; INSERT-only; self-FK cùng case |
| `audit`/`activity_logs` | `actor_id`, `action`, `entity_type`, `entity_id`, `payload`, `created_at` | T10 ghi `change_reason` khi cập nhật quyết định |

T10 cần query:

- Case theo id + `created_by` + `status` + `row_version`.
- Đếm attachment của case.
- Revision mới nhất theo `revision_no` (id + revision_no), không dùng `latest_revision_id`.
- Insert event/revision/audit và conditional update case trong cùng transaction.

T12 cần thêm: get/create project theo tên; insert attachment + copy file; kiểm `case_code` + hash để chống import trùng.

## 3. Auth interface

Đề nghị các dependency tối thiểu:

```python
def get_current_user(...) -> User: ...          # 401 nếu chưa login/inactive
def require_reviewer(user=Depends(get_current_user)) -> User: ...  # 403 nếu sai role
def require_csrf(...) -> None: ...              # 403 nếu thiếu/sai token
```

- `User` trả `id`, `role`, `display_name`, `is_active`; **không** trả password hash/session hash.
- Login/me trả `csrf_token`; mutation gửi `X-CSRF-Token`.
- `get_current_user` phải là nguồn duy nhất của actor. T10 không nhận `actor_id`, `role`, `created_by` từ request.
- Nếu T09 chưa có auth, route review phải tạm đóng; không dựng `X-Role`/header tạm.

## 4. Ba action review — xác nhận

| Action | Từ | Sang | Revision | Điều kiện |
|---|---|---|---|---|
| `request_info` | `open` | `needs_info` | Không | `reason`; không decision field |
| `reject` | `open`, `needs_info` | `rejected` | Không | `reason`; không decision field |
| `approve` lần đầu | `open` | `resolved` | `r1` | `reason`, `decision_text`, `guideline_ref`, ≥1 ảnh, CVAT thật; `supersedes_revision_id`/`change_reason` null |
| `approve` cập nhật | `resolved` | `resolved` | `rN` | đúng revision mới nhất + `change_reason` |

Bổ sung đã khóa trong test T10:

- Approve từ `needs_info` **không** hợp lệ; owner phải `resubmit` về `open`.
- Reviewer phải khác `created_by`; annotator/unknown role 403.
- `expected_version` cũ 409; `reason` luôn bắt buộc.
- `rationale` của revision = `reason` đã trim; `change_reason` chỉ vào audit, không sửa revision cũ.
- Mã lỗi: `FORBIDDEN` 403; `VERSION_CONFLICT`/`INVALID_STATE`/`REVISION_CONFLICT` 409; `VALIDATION_ERROR`/`NOT_READY` 422.

## 5. Transaction T10 — xác nhận thứ tự

1. Lấy actor từ session; chặn role/creator trước khi đọc body sâu.
2. Nạp case + đếm ảnh + revision mới nhất; tính `has_real_cvat_link` bằng validator server.
3. Gọi `plan_review()`; lỗi map HTTP ngay, chưa ghi.
4. Trong một transaction:
   - `UPDATE edge_cases SET status=?, row_version=row_version+1, first_decided_at=COALESCE(first_decided_at, ?) WHERE id=? AND row_version=?`;
   - 0 dòng → rollback, 409 `VERSION_CONFLICT`;
   - insert `review_events`;
   - nếu approve: insert `decision_revisions` (`revision_no`, `rationale=reason`, `approved_by`, `approved_at`, `supersedes_revision_id`, `case_snapshot`);
   - nếu cập nhật: ghi `change_reason` vào audit payload;
   - commit.
5. Unique `(case_id, revision_no)` tranh chấp → rollback, 409; không tạo revision trùng.
6. Response 201 gồm `case_id`, `case_status`, `row_version`, `review`, `decision_revision` (`null` với request_info/reject).

`case_snapshot` do T10 build từ model hiện tại trước insert revision; cần Minh xác nhận T10 được gọi helper snapshot hay T17 cung cấp.

## 6. Điểm cần Minh chốt trước T09/T10

- [ ] Tên/kiểu cột thật của 8 bảng trên; đặc biệt `audit`/`activity_logs` và `case_snapshot`.
- [ ] `first_decided_at` có trong migration T09 hay T17 mới thêm? T10 cần biết để không set nhầm.
- [ ] Helper transaction/conditional update: tên hàm, cách trả 0 dòng.
- [ ] `get_current_user`/`require_reviewer`/CSRF: chữ ký và mã lỗi.
- [ ] `case_snapshot` builder: T10 hay T17 sở hữu.
- [ ] Đường dẫn `DATABASE_URL`, `UPLOAD_DIR`; migration đầu tiên.
- [ ] Fixture DB/test API để T10/T12 dùng chung.
- [ ] Có cần `audit` cho `request_info`/`reject` hay chỉ approve?

## 7. CVAT và seed — xác nhận

- `cvat_url` chỉ chứa URL thật qua allowlist T07; placeholder `TBD_PENDING_T07_*` → `NULL` + `import_metadata.cvat_link_pending`.
- T10 không tự parse URL; dùng validator server dùng chung với T07 (`src/backend/services/cvat_url.py` đã có bản Python + test parity).
- T12 dry-run đã tạo import plan 30 case, 30 ảnh, 0 lỗi; 30 placeholder CVAT là cảnh báo, không phải lỗi.
- `reference_answer` chỉ vào `reference_notes`; không tạo revision, không lộ qua endpoint case.
- Case seed `status=draft_for_review` → `open`, `data_kind=demo`; `created_by` thật là tài khoản importer, tên trong seed vào metadata.

## 8. Kết luận

**Đồng ý về hướng và hợp đồng API.** Chưa thể xác nhận "Done T05" vì T09 chưa có code; các mục ở mục 6 là điều kiện để T10/T12 ghép mà không sửa model/auth song song. Khi Minh trả lời, cập nhật lại mục 6 và commit SHA đã đọc.

Không dùng phản hồi này thay review của Hòa (reviewer T05) hoặc thay evidence chạy thật.
