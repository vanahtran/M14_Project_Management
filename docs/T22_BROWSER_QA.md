# T22 — Kiểm trình duyệt, quyền, version, export và restore

## Review PR #20 trước khi merge — 10/12/2026

Codex tự review theo yêu cầu Văn được merge nếu đạt; không ghi approval của Minh/Tùng/Hòa. Đầu PR kiểm ban đầu: `4fda014`, base product `792be3b`.

Phát hiện và sửa thêm hai nhánh lỗi trong bộ lọc: (1) reviewer có thể chọn draft trong Kho Case, API trả 409 RELEASE_NOT_PUBLISHED; (2) khi projects tải thiếu, chọn release hoặc quay lại màn danh sách có thể giữ project ID đang lọc nhưng dropdown hiện trống/Tất cả. Bộ lọc nay chỉ nhận published; release có project chưa tải được bị disabled với thông báo rõ. State cũ được chuẩn hóa trước khi query để tránh bộ lọc ẩn. Màn Guideline vẫn đọc được draft, API draft/publish không đổi.

Ba ca hồi quy mới FAIL trên `4fda014`, PASS sau sửa: draft trong case filter, chọn release thiếu project và quay lại list khi options dự án thiếu. Fixture test UI cũ được bổ sung project_id/status đúng DTO backend, giữ nguyên các assert. Browser với session reviewer thật xác nhận published filter 200, case filter không chứa draft, guideline vẫn có draft và export MD/PDF/favicon đều 200. Kiểm DOM native có mô phỏng projects tải thiếu: project/release nhìn thấy và state gửi đi đều về Tất cả, giữ nguyên từ khóa.

Toàn suite bản cuối: **335 passed, 71 subtests passed**, một cảnh báo dependency TestClient/httpx. Ruff hai file test sửa, Node syntax search/cases và diff check đạt. Đối chiếu Git xác nhận backend/schema/auth/review/export/reuse/metrics, adapter API và các module guideline/history/dashboard/app của nhóm không đổi. Chưa phát hiện lỗi chặn còn lại trong phạm vi PR sau sửa; giữ giới hạn T22/pilot/máy khác đã ghi bên dưới.

Evidence review: `M14_Project_Reports/evidence/2026-12-10/van-pr20-review/`, gồm ảnh/JSON trước-sau và log 3 test FAIL trước sửa/toàn suite sau sửa. Đây là kết quả tự rà kỹ thuật, không tự đổi trạng thái task hay tab nghiệm thu.


## Cập nhật sửa T22-B01/T22-N01 — 10/12/2026

Theo yêu cầu Văn, sửa trên `van`: chọn release tự đồng bộ project của release và scope=all; đổi project hoặc chọn Tất cả sẽ xóa release không tương thích. Xóa số lượng kết quả cũ khi bắt đầu tải để không giữ số cũ lúc lỗi. Thêm favicon.ico M14 và link icon cho home/index/login; giữ nguyên giao diện và backend của nhóm.

Hai test mới FAIL trên product `792be3b` trước sửa, PASS sau sửa. Test event JavaScript dùng release/project DTO thật và gọi lại các query vào API SQLite/auth thật; kiểm chọn version từ Tất cả, đổi project, chọn version thuộc project khác, bỏ version và xóa lọc. Test còn lại kiểm số lượng cũ bị xóa khi tải lỗi.

Chromium headed retest 8 bước desktop/mobile: toàn bộ query HTTP 200, UI project/release khớp; mobile 390×844 có scrollWidth=390 và không có alert lỗi. `/favicon.ico` trả 200 image/x-icon, 17.279 bytes; home/index/login cùng trỏ icon, console phiên ứng dụng không có error/warning. Hình screenshot và favicon đã được mở xem.

Toàn suite sau sửa: **332 passed, 71 subtests passed**, một cảnh báo dependency TestClient/httpx. Ruff test mới, Node syntax search/cases và diff check đạt. Không thay backend auth/review/release/export/reuse, schema hoặc dữ liệu nhóm. T22-B01 và T22-N01 đã qua retest cục bộ; vẫn chờ review độc lập trước khi chốt T22/TC Done.

Evidence retest ngoài repo: `M14_Project_Reports/evidence/2026-12-10/van-t22-filter-favicon-retest/`. Bộ evidence ban đầu giữ nguyên để đối chiếu trước/sau.

## Đợt kiểm ban đầu trên product 792be3b (lịch sử)

