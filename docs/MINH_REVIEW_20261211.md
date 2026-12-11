# Minh — kiểm và bàn giao theo phân công lead 11/12

Cơ sở `product` c60592f (sau PR #22/#23), nhánh minh đồng bộ không xung đột. Codex thực hiện theo yêu cầu Minh; không thay approval của Hòa/Tùng/Văn và không merge PR trong lần này.

## T09/T17 — Hòa và Tùng nhận review

Các endpoint và payload chuẩn ở API.md; tài liệu gốc T09_HANDOFF.md/T17_HANDOFF.md giữ lịch sử, không dùng trạng thái cũ làm kết luận hiện tại. App tích hợp dùng migration 0003_t20 và auth Văn, review/export Tùng, reuse/metrics Vũ; không đăng ký lại auth/router riêng.

| Cần xác nhận | API / bằng chứng tự động |
|---|---|
| Case/ảnh lưu bền sau restart | test_cases.py, test_auth_integration.py: tạo multipart bằng bytes ảnh thật, đọc lại DB/ảnh sau restart |
| Lọc đúng project/tag/status/release | test_cases.py, test_releases.py, test_release_filter_regressions.py: filter kết hợp, release phải đúng project/scope, draft không lộ annotator |
| v1 bất biến sau v1.1 | test_releases.py, test_t17_integration.py, test_pr19_ui_integration.py: phát hành bản mới, giữ snapshot/revision cũ; UI render nested DTO thực |
| Điểm ghép Tùng | review tạo revision cùng transaction/audit; export lấy release ID/snapshot/ảnh cố định, không đọc quyết định live thay bản cũ |

Hòa nhận review T09/UI, Tùng nhận review T17 theo phân công; kết quả bên dưới là tự kiểm, không ghi thay chữ ký của họ.

### Cách nhận và chạy lại

Checkout commit head PR #24, cài `src/backend/requirements-dev.txt` trong venv. Từ gốc repo trên PowerShell:

```powershell
$env:PYTHONUTF8 = '1'
# Giá trị mặc định cách ly; fixture tự tạo SQLite/ảnh tạm.
$env:DATABASE_URL = 'sqlite:///' + (Join-Path $env:TEMP 'm14-review-unused.db').Replace('\','/')
$reviewEvidence = Join-Path $env:TEMP 'm14-review-evidence'
New-Item -ItemType Directory -Force -Path $reviewEvidence | Out-Null
$env:M14_TC05_EVIDENCE_DIR = $reviewEvidence
$env:M14_T22_EVIDENCE_DIR = $reviewEvidence
.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_t10_t18_integration.py::test_concurrent_reviews_only_one_revision tests/test_t22_restore_integration.py tests/test_cases.py tests/test_releases.py tests/test_t17_integration.py tests/test_pr19_ui_integration.py tests/test_release_filter_regressions.py --junitxml="$reviewEvidence/junit.xml"
```

Node.js cần có để các test UI chạy; kiểm skip trong log, không coi skip là pass. Hai biến evidence ghi JSON tổng hợp, không ghi cookie/password/hash session, database hoặc ảnh test vào repo. Test login sử dụng user fixture, không dùng account nhóm. Sau chạy, bỏ các biến cấu hình khỏi shell riêng nếu tiếp tục chạy app với cấu hình khác.

TC05 kỳ vọng hai response 201/409, case resolved/row_version=2, một review và một revision. TC11 kỳ vọng 13 bảng giống trước login, hai release/hai revision/release items, ảnh cùng SHA256, Markdown giống bytes, PDF thành công, FK rỗng và integrity ok. Xem [evidence đã lọc trong repo](evidence/minh-pr24/README.md); log đầy đủ giữ ngoài repo. Đây là nghiệm thu kỹ thuật tự động, không thay TC trên trình duyệt/máy nhóm.

Checklist nhận review (chưa đánh dấu thay thành viên):

- [ ] Hòa chạy case/restart/filter và UI DTO trên commit được chọn, ghi actual/expected, môi trường và link log.
- [ ] Tùng chạy v1 → v1.1, kiểm v1 cũ/export cũ và TC05/TC11; xác nhận hoặc ghi lỗi theo task.
- [ ] Văn xác nhận đường dẫn DB demo nhóm, tổng hợp evidence vào bảng chung và điều phối nghiệm thu; không dùng DB riêng Minh như bằng chứng triển khai máy nhóm.

## Review tích hợp theo ảnh phân công

| Phần | Đã kiểm bằng test trên bản tích hợp |
|---|---|
| T08/T19 | JS frontend thật chạy Node với DTO từ API/auth/review/publish thật: danh sách/filter/history, nested snapshot, ảnh và quyền thao tác. Các regression release/project của Văn được chạy lại |
| T15 | Cookie/session/CSRF/Origin, role lấy DB, expiry/revoke/inactive/forged session, logout/replay, HTTPS cookie và không có user mặc định |
| TC05 | test_concurrent_reviews_only_one_revision: hai reviewer cùng expected_version, một 201/một 409, DB chỉ một review/revision và row_version tăng một |
| T22/TC11 | test_t22_restore_integration: tạo r1/r2 → publish v1/v1.1 → backup/verify/check-only/restore vào thư mục tạm; đối chiếu toàn bộ 13 bảng, snapshots/Markdown/bytes ảnh, PDF, current pointer, FK/integrity, auth/quyền/logout và reuse dedupe |

Không chạy migration hoặc restore trên DB đang dùng. DATABASE_URL mặc định của tiến trình test trỏ Temp; fixture tạo DB/ảnh riêng. Evidence riêng ngoài repo: `M14_Project_Reports/evidence/2026-12-11/minh-integrated-review/`, gồm full-suite.txt, junit.xml, restore-result.json, seed-check.json và protected-db.json.

Không có visual retest browser mới trong lần này; evidence UI trực quan của Văn ở T22_BROWSER_QA.md/VAN_CLOSEOUT_REVIEW.md là nguồn đối chiếu, không đổi người thực hiện sang Minh. Kết quả Node/API không thay nghiệm thu thao tác trình duyệt trên máy khác.

Kết quả chạy lại: **340 passed, 1 skipped, 71 subtests passed**; một cảnh báo dependency TestClient/httpx. Ca skip là symlink không được Windows cho tạo; test drive/UNC/traversal và restore thực đều chạy. Không phát hiện lỗi mới cần sửa trong phạm vi đã kiểm. Số 341 của Văn trên môi trường khác gồm ca symlink chạy được; không gộp skipped thành passed.

## T28 và phần chưa thể chốt

**Cập nhật tự review 12/12:** sau mốc biên bản gốc, Minh yêu cầu diễn tập thay phần Vũ và tự review phạm vi Văn/Hòa/Tùng. Đã tái hiện/sửa T28-R01: reuse không được liên kết attempt của scene khác; hồi quy kiểm 422/không ghi audit/event/không tăng reuse, control đúng scene 201 → 200 dedupe → 409 metadata conflict và CSRF 403. Xem [phiếu lỗi và kết quả](T28_TECHNICAL_REHEARSAL.md). Đủ phần code/evidence để bàn giao bản sửa kỹ thuật; không tuyên bố đã hoàn thành T26/T29 người thật, T30/T32/máy nhóm hoặc approval của thành viên. Đoạn chờ đầu vào dưới đây là trạng thái trước diễn tập, chỉ còn áp dụng cho lỗi mới từ pilot thật.

Repo hiện không có GitHub issue hoặc raw log lỗi pilot giao Minh; PR #22 cập nhật câu hỏi/gold/nguồn là chuẩn bị protocol, không phải kết quả T26. T28 chờ lỗi pilot có bước tái hiện, actor/role, expected/actual và commit; khi có mới sửa dữ liệu/quyền và thêm regression, bảo toàn snapshot cũ. Không tạo kết quả pilot hoặc tự đánh dấu T28 Done.

Bản demo 30 case riêng ở schema hiện hành đã bàn giao trong MINH_FINAL_HANDOFF.md; cần Văn xác nhận DB nhóm dùng, Tùng cung cấp CVAT thật và reviewer khác owner duyệt. Không tự duyệt hoặc đổi dữ liệu demo thành pilot để vượt gate. Lần này không sửa Google Sheets, không gửi tin cho thành viên và không tạo approval GitHub thay người.
