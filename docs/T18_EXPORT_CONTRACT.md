# T18 — Hợp đồng export Markdown/PDF

- **Task:** T18 — Xây export Markdown/PDF. **Owner:** Nguyễn Thế Tùng. **Reviewer hiện hành:** Trần Anh Văn (phân công 13/12); **reviewer gốc:** Nguyễn Huy Thiên Hòa.
- **Trạng thái:** **Backend đã merge vào `product` qua PR #14; chưa phải T18 Done.** Route Markdown/PDF dùng auth chung đã đăng ký; repository trả ReleaseDetail từ snapshot published và kiểm bytes/hash ảnh thật. Evidence TC07 đã ghi trong [biên bản QA của Văn](VAN_FINAL_CLOSEOUT_20261213.md); mẫu export ngoài repo và xác nhận nghiệm thu cuối còn chờ.
- **Đã làm:** renderer Markdown/PDF, `SQLiteExportRepository`, `routes/exports.py`, đăng ký route/capability trong `integration.py` và test tích hợp DB/auth thật; đã merge vào `product` qua PR #14.
- **Chưa làm:** xác nhận mẫu export v1/v1.1 ngoài repo (biên bản Văn ghi tại `M14_Project_Reports/final-closeout-20261213/`, không có trên máy Tùng) và xác nhận nghiệm thu cuối của Văn.
- **Phụ thuộc:** T17 (ReleaseDetail + snapshot) và API.md mục 6.

**Bản sửa sau review PR #14 — Minh:** `integration.py` truyền `settings.cvat_allowed_hosts` vào `create_export_router(..., allowed_cvat_hosts=...)`, dùng cùng allowlist với tạo case/review. Markdown và PDF không đọc lại cấu hình env khác với Settings của app. Caller dùng factory độc lập và không truyền keyword mới vẫn dùng env như trước. Test hồi quy kiểm custom host trong Settings khi `CVAT_ALLOWED_HOSTS` cố ý khác.

**Trạng thái tích hợp:** `install_review_export(app)` đăng ký
`GET /api/guideline-releases/{id}/export` dưới auth/cookie chung; app bật
capability `exports`. `SQLiteExportRepository.get_release` chỉ trả snapshot
published và gọi `verify_snapshot_sources` trước khi renderer chạy;
`load_attachment` đối chiếu attachment id, SHA-256 và bytes thật. Test DB/auth
thật ở `tests/test_t10_t18_integration.py`.

## 1. Nguyên tắc

- Nguồn duy nhất là snapshot bất biến của release đã publish; **không** đọc case hiện tại.
- Cùng một snapshot cho cùng một Markdown (không timestamp sinh file, không thứ tự DB ngẫu nhiên).
- Thiếu ảnh/hash sai → 409 `SNAPSHOT_SOURCE_MISSING`, không xuất tài liệu thiếu ảnh.
- Nội dung case được escape để không chèn Markdown/HTML; CVAT URL phải qua validator T07.
- Markdown dẫn ảnh qua `/api/attachments/{id}` (cần đăng nhập). Không hứa file offline dùng được ngoài app.

## 2. Interface

```python
rendered = render_release_markdown(
    release, attachment_url_prefix="/api/attachments",
    allowed_cvat_hosts=allowed_hosts_from_env(),
)
```

`release` là `ReleaseDetail` dạng dict:

```json
{
  "id": 5,
  "project_id": 1,
  "version_label": "v1",
  "status": "published",
  "supersedes_release_id": null,
  "guideline_markdown": "# Quy tắc...",
  "published_by": {"id": 2, "display_name": "..."},
  "published_at": "2026-12-05T09:00:00.000Z",
  "items": [
    {
      "id": 301,
      "case_id": 101,
      "revision_id": 201,
      "snapshot": {
        "schema_version": 1,
        "case": {
          "case_code": "ADAS-001",
          "project_id": 1,
          "project_name": "ADAS-2D-Street",
          "title": "...",
          "question": "...",
          "tags": ["..."],
          "cvat_url": "https://app.cvat.ai/tasks/12/jobs/42?frame=185",
          "created_at": "...",
          "creator": {"id": 7, "display_name": "..."},
          "attachments": [
            {"id": 11, "filename": "a.jpg", "sha256": "64 hex", "source_note": "..."}
          ]
        },
        "decision": {
          "id": 201,
          "case_id": 101,
          "revision_no": 1,
          "decision_text": "...",
          "rationale": "...",
          "guideline_ref": "R02, R04",
          "approved_by": {"id": 2, "display_name": "..."},
          "approved_at": "...",
          "supersedes_revision_id": null
        }
      }
    }
  ]
}
```

Kết quả `RenderedExport`:

