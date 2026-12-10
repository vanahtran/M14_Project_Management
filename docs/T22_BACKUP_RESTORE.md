# T22 — Backup/restore SQLite và ảnh (TC11)

- **Task:** T22 — Kiểm thử quyền, version và export. **Owner:** Trần Anh Văn. **Reviewer dự kiến:** Đinh Hữu Minh.
- **Trạng thái:** **Pre-work, chưa phải T22 Done.** Script và test đã có, nhưng chưa chạy trên database/ảnh thật của app, chưa có evidence TC11.
- **Đã làm trước:** `src/backend/services/backup_service.py`, `scripts/backup_data.py`, `scripts/restore_data.py`, 16 test trong `tests/test_backup_restore.py`.
- **Phụ thuộc:** T09 (đường dẫn DB/`UPLOAD_DIR`, migration), T15/T18 cho phần quyền/export của T22.

**Điều chỉnh 08/12/2026:** Văn nhận phần thực hiện còn lại; giữ nguyên pre-work của Tùng. Chưa có nghiệm thu cuối, không đánh dấu Done.

**Cập nhật sửa lỗi 10/12/2026 — Minh:** validator kiểm cả cú pháp POSIX và Windows trên mọi OS; từ chối drive absolute/relative (`D:/...`, `D:...`), UNC/device path, drive lồng trong thành phần, dấu `:` (bao gồm NTFS stream), absolute và `..`. Manifest và `db_name`/`images_name` đều qua kiểm trước khi ghi. Path đọc/copy ảnh và DB được resolve rồi kiểm nằm trong root tương ứng; symlink trỏ ra ngoài bị từ chối. Root do người vận hành chỉ định vẫn là đường dẫn cấu hình hợp lệ; luật tên tương đối áp dụng cho path trong manifest và tên con của restore.

Tự review PR #19 bổ sung chặn đích restore trùng backup, nằm trong backup hoặc chứa backup, kể cả `--force`; tránh thay/xóa backup gốc hoặc ghi kết quả vào cây backup. Test hồi quy ở `tests/test_pr19_review_regressions.py` xác nhận lỗi trước sửa và giữ nguyên từng file backup sau khi từ chối.

Toàn suite sau tự review: **325 passed, 1 skipped, 71 subtests passed**, một cảnh báo TestClient/httpx; một ca symlink skip do quyền Windows. Nhóm hồi quy mới/T22 đạt 34 passed, 1 skipped. Bốn ca hồi quy mới (ba restore, một UI đổi route khi modal mở) đều FAIL trước sửa và PASS sau sửa.

Hồi quy ở `tests/test_t22_path_regressions.py`; test tạo symlink có thể skip nếu OS không cấp quyền. `tests/test_t22_restore_integration.py` chạy auth/review/publish thật, restore hai revision/hai release, đối chiếu toàn bộ hàng DB trước login, snapshot/Markdown/ảnh, PDF, FK/integrity và reuse dedupe. Các test chỉ dùng DB/ảnh tạm; không thay bằng chứng nghiệm thu trên DB demo chung.

Kết quả sửa lỗi cục bộ 10/12/2026 trên `minh`: toàn suite **321 passed, 1 skipped, 71 subtests passed**; nhóm auth/backup/restore liên quan **60 passed, 1 skipped**. Ca skip là tạo symlink không được Windows cấp quyền; các ca cú pháp Windows/UNC/traversal/stream đều chạy và qua. Có một cảnh báo dependency TestClient/httpx. SHA256/existence của DB đang dùng, DB demo riêng và WAL/SHM không đổi so với lần review. Chưa merge hoặc xác nhận nghiệm thu nhóm cuối.

## 1. Vì sao dùng manifest

Không copy trực tiếp file `.db` đang ghi: có thể ra bản backup thiếu WAL hoặc hỏng giữa chừng. Script dùng **SQLite backup API**, sau đó ghi manifest hash cho database và từng ảnh. Restore chỉ ghi vào đích sau khi verify toàn bộ.

## 2. Cấu trúc backup

```text
backup_dir/
  manifest.json
  database.sqlite3
  images/
    <đường dẫn tương đối giữ nguyên>
```

Manifest:

