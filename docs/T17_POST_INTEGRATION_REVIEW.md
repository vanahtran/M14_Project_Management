# T17 — Rà soát sau tích hợp product

Ngày 09/12/2026 · Thực hiện: Codex theo yêu cầu Minh được tự review T17. Đây là kết quả rà soát kỹ thuật của Codex, không ghi tên/approval của Tùng và không thay xác nhận nghiệm thu luồng UI nhóm.

## Mốc đã kiểm

- Nhánh `minh` từ `af5835b` đã fast-forward lên `product` tại `3f06d4e` (PR #12 của Văn đã merge), không có xung đột.
- Giữ nguyên tất cả implementation auth Văn, review/export Tùng và reuse/metrics Vũ. Phần bổ sung của đợt này chỉ là test tích hợp và tài liệu kết quả rà soát; không thay schema hoặc code chạy ứng dụng.
- T17 được rà: `models.py`, migration `0002_t17`, `release_schemas.py`, `routes/releases.py`, `services/release_service.py`, điểm nối case DTO/search, auth dependencies chung và input của renderer Tùng.

## Kết quả rà code

Chưa phát hiện lỗi chặn T17 trong phạm vi và các tình huống đã kiểm. Các điểm đã đối chiếu:

| Phần | Bằng chứng và giới hạn |
|---|---|
| Quyền và CSRF | Route draft/ghi dùng reviewer dependency chung; cookie/CSRF/Origin do auth của Văn xác minh. Annotator và CSRF/Origin sai bị chặn; không tin header tự khai role/user. |
| Publish đồng thời | CAS draft là thao tác ghi đầu tiên, sau đó kiểm current pointer và revision mới nhất; hai publisher chỉ một thành công. Pointer/first_usable_at/audit cùng transaction; lỗi ảnh hoặc audit rollback. |
| Bất biến | Trigger giữ nguyên published release/items và revision/history; v1 → r2 → v1.1 không thay v1. Tên người/project được giữ trong snapshot; first_usable_at không ghi lại. |
| Tra cứu | Effective dùng release IDs được chốt cho một response; count/page/decision không trộn bản khi pointer chuyển. Historical tìm/filter/sort từ snapshot, không đọc nội dung case live. |
| Snapshot và file | Chọn revision rõ ràng, cùng project, không trùng case; kiểm approved event và ảnh ID/case/hash/size thật. Whitelist loại reference_notes/import_metadata/credentials/storage_key khỏi snapshot công khai. |
| Migration | Nâng DB T09 có dữ liệu, FK và trigger cũ vẫn đúng; current pointer có FK + trigger cùng project/published. Không dùng create_all hoặc tắt FK; downgrade có release bị chặn. |
| Ghép export | ReleaseDetail thật từ API T17 được renderer Markdown/PDF hiện có của Tùng nhận; ảnh thật được kiểm hash, PDF có font và ảnh nhúng. Chưa phải route export production. |

## Test tích hợp bổ sung

[test_t17_integration.py](../tests/test_t17_integration.py) dùng SQLite đã migration, tài khoản Argon2 và cookie/CSRF/Origin thật từ auth Văn, không inject callback hoặc header identity test. Luồng kiểm:

1. Annotator tạo case/upload ảnh; reviewer tạo draft.
2. Annotator publish và reviewer gửi sai CSRF/Origin đều 403, draft không đổi.
3. Reviewer publish v1; kiểm source bytes và renderer Markdown/PDF của Tùng nhận snapshot thật.
4. Revision r2 chưa publish không thay thư viện effective; publish v1.1 liên kết revision trước.
5. Đổi tên user/project không đổi snapshot/attribution/Markdown v1; restart app vẫn đọc đúng release và effective decision bằng session đã lưu.

Revision setup dùng fixture model T09/T10 (`approve_fixture`) vì concrete repository/route review chưa được đăng ký trong app tại commit rà soát. Không gọi fixture đó là luồng review thật, không tự nối lại router auth tổng của Tùng. Health với APP_ORIGIN hợp lệ báo auth/releases=true, reviews/exports/reuse/metrics=false đúng trạng thái tích hợp tại commit `d5fe0da`. Nhánh `tung` sau đó đã bật review/export; xem cập nhật cuối tài liệu.

## Cách chạy trên Windows

```powershell
.\.venv\Scripts\python.exe -m pip install -r src/backend/requirements-dev.txt -r src/backend/requirements-tung.txt
$env:PYTHONUTF8 = '1'
.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_releases.py tests/test_t17_integration.py
.\.venv\Scripts\python.exe -X utf8 -m pytest -q
.\.venv\Scripts\python.exe -m pip check
```

Lần chạy đầu chỉ có `-X utf8` ở Python cha: T17 44/44 qua; suite chung 222 qua, 1 lỗi ở subprocess `backup_data.py --verify` in tiếng Việt bằng cp1252. Chạy với `PYTHONUTF8=1` truyền xuống tiến trình con khắc phục lỗi môi trường này, không sửa code backup hoặc test của Văn/Tùng. Test dùng DB/ảnh/tài khoản tạm, không chạy migration trên DB app-data thật.

Kết quả cuối trên Windows: **224 test passed, 71 subtests passed**; gồm 44 test T17 có sẵn và 1 test tích hợp T17 mới. Ruff trên 7 file Python thuộc phần T17 đã rà (gồm test mới), `git diff --check` và `pip check` đạt. Còn 3 cảnh báo deprecation hiện có của Starlette TestClient/httpx và Config Pydantic trong router review; không thay module của nhóm để loại cảnh báo.

## Phần còn chờ tích hợp nhóm

- Review T10: concrete SQLite repository/transaction/CAS và route review/history/resubmit do Tùng nối — **đã có trong `product`** qua PR #14, với DB/auth/cookie/CSRF thật và test đồng thời hai reviewer.
- Export T18: concrete snapshot/bytes repository và route Markdown/PDF được đăng ký với auth chung — **đã có trong `product`** qua PR #14; test ở đây chỉ chứng minh tương thích renderer.
- Hòa ghép UI nghiệp vụ với API thật; Vũ ghép reuse/metrics. T17 không tự bật các capability này.
- TC06 qua UI/máy thành viên khác và nghiệm thu đầy đủ còn cần bằng chứng nhóm. Kết quả backend không tự chuyển trạng thái các task của thành viên sang Done.

## Cập nhật 09/12/2026 — nhánh `tung`

Sau mốc rà soát, nhánh `tung` nối thêm:

- `services/review_repository.py` + `services/sqlite_export_repository.py` dùng model T09/T17, không sửa `models.py`/`auth.py`.
- `integration.py` đăng ký review/history/resubmit và export trong `create_app`, dùng `get_current_user`/`require_csrf` chung; không đăng ký lại auth.
- `/api/health` với `APP_ORIGIN` hợp lệ báo `reviews=true`, `exports=true`; reuse/metrics vẫn false.
- `tests/test_t10_t18_integration.py` kiểm DB migrated, tài khoản Argon2, cookie/CSRF/Origin thật, approve/request_info/reject/history/resubmit, hai reviewer đồng thời, export Markdown/PDF, draft 409, ảnh thiếu/hash sai 409 và snapshot không đọc dữ liệu live.

Lần chạy trên Windows ngày 09/12/2026: **227 passed, 71 subtests passed**; Ruff
trên các file thay đổi và `git diff --check` đạt. Đây là bằng chứng backend cục
bộ, **không** thay evidence TC04/TC05/TC07 trên UI/máy nhóm hoặc xác nhận của
reviewer.
