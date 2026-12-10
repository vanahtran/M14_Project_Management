# Kiểm thử

## T22 — đường dẫn Windows và restore đủ snapshot

Chạy `python -m pytest -q tests/test_t22_path_regressions.py tests/test_t22_restore_integration.py tests/test_backup_restore.py`. Manifest database/image và tên đích restore có drive/UNC/traversal/NTFS stream bị chặn; tên tương đối lồng hợp lệ vẫn restore được. Một ca symlink có thể skip trên Windows thiếu quyền tạo link. Test tích hợp tạo r1/r2, publish v1/v1.1 qua auth thật rồi backup/restore, so toàn bộ bảng và snapshot/Markdown/ảnh, kiểm PDF và quyền/CSRF/logout. Mặc định evidence JSON nằm trong tmp_path; có thể đặt `M14_T22_EVIDENCE_DIR` tới thư mục evidence đã tạo để giữ kết quả. Không trỏ biến này hoặc DATABASE_URL tới DB đang dùng.

## Hồi quy reuse/metrics từ PR #15

`tests/test_reuse_regressions.py` có 19 ca chạy bằng SQLite/ảnh tạm, login cookie/CSRF/Origin thật, approve và publish qua API. Kiểm participant mapping (kể cả reviewer ghi hộ), demo/pilot, CVAT allowlist rỗng/custom, hai request đồng thời cùng payload hoặc khác metadata, release đổi giữa validation/insert, retry sau publish, audit lỗi rollback và upgrade DB T17 có dữ liệu. Hai ca bổ sung từ review PR #18 buộc request khác ghi event rồi publish giữa lần đọc duplicate đầu và lần kiểm current release: payload giống trả 200, metadata khác trả đúng 409 DUPLICATE_CONFLICT, chỉ một event/audit.

`tests/test_dashboard_regressions.py` chạy JS dashboard thật bằng Node với phản hồi đảo thứ tự; bốn tổ hợp thành công/lỗi kiểm request cũ không ghi đè kết quả hoặc lỗi của bộ lọc mới. Nếu thiếu Node thì các ca JS được skip. Chạy `.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_reuse_regressions.py tests/test_reuse_metrics.py tests/test_dashboard_regressions.py`; toàn suite cần `$env:PYTHONUTF8 = '1'` trên Windows. Xem [bàn giao tích hợp](../docs/T20_INTEGRATION_HANDOFF.md).

## Import seed vào SQLite

`tests/test_seed_import.py` kiểm importer với bộ 30 case thật và DB/ảnh tạm: chống trùng, preview không ghi, conflict không overwrite, bảo toàn case đã sửa/duyệt, hai importer đồng thời, rollback khi copy/commit lỗi, CVAT pending, reference_notes theo quyền, CLI JSON/exit code và lỗi source/user/schema/project. Chạy `.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_seed_import.py tests/test_seed_data.py`; hướng dẫn ở [SEED_IMPORT.md](../docs/SEED_IMPORT.md).

## Hồi quy review/export từ PR #14

`tests/test_review_export_regressions.py` có 10 test DB/auth/ảnh thật: approve lần đầu và cập nhật revision bị chặn khi ảnh mất hoặc sai hash; kiểm cả ảnh thứ hai và hash sai dù size giữ nguyên; resubmit rollback nhưng vẫn cho reject; Markdown/PDF dùng custom CVAT allowlist từ Settings khi env khác. Chạy `.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_review_export_regressions.py`. Trên Windows đặt `$env:PYTHONUTF8 = '1'` khi chạy suite chung có subprocess backup.

## T17 — guideline release trên SQLite thật

Sau tích hợp product: chạy thêm `tests/test_t17_integration.py` cho publish v1/v1.1 bằng cookie/CSRF/Origin thật của auth Văn và snapshot gửi vào renderer Markdown/PDF của Tùng. Trên Windows đặt `$env:PYTHONUTF8 = '1'` trước suite chung để subprocess công cụ backup cũng in/đọc tiếng Việt bằng UTF-8; `-X utf8` chỉ trên Python cha không truyền chế độ đó cho tiến trình con. Kết quả/phạm vi ở [biên bản rà T17](../docs/T17_POST_INTEGRATION_REVIEW.md).