Ngày 10/12/2026 (GMT+7). Thực hiện: Codex theo yêu cầu Văn, nhánh `van`. Code kiểm: `792be3b748db07ecf69b81ef924ac443c7c2f09b` (product sau PR #19). Không sửa implementation trong đợt QA này; chỉ bổ sung tài liệu/evidence.

## Kết luận và giới hạn

Bốn nhóm T22 (TC04/TC06/TC07/TC11) đã có bằng chứng tự kiểm kỹ thuật trên máy hiện tại. Chưa ghi T22 Done: còn Minh review theo phân công và bằng chứng nhóm/máy thành viên khác. Lỗi lọc release T14/TC02 được tái hiện trong kiểm bổ sung, chưa sửa và chưa mở issue GitHub.

- Chromium/Chrome headed qua Playwright CLI, hai profile độc lập annotator/reviewer; profile thứ ba kiểm app restore. Desktop 1200×732 và mobile viewport 390×844; không mô phỏng thiết bị cảm ứng.
- Uvicorn cùng code, app nguồn `127.0.0.1:8022`, app restore `127.0.0.1:8023`; APP_ORIGIN tương ứng, schema `0003_t20`, mọi capability bật. DB/ảnh/tài khoản đều là QA riêng.
- Tạo case và approve/cập nhật revision bằng UI thật; list/history/chọn release và tải MD/PDF bằng UI. Tạo draft/publish bằng API thật trong trình duyệt reviewer qua M14Auth/cookie/CSRF, vì app chưa có UI tạo/publish. Không gọi đây là luồng hoàn toàn qua nút UI.
- Ảnh QA tự tạo 1200×800; link CVAT chỉ đúng cấu trúc, không xác minh job/frame tồn tại. Không thay evidence T07/TC03, bộ 30 case hoặc pilot thật.

## Kết quả

| Phần | Kết quả kỹ thuật | Evidence chính |
|---|---|---|
| Tạo case/ảnh/reload | Form thiếu trường báo lỗi; tạo thành công, reload còn case và ảnh 1200px | 02-create-validation.png; 03-annotator-created-reload.png; 04-annotator-ui-state.json |
| TC04 — quyền | Annotator gọi review trực tiếp 403 FORBIDDEN, chưa login 401, reviewer thiếu CSRF 403 CSRF_FAILED; case/version không đổi. Reviewer duyệt qua form thành công. Annotator publish 403 | 05-permissions-annotator.json; 06-permissions-csrf.json; 07-reviewer-approved-v1.png; 26-annotator-publish-denied.json |
| Auth session/logout | Local/session storage rỗng, JS không đọc session cookie; reload giữ login; logout UI rồi phát lại cookie cũ vẫn 401 | 04-annotator-ui-state.json; 42-logout-replay.json; 50-restored-logout.json |
| TC06 — version | r1/v1 → cập nhật r2 qua UI → v1.1. Trước publish v1.1, effective vẫn r1. Sau publish, v1 giữ nguyên items và metadata bất biến; chỉ is_current đổi đúng nghiệp vụ. UI chọn lại v1 hiện r1, lịch sử hiện người/ngày/r2 thay r1 | 08-release-v1-before.json; 10-after-revision-before-publish.json; 11-release-v11-and-v1-after.json; 14-v1-after-v11.png; 16-history-two-revisions.png; 17-snapshot-immutability.json |
| TC07 — export | Tải cả MD/PDF của v1/v1.1 bằng link UI; mỗi PDF 1 trang/1 ảnh nhúng, tiếng Việt và ảnh hiển thị đúng khi render Poppler. MD v1 bytes, PDF text và ảnh render v1 trước/sau v1.1 giống nhau | v1-before.md/pdf; v1-after.md/pdf; v11.md/pdf; 25-pdf-verification.json; *-render-1.png |
| Export lỗi | Release thiếu 404; draft 409 RELEASE_NOT_PUBLISHED; patch published 409 IMMUTABLE_RELEASE; ảnh thiếu hoặc sai hash chặn cả MD/PDF 409 SNAPSHOT_SOURCE_MISSING. Bytes ảnh QA được khôi phục đúng hash sau kiểm | 24-release-export-negatives.json; 27-export-image-negatives.json |
| TC11 — backup/restore | CLI backup/verify/check-only/restore chạy trên DB vừa tạo qua browser. Toàn bộ hàng của 13 bảng khớp trước login vào app restore; integrity ok, FK không lỗi, hash ảnh khớp. Check-only không tạo đích | 28-backup.txt đến 36-restore-verification.json |
| Restore lỗi | Từ chối đích đã có dữ liệu; từ chối đích trùng/con/cha của backup kể cả --force; backup hỏng bị chặn và không tạo đích. Backup nguồn vẫn verify qua | 32-refuse-existing-target.txt; 33-refuse-backup-tree-*.txt; 34-refuse-corrupt-backup.txt; 35-verify-backup-after-negatives.txt |
| Mở app restore | Login reviewer bằng browser mới; case/revision/ảnh, release v1/v1.1 khớp nguồn. Tải MD/PDF qua UI trên app restore; MD bytes, PDF text và bytes ảnh nhúng khớp nguồn. Logout rồi replay cookie cũ 401 | 40-restored-case.png; 41-restored-browser-data.json; 43-restored-browser-comparison.json; 44-restored-guideline-v1.png; restored-v1.md/pdf; restored-v11.md/pdf; 48-restored-export-comparison.json; 50-restored-logout.json |
| Mobile | Kho case và guideline bản cũ sau restore ở 390×844 không tràn ngang (scrollWidth=390), nav cao 44px, chọn bản/export đọc được | 22-mobile-filter.png; 23-mobile-layout.json; 46-restored-mobile-guideline.png; 47-restored-mobile.json |
| Toàn suite | 330 passed, 71 subtests passed; 1 cảnh báo dependency Starlette TestClient/httpx | pytest-full.txt |

## Lỗi và việc cần xử lý

### T22-B01 — Chọn release khi chưa chọn project trả 422

- Phần liên quan: Hòa T14/TC02; phối hợp Minh giữ hợp đồng API.
- Bước tái hiện: đăng nhập → Kho Case → để Dự án = Tất cả dự án → chọn T22-v1 tại bộ lọc phiên bản.
- Thực tế: UI gọi `/api/cases?release_id=1&page=1&page_size=20`; backend trả 422 VALIDATION_ERROR, message `release_id cần project_id và scope=all.`. Danh sách chuyển sang lỗi, dòng tổng số vẫn còn số cũ.
- Kỳ vọng: UI ràng buộc release với project tương ứng hoặc yêu cầu chọn project trước; không gửi tổ hợp filter bất hợp lệ.
- Cách tránh tạm thời đã kiểm: chọn T22 Browser QA (project 1) rồi chọn release; API 200 và UI hiện đúng case.
- Evidence: 18-bug-release-filter-no-project.png, 19-bug-release-filter.json, 20-filter-project-workaround.png, 21-filter-project-workaround.json.
- Mức tác động: lỗi chức năng nhánh lọc version, có cách tránh; không thấy làm sai snapshot/export/restore trong các ca đã kiểm. Chưa sửa trong đợt QA.

### T22-N01 — Thiếu favicon (nhẹ)

Console có `GET /favicon.ico` 404; không chặn luồng chính. Các 401/403/404/409 còn lại trong network/console là ca kiểm âm có chủ ý, không tính là lỗi JS ứng dụng.

### Giới hạn UI đã ghi nhận

Tạo/phát hành release hiện cần API; không có nút UI tương ứng. Không chia lại task hoặc tự mở rộng phạm vi triển khai. Luồng request_info → sửa/resubmit, reuse/pilot và TC01–TC12 đầy đủ không được nghiệm thu trong lần T22 này.

## Nơi lưu evidence và bước tiếp

Evidence riêng ngoài repo: `M14_Project_Reports/evidence/2026-12-10/van-t22-browser-792be3b/`, chứa ảnh, JSON response đã chọn, network/console, MD/PDF, kết quả restore và log test. Không sao chép DB, cookie, password, profile hoặc trace xác thực vào bộ evidence bàn giao. Bản tạm trong repo nằm dưới `output/playwright/t22-20261210-browser/` đã gitignore; runtime chỉ dùng cho QA.

1. Minh review T22; Hòa đối chiếu file export theo phân công T18/TC07.
2. Hòa nhận bước tái hiện T22-B01; sửa và retest trước khi đóng TC02. Chưa mở issue hay gửi tin thay người dùng.
3. Văn cập nhật tab Nghiem thu/Cong viec sau review thật. Lần này chưa sửa bảng chung, chưa đánh dấu Done hoặc ghi approval thay thành viên.
4. Tùng tiếp tục T07/T12 và nghiệm thu máy khác; pilot thật theo Vũ. Kết quả này không thay T30/T32.