```json
{
  "schema_version": 1,
  "kind": "m14_data_backup",
  "created_at": "2026-12-06T10:00:00.000Z",
  "database": {
    "path": "database.sqlite3",
    "sha256": "...",
    "size_bytes": 123456,
    "integrity": "ok",
    "migration": {"alembic_version": "0001_t09", "user_version": 0}
  },
  "images": [
    {"path": "images/ab/cd.jpg", "sha256": "...", "size_bytes": 1234}
  ],
  "counts": {"images": 1, "image_bytes": 1234}
}
```

## 3. Lệnh

```bash
# Backup mới (không ghi đè backup đã có)
python scripts/backup_data.py \
  --db data/app.db \
  --images data/uploads \
  --out backups/2026-12-06

# Chỉ verify
python scripts/backup_data.py --verify backups/2026-12-06

# Verify rồi restore vào thư mục kiểm tra
python scripts/restore_data.py \
  --backup backups/2026-12-06 \
  --target work/restore-check \
  --check-only

# Restore thật; chỉ dùng --force sau khi đã kiểm
python scripts/restore_data.py \
  --backup backups/2026-12-06 \
  --target work/restore-check
```

`--db`, `--images` mặc định là `data/app.db`, `data/uploads`; T09 cần xác nhận đúng đường dẫn.

## 4. An toàn

| Tình huống | Hành vi |
|---|---|
| DB nguồn không tồn tại | `DB_NOT_FOUND`, exit 1 |
| Thư mục ảnh rỗng | `IMAGES_NOT_FOUND` trừ khi `--allow-empty-images` |
| Backup đích đã có dữ liệu | `BACKUP_EXISTS`, không ghi đè |
| Manifest có path `../` hoặc absolute | `MANIFEST_INVALID`, dừng |
| Ảnh sai kích thước/hash | `SIZE_MISMATCH` / `HASH_MISMATCH`, dừng |
| Database backup hỏng | `BACKUP_INVALID` qua `PRAGMA integrity_check` |
| Migration version lệch manifest | `BACKUP_INVALID` |
| Đích restore đang có dữ liệu | `TARGET_NOT_EMPTY` nếu không `--force` |
| Restore lỗi giữa chừng | Xóa thư mục tạm; giữ/khôi phục đích cũ |

Restore ghi vào thư mục tạm cùng ổ, verify hash/integrity, rồi đổi tên atomically. Không sửa backup gốc. Không restore đè database đang chạy nếu chưa dừng app.

## 5. Việc cần Minh xác nhận

- [ ] Đường dẫn thật của SQLite và `UPLOAD_DIR`.
- [ ] Tên bảng migration (`alembic_version`) và cách đọc version.
- [ ] `attachments.storage_key` map thẳng vào `images/` hay có prefix khác.
- [ ] Quy trình dừng app trước restore; backup có cần audit/khóa không.
- [ ] Có cần backup `data/cases/seed_cases.json` hoặc file cấu hình không (hiện chỉ DB + ảnh).

## 6. Test

```bash
python -m unittest discover -s tests -p "test_backup_restore.py" -v
```

16 test:

- Backup DB + ảnh + manifest; migration `alembic_version`.
- Backup khi WAL chưa checkpoint vẫn thấy dữ liệu mới.
- Verify bắt ảnh/DB bị sửa hoặc sai kích thước/hash.
- Restore trả DB + ảnh đúng bytes; không sửa backup.
- Từ chối đích không rỗng; `--force` ghi đè; `--check-only` không ghi.
- Manifest path traversal; counts sai; backup đích đã tồn tại; ảnh rỗng.
- CLI exit code và output JSON.

## 7. Checklist T22

- [x] Backup API + manifest hash + migration.
- [x] Restore verify-then-swap, chặn path traversal/ghi đè.
- [x] 16 test + CLI.
- [ ] Chạy trên DB/ảnh thật sau T09.
- [ ] Kiểm quyền/version/export beta (TC04/TC06/TC07) cùng Hòa/Minh.
- [ ] Evidence TC11: trước/sau restore, case/release/ảnh/hash.
- [ ] Minh review T22 (dự kiến, chưa xác nhận).

Chỉ đánh dấu T22 Done sau khi có kết quả thật trên database beta và evidence TC11.