| Trường | Ý nghĩa |
|---|---|
| `filename` | `guideline-<project>-<version>-release-<id>.md`, đã sanitize |
| `content_type` | `text/markdown; charset=utf-8` |
| `markdown` | Nội dung file |
| `attachments` | Danh sách `AttachmentRef(id, sha256, filename, source_note)` để route kiểm bytes |

`verify_attachment_bytes(refs, loader)` kiểm từng ảnh: thiếu bytes hoặc hash sai → `SNAPSHOT_SOURCE_MISSING`.

## 3. Nội dung file

- Header: project, version, release id, trạng thái, ngày/người publish, release thay thế, số case.
- Mục lục dạng text (không phụ thuộc anchor GitHub).
- Mỗi case:
  - `case_code`, title, revision `rN` + id, project, creator, tags, CVAT.
  - Câu hỏi.
  - Ảnh: `![filename](/api/attachments/{id})`, SHA-256, nguồn.
  - Quyết định: nội dung, lý do, quy tắc, người/ngày duyệt, ID revision bị thay thế (ID không phải số thứ tự revision).
- Phụ lục `guideline_markdown` của release (giữ Markdown gốc).

## 4. Mã lỗi

| Mã | HTTP | Khi nào |
|---|---:|---|
| `RELEASE_NOT_PUBLISHED` | 409 | Release còn draft |
| `SNAPSHOT_INVALID` | 409/422 | Sai schema, thiếu trường, cvat_url sai, release rỗng |
| `SNAPSHOT_SOURCE_MISSING` | 409 | Thiếu ảnh, sai SHA-256, thiếu bytes khi route kiểm |

Route còn phải trả 404 khi release không tồn tại, 401 khi chưa đăng nhập, 422 khi `format` sai — theo API.md.

## 5. Route T18 (đã ghép)

1. `get_current_user`; release phải `published`.
2. Nạp ReleaseDetail + items snapshot.
3. `render_release_markdown(...)`.
4. Với từng `AttachmentRef`, đọc bytes từ `UPLOAD_DIR` theo attachment id và gọi `verify_attachment_bytes`.
5. Trả `Response` với `Content-Disposition: attachment; filename="..."`, `Content-Type` Markdown, `Cache-Control: private, no-store`.
6. Không ghi audit riêng trừ khi T17/T22 yêu cầu; export không sửa dữ liệu.

## 6. PDF

`render_release_pdf(release, load_attachment=..., allowed_cvat_hosts=...)` dùng
ReportLab và font Lato theo giấy phép OFL trong `src/backend/assets/fonts/`.
Renderer nạp bytes qua callback, đối chiếu SHA-256 trước khi xuất và giữ tỉ lệ
ảnh. Cài dependency bằng `pip install -r src/backend/requirements-tung.txt`.
Guideline Markdown hỗ trợ heading, đoạn văn, danh sách, bảng, đậm/nghiêng,
link HTTP(S)/mailto và code. Không tự tải ảnh từ Markdown hoặc thực thi HTML;
ảnh trong snapshot được xử lý riêng. Cần kiểm tra glyph, nội dung, ảnh và bố cục
với snapshot T17 thực.

## 7. Test

```bash
python -m pytest -q tests/test_exports.py tests/test_pdf_export.py tests/test_t10_t18_integration.py
```

17 test:

- Header/case/decision/CVAT/ảnh/hash/nguồn/guideline.
- Dedupe attachment; cùng id khác hash bị chặn; deterministic; v1 không đổi sau khi render v1.1.
- Escape `<script>`, ảnh HTML, link Markdown/javascript.
- Thiếu ảnh/hash sai → source missing; CVAT sai → snapshot invalid.
- Draft → not published; schema sai/thiếu decision → invalid; release rỗng → 422.
- Filename sanitize; verify bytes đúng/thiếu/sai hash; revision r2 + supersedes.

## 8. Checklist T18

- [x] Markdown renderer từ snapshot + escaping + kiểm cấu trúc.
- [x] 17 test renderer.
- [x] Hợp đồng input/output/lỗi.
- [x] `routes/exports.py` + ghép T17, đăng ký trong app.
- [x] Kiểm ảnh/hash thật trước khi trả file.
- [x] Kiểm nội dung và font PDF tiếng Việt với snapshot thật trên DB test.
- [x] Evidence TC07: QA tải MD/PDF v1/v1.1 từ UI, kiểm 5 ảnh/5 trang và tiếng Việt trong biên bản Văn.
- [ ] Mẫu export v1/v1.1 ngoài repo: cần Văn xác nhận đường dẫn `M14_Project_Reports/final-closeout-20261213/` (không có trên máy Tùng).
- [ ] Văn xác nhận nghiệm thu T18 (reviewer hiện hành); Hòa là reviewer gốc.

Chỉ đánh dấu T18 Done sau khi Văn xác nhận mẫu xuất, evidence TC07 và nghiệm thu.