Chạy `.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_releases.py` từ gốc repo (44 test), hoặc `pytest -q` cho cả T09/T17 và các unittest cũ. Xem [bàn giao T17](../docs/T17_HANDOFF.md).

T17 kiểm v1 → r2 → v1.1, snapshot/export cũ bất biến sau khi đổi dữ liệu live, restart, role/CSRF, patch/publish CAS, hai người publish đồng thời, ảnh thiếu/hash sai và audit lỗi rollback, xác nhận case bị bỏ, tìm/lọc/phân trang snapshot qua nhiều project, trigger DB, upgrade T09 có dữ liệu và health từ chối schema cũ. Fixture approve chỉ tạo model bàn giao T09; không thay bằng chứng route review/auth/UI thật. Export kiểm renderer Markdown của Tùng; không có route hoặc PDF T18 mới trong T17.

Đặt kiểm thử luồng tạo–duyệt–tìm, phân quyền, phiên bản và export tại đây; kiểm thử gắn với framework có thể nằm cạnh module tương ứng trong `src/`.

Ưu tiên kiểm tra annotator không tự duyệt qua API, phiên bản cũ không bị sửa và export đúng snapshot. Bổ sung lệnh chạy vào GUIDE.md khi có bộ kiểm thử. Hiện có test cho state machine review T10, validator CVAT, seed dry-run T12, export T18, backup/restore T22 và công cụ kiểm tra kế hoạch của Văn:

```bash
python3 -m unittest discover -s tests -p 'test_auth_service.py' -v
python3 -m unittest discover -s tests -p 'test_reviews.py' -v
python3 -m unittest discover -s tests -p 'test_cvat_url.py' -v
python3 -m unittest discover -s tests -p 'test_cvat_links.py' -v
python3 -m unittest discover -s tests -p 'test_seed_data.py' -v
python3 -m unittest discover -s tests -p 'test_exports.py' -v
python3 -m unittest discover -s tests -p 'test_backup_restore.py' -v
python3 -m unittest discover -s tests -p 'test_check_week1.py' -v
python3 -m unittest discover -s tests -v
```

Test auth kiểm workflow/route với adapter mẫu, chưa thay nghiệm thu app với database/session thật. Test T10 không cần FastAPI/DB/session; test T12 không ghi DB; test T18 dùng snapshot mẫu; test T22 dùng SQLite/ảnh tạm. Test T07 cần Node.js vì chạy trực tiếp `src/frontend/js/cvat-link.js`; nếu thiếu Node, nhóm test này được skip. Test kiểm tra việc phát hiện tự review, dependency sai/vòng lặp và tránh tính file rỗng là đầu ra. Kết quả không thay TC01–TC12 của ứng dụng.

## T09 — API và database thật trong môi trường test

Cài `src/backend/requirements-dev.txt`, rồi từ gốc repo:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m pytest -q
.\.venv\Scripts\python.exe -X utf8 -m pytest tests/test_cases.py tests/test_t09_boundaries.py -q
```

pytest chạy cả các unittest cũ và test T09. Fixture cấp DB/ảnh tạm riêng qua Alembic, không dùng DB app-data hoặc cấu hình dữ liệu thật. Identity/CSRF trong conftest chỉ dùng cho test, không phải auth app triển khai. Các ca kiểm dùng bytes ảnh thật, restart app, search/filter, quyền owner, tranh chấp version, file/DB rollback và migration. Trên Windows, `-X utf8` và dev dependency tzdata giúp các test kế hoạch cũ đọc tiếng Việt/múi giờ nhất quán. Không sửa module/test pre-work của thành viên khác để làm test qua.
