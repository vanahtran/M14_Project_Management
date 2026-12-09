# T17 — Bàn giao revision và guideline release

08/12/2026 · Owner: Minh · Reviewer theo task: Tùng · Nhánh `minh` → PR vào `product`.

Cập nhật 09/12: `minh` đã đồng bộ product `3f06d4e`, có auth Văn khi cấu hình APP_ORIGIN. Rà soát sau tích hợp và test publish bằng cookie thật ở [T17_POST_INTEGRATION_REVIEW.md](T17_POST_INTEGRATION_REVIEW.md); các mô tả trạng thái auth/PR ở dưới ghi thời điểm bàn giao ban đầu.

## Cơ sở và phạm vi

[PR #7 (T09)](https://github.com/vanahtran/M14_Project_Management/pull/7) đã được Văn (`vanahtran`) merge vào `product` lúc 19:34 ngày 08/12/2026 (GMT+7), commit `090fb87`. GitHub không ghi nhận review/approval riêng tại lần kiểm tra này. Minh yêu cầu tiếp tục T17 từ T09 đã merge; đây không phải xác nhận nghiệm thu T09/T17 thay reviewer.

T17 thêm migration `0002_t17`, bảng `guideline_releases`/`release_items`, con trỏ `projects.current_release_id`, API draft/publish và tìm snapshot. Revision được tạo tại thao tác approve của Tùng; T17 dùng `DecisionRevision` bất biến và `build_case_snapshot` đã bàn giao ở T09, không tạo đường duyệt song song. Không thay auth của Văn, review/export của Tùng hoặc reuse/metrics của Vũ. Không thêm dependency.

## Hòa — gọi API

| Thao tác | API / lưu ý |
|---|---|
| Xem tính năng | `GET /api/health`: `schema_revision=0002_t17`, `releases=true`; reviews/exports/reuse/metrics vẫn false trên app T17 gốc (nhánh `tung` đã bật reviews/exports; xem cập nhật cuối trang) |
| Chọn revision | `GET /api/cases/{id}` có `latest_decision.id`; latest chưa publish không thay `effective_decision` |
| Tạo draft | Reviewer: `POST /api/guideline-releases`, payload theo [API §6](API.md#61-draft-và-publish) |
| Sửa draft | `PATCH /api/guideline-releases/{id}`, gửi `expected_version`; `revision_ids` thay toàn bộ danh sách, không phải delta |
| Phát hành | `POST /api/guideline-releases/{id}/publish`, gửi `expected_version`, `expected_current_release_id`, `acknowledged_removed_case_ids` |
| Lịch sử guideline | `GET /api/guideline-releases?project_id=1&page=1&page_size=20`; list có metadata, không nhúng items; GET `/{id}` mới có snapshots |
| Thư viện hiện hành | `GET /api/cases?scope=effective&project_id=1`; chưa có release thì rỗng |
| Tra bản cũ | `GET /api/cases?project_id=1&release_id=...` hoặc GET release detail; dữ liệu từ snapshot, không đọc nội dung case hiện tại |

Annotator chỉ thấy published; draft chỉ reviewer được đọc/ghi. Mọi mutation qua auth/CSRF chung. Draft có thể chưa chọn case hoặc guideline chỉ có khoảng trắng, nhưng publish bị chặn. Version 1–40 ký tự; reason 1–10000; Markdown 1–100000 ký tự, không được chỉ trắng khi publish.

Kết quả tìm snapshot có `status=resolved`, `selected_release_id`, `row_version=null` vì không phải bản case có thể sửa. Tìm/lọc/tag/data_kind dùng snapshot; `updated_at_desc` dùng ngày duyệt revision. `release_id` bắt buộc kèm project_id và scope=all. Với bản lịch sử, `effective_decision=null`; muốn xem quyết định hiện hành gọi case detail. `is_current` và `publication_status` là thông tin suy ra, có thể đổi khi phát hành bản sau; nội dung snapshot không đổi.

Xung đột cần xử lý: `VERSION_CONFLICT` (tải lại draft), `REVISION_NOT_LATEST` (chọn lại revision), `RELEASE_NOT_CURRENT` (tạo draft từ current mới), `REMOVAL_ACK_REQUIRED` (hiển thị `fields[].required_case_ids`, xin người dùng xác nhận đúng các ID bị bỏ). Published sửa/publish lại → `IMMUTABLE_RELEASE`. Ảnh thiếu/hash sai → `SNAPSHOT_SOURCE_MISSING`; dữ liệu revision lỗi → `SNAPSHOT_INVALID`/`INVALID_REVISION`.

## Tùng — review và export

- T10 tiếp tục ghi `ReviewEvent(action=approve, to_status=resolved)` và `DecisionRevision` trong cùng transaction, dùng `build_case_snapshot(db, case, reviewer)` để giữ tên/ảnh/nguồn tại lúc duyệt. Không thêm route review trong T17.
- Trong `backend.services.release_service`: `get_release(db, id, user)` kiểm đọc draft; `release_detail(db, release)` trả đúng nested snapshot cho `render_release_markdown`. Case snapshot công khai dùng `creator`, ánh xạ từ `created_by` của revision T09. Không có reference_notes/import_metadata/credentials/storage_key.
- `verify_snapshot_sources(db, release_items(db, release_id), settings)` kiểm ảnh thật, ID/case/hash/size; không commit. Route export vẫn phải xác minh quyền và published, rồi kiểm bytes mỗi lần export.
- Release detail lưu tên người tạo/publish; snapshot lưu tên project/người tạo/người duyệt. Không nối tên hiện tại khi render bản cũ. Items sắp case_id tăng dần để render ổn định.
- [PR #6](https://github.com/vanahtran/M14_Project_Management/pull/6) có adapter review/export riêng, còn mở tại lúc kiểm tra. Protocol `ExportRepository` ở nhánh Tùng vẫn cần concrete adapter SQLite gọi các helper trên. T17 không tự merge hay bật router đó. Phần auth trong PR #6 cần nhóm đối chiếu với Văn trước khi tích hợp.

**Cập nhật 09/12/2026:** PR #6 đã merge. Nhánh `tung` bổ sung `SQLiteReviewRepository`, `SQLiteExportRepository` và `integration.py`, đăng ký route review/export với auth chung và bật `reviews`/`exports`. Chi tiết ở [T17_POST_INTEGRATION_REVIEW](T17_POST_INTEGRATION_REVIEW.md#cập-nhật-09122026--nhánh-tung).

## Văn / Vũ — ranh giới tích hợp

Auth tiếp tục dùng `configure_auth`, `get_current_user`, `require_reviewer`, `require_csrf` hiện có. App mặc định không có callback thì endpoint bảo vệ trả 401. T15 chưa được kiểm chứng tích hợp trên app này; không đánh dấu Done hoặc tạo tài khoản mặc định.

Publish dùng CAS draft trước để lấy SQLite writer lock, rồi kiểm current pointer/latest revision/ảnh, đổi trạng thái, cập nhật pointer, đặt `first_usable_at` nếu còn NULL và ghi audit trong một transaction. `first_usable_at` không bị ghi lại ở release sau. Không ghi reuse event/attempt hoặc tính metrics. `permissions.can_reuse` còn false cho đến khi ghép capability của Vũ; `effective_decision` có `release_id`, `release_item_id`, `version_label` để Vũ tham chiếu.

## Chạy và kiểm tra

```powershell
.\.venv\Scripts\python.exe -m pip install -r src/backend/requirements-dev.txt
.\.venv\Scripts\python.exe -X utf8 -m alembic upgrade head
.\.venv\Scripts\python.exe -X utf8 -m uvicorn backend.app:app --app-dir src --host 127.0.0.1 --port 8000
.\.venv\Scripts\python.exe -X utf8 -m pytest -q
.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_releases.py
```

Không đổi cấu hình DB/ảnh của T09. Migration thêm cột nullable bằng SQLite ADD COLUMN, không rebuild `projects` và không tắt foreign_keys. FK bảo vệ release tồn tại; trigger bảo vệ current release cùng project và đã published. Các FK ghép release-items/revisions và supersedes giữ cùng project/case. Trigger chặn UPDATE/DELETE published release, INSERT/UPDATE/DELETE items của published và giữ nguyên trigger bất biến revision/review/audit của T09. Downgrade từ chối DB có release; dùng backup đã kiểm khi cần phục hồi dữ liệu thật.

Test dùng DB SQLite/ảnh tạm thật, auth adapter chỉ trong test và revision fixture qua model T09. Có kiểm v1 → r2 → v1.1, bản cũ/export không đổi sau khi đổi tên/nội dung live, restart, CAS/race, permissions, lỗi ảnh/audit rollback, bỏ case có xác nhận, snapshot search/filter/pagination và nâng DB T09 có dữ liệu. Đây là bằng chứng backend; chưa phải nghiệm thu TC06 qua UI hay trên máy thành viên khác. Chờ Tùng review và ghép auth/review/export/UI để chạy luồng nhóm.

Kết quả cục bộ trên Windows ngày 08/12/2026: toàn bộ pytest **181 passed, 67 subtests passed**; riêng T17 **44 passed**. Ruff trên 11 file Python tạo/sửa và `git diff --check` đạt; `pip check` không có dependency hỏng. Có 1 cảnh báo deprecation từ Starlette TestClient/httpx hiện tại. Uvicorn chạy trên cổng tạm với DB/ảnh tạm đã migration: health 200/schema 0002_t17/releases true/auth false; ba API release/detail/effective chưa đăng nhập đều 401; OpenAPI có publish và trang chủ của Văn trả 200. Không chạy migration hoặc tạo dữ liệu thử trên DB app-data đang dùng.
