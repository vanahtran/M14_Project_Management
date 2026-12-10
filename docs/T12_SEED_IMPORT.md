# T12 — Seed dry-run và kế hoạch import

- **Task:** T12 — Tích hợp và demo luồng đầu tiên. **Owner:** Nguyễn Thế Tùng. **Reviewer:** Trần Anh Văn.
- **Trạng thái:** **Pre-work, chưa phải T12 Done.** T09 chưa có app/database thật nên script mới dừng ở dry-run, chưa ghi DB và chưa chạy luồng 2 role.
- **Đã làm trước:** `scripts/seed_data.py`, 21 test trong `tests/test_seed_data.py`, hợp đồng này.
- **Chưa làm:** import transaction thật, `tests/test_smoke.py`, `docs/DEMO_FLOW.md`, log/video TC01–TC05.
- **Phụ thuộc:** T07 (link thật), T08 (UI), T09 (API/model), T10 (review).

**Cập nhật phần Minh:** đã có importer ghi DB thật tại `scripts/import_seed.py`, giữ nguyên dry-run này. Xem [hướng dẫn import seed](SEED_IMPORT.md) cho preview/apply, chống trùng và rollback; các mô tả chưa có importer ở bản pre-work bên dưới là trạng thái lịch sử. Chưa có xác nhận nghiệm thu T12/UI/máy nhóm.

## 1. Kết quả dry-run hiện tại

```bash
python scripts/seed_data.py
```

```text
Seed dry-run: 30 case, 30 ảnh, 0 lỗi, 30 cảnh báo
- CVAT: 30 pending, 0 provided, 0 missing
- Dự án: ADAS-2D-Street (30)
- Sẵn sàng import: 30/30
```

30 cảnh báo đều là `CVAT_PENDING_T07_*`: seed còn placeholder nên `cvat_url=null`. Đây là đúng hợp đồng — **không được** import placeholder thành URL, và 30 case này chưa đủ điều kiện approve T10 cho tới khi T07 có link thật.

Các lệnh khác:

```bash
python scripts/seed_data.py --json
python scripts/seed_data.py --out work/seed-plan.json
python scripts/seed_data.py --check          # exit 1 nếu có lỗi
python scripts/seed_data.py --allowed-host cvat.example.org
```

## 2. Script làm gì

| Bước | Kiểm tra |
|---|---|
| Đọc seed | JSON đúng shape, `cases` là list, `case_id` dạng `ADAS-xxx`, không trùng |
| Trường bắt buộc | `title`, `question`, `project`, `created_by`, `image_path` không rỗng; `status=draft_for_review` |
| Tags | Trim/lowercase, bỏ rỗng/trùng, tối đa 10 tag, mỗi tag ≤ 40 ký tự |
| Ảnh | Nằm dưới `data/images/`, tồn tại, JPEG/PNG thật, ≤ 5 MiB, ≤ 40 triệu pixel |
| Hash/kích thước | Đọc bytes, tính SHA-256, đọc width/height từ header |
| Nguồn | Ghép `data/SOURCES.md` thành `source_ref` + `source_note`; thiếu dòng nguồn là cảnh báo |
| CVAT | Placeholder → `cvat_url=null`, giữ nguyên trong `import_metadata.cvat_link_pending`; URL thật phải qua allowlist T07; URL sai là lỗi |
| Reference | `reference_answer` + `guideline_ref` → `reference_notes`; không tạo revision |
| Output | Import plan JSON; **không ghi database** |

## 3. Map seed → database

| Seed | Đích | Ghi chú |
|---|---|---|
| `case_id` | `edge_cases.case_code` | Giữ `ADAS-xxx`; PK nội bộ do DB cấp |
| `project` | `projects.name → project_id` | Get/create theo tên; không hardcode ID |
| `title`, `question`, `tags` | Trường tương ứng | `description=""`, `category=null` |
| `image_path` | `attachments` + file trong `UPLOAD_DIR` | Copy bytes, `storage_key` do server sinh; `sha256`, `width`, `height` lấy từ plan |
| `cvat_link` placeholder | `cvat_url=null` + `import_metadata.cvat_link_pending` | Không mở như URL |
| `cvat_link` thật | `cvat_url` | Chỉ khi qua validator |
| `reference_answer`, `guideline_ref` | `reference_notes` | Chỉ reviewer đọc; không tự tạo `decision_revisions` |
| `status=draft_for_review` | `status=open`, `data_kind=demo` | Chưa duyệt, chưa publish |
| `created_by` | `import_metadata.source_author` | `edge_cases.created_by` là tài khoản chạy importer, không phải tên trong seed |
| `_schema_note` | Bỏ qua | Metadata file, không phải case |

`source_scene_key = image:<sha256 ảnh đầu>` theo DATA_MODEL khi chưa có manifest scene độc lập.

## 4. Transaction import khi T09 lên

1. Đọc và validate toàn bộ seed **trước khi mở transaction**; có lỗi thì không ghi gì.
2. Mở transaction; get/create project theo `project_name`.
3. Với từng case:
   - Nếu `case_code` chưa có: insert `edge_cases`, attachments, copy file đã chuẩn bị; `row_version=1`.
   - Nếu đã có **cùng** `case_code` + hash ảnh + payload nguồn: no-op, không reset timestamp/tạo ảnh trùng.
   - Nếu đã có nhưng payload/hash khác: dừng, rollback và báo conflict; không overwrite case đã sửa/duyệt.
4. Commit một lần. File ảnh copy trước vào thư mục tạm; rollback thì dọn file mới.
5. In report `inserted / unchanged`; lỗi trả `error.code/case_codes` (dừng ở conflict đầu tiên), exit 1 khi lỗi.

Không dùng `create_all` thay migration. Không import reference notes vào endpoint case.

## 5. Việc cần Minh/Vũ xác nhận

- [ ] Minh: tên cột/kiểu `attachments.storage_key`, `import_metadata`, `reference_notes`, `source_scene_key` khớp model T09.
- [ ] Minh: helper transaction + get/create project; quy ước `DATABASE_URL`, `UPLOAD_DIR`.
- [ ] Vũ: `data/SOURCES.md` là nguồn chuẩn cho `source_ref`/`source_note`; báo nếu muốn đổi format.
- [ ] Vũ: xác nhận 30 case và ảnh hiện tại là bộ seed chính thức của T16.
- [ ] Minh/Tùng: chốt conflict policy khi chạy lại seed trên database đã có case.
- [ ] T07: cung cấp link thật để thay 30 placeholder; trước đó import vẫn chạy nhưng case chưa approve được.

## 6. Test

```bash
python -m unittest discover -s tests -p "test_seed_data.py" -v
```

21 test:

- Seed thật: 30 case, 30 ảnh, 0 lỗi, 30 placeholder, hash khớp file.
- Placeholder → `null` + metadata; URL thật giữ nguyên; URL sai là lỗi.
- Tag trim/lowercase/dedupe; reference notes; thiếu reference là cảnh báo.
- Case code sai/trùng; trường rỗng; status sai.
- Ảnh thiếu/rỗng/sai định dạng/ngoài `data/images/`.
- JSON hỏng; `SOURCES.md` parse; CLI `--check`/`--json`.

## 7. Checklist T12

- [x] Script dry-run + validation + hash + CVAT mapping.
- [x] 21 test.
- [x] Hợp đồng map seed → DB.
- [x] Import transaction thật sau T09 — Minh, `scripts/import_seed.py`; không tự tạo quyết định duyệt.
- [ ] `tests/test_smoke.py` chạy tạo → duyệt → tìm → mở CVAT bằng API thật.
- [ ] `docs/DEMO_FLOW.md` + cập nhật `GUIDE.md`.
- [ ] Log/video TC01–TC05 trên máy thành viên khác.
- [ ] Văn review T12.

Chỉ đánh dấu T12 Done sau khi có import thật, smoke test và evidence chạy được trên máy khác.
