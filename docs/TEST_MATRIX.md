# Ma trận kiểm thử beta của Văn

## Cập nhật 10/12/2026 — kiểm trình duyệt sau PR #19

Đã kiểm code `792be3b` trên nhánh `van`, dùng DB/ảnh/tài khoản QA riêng. Bốn nhóm TC04/TC06/TC07/TC11 đã có bằng chứng tự kiểm: quyền và CSRF bằng request thật trong browser; review/cập nhật revision qua form; v1/v1.1, export từ nút UI; backup/restore và đăng nhập/tải lại file trên app restore. Bước tạo/publish release dùng API thật trong phiên reviewer vì chưa có UI tương ứng. Không ghi nghiệm thu hoàn toàn qua UI.

Toàn suite đợt QA ban đầu: **330 passed, 71 subtests passed**. Sau sửa T22-B01 (lọc release/project) và T22-N01 (favicon): **332 passed, 71 subtests passed**, một cảnh báo dependency. Browser retest desktop/mobile xác nhận các query lọc 200, favicon 200, không tràn ngang hoặc lỗi console. Chi tiết và bằng chứng trước/sau ở T22_BROWSER_QA.md. Chưa ghi T22 Done hoặc approval của Minh/Hòa/Tùng, chưa cập nhật tab nghiệm thu.

Review PR #20 bổ sung chặn draft trong case filter và chuẩn hóa state khi projects tải thiếu: **335 passed, 71 subtests passed** trên bản cuối; ba ca mới FAIL trước sửa/PASS sau sửa, browser xác nhận draft vẫn xem được ở Guideline và export published hoạt động. Kết quả không thay approval độc lập.

Chi tiết kết quả, lỗi, giới hạn và danh mục evidence ở [T22_BROWSER_QA.md](T22_BROWSER_QA.md). Evidence bàn giao: `M14_Project_Reports/evidence/2026-12-10/van-t22-browser-792be3b/` ngoài repo. Các ghi nhận ngày 08/12 dưới đây là lịch sử, không thay trạng thái hiện tại.

## Bản chuẩn bị 08/12/2026 (lịch sử)


Cập nhật chuẩn bị ngày 08/12/2026 cho mốc 10/12. Code đã kiểm: `92aa87cf3e794b187f046eceb387e68d909597ea` trên `van`; `product` đang ở `90eeb08`. PR #12 đã sẵn sàng review, chưa merge hoặc được reviewer xác nhận.

## Kết quả đã chạy

| Phần kiểm | Kết quả thực tế | Phạm vi |
|---|---|---|
| Auth API và session | 13 test SQLite/Argon2/cookie thật qua | Login/me/logout, restart, CSRF/Origin, hết hạn/thu hồi/khóa user, role server và cookie HTTPS |
| Trang đăng nhập của Văn | Qua kiểm bằng Chromium desktop và 390 × 844 | Sai mật khẩu, đăng nhập, reload còn phiên, logout; cookie session không đọc được từ JS, storage không giữ token |
| Case API có auth | Qua test tạo case với ảnh và đọc lại sau restart | Không dùng identity header test trong các test auth tích hợp |
| Backup/restore app T22 | 1 test tích hợp mới qua | Dùng nguyên CLI Tùng trên SQLite migration `0002_t17`; case/ảnh/auth đọc lại được; schema và SHA256 ảnh giữ đúng |
| Chặn backup hỏng/ghi đè | Qua cùng test tích hợp | Restore vào đích có dữ liệu bị từ chối; sửa hỏng ảnh backup thì không tạo đích restore |
| Toàn bộ test repo | 223 test và 71 subtest qua | Bao gồm test pre-work/fixture của nhóm; không thay nghiệm thu UI/review/export |
| Kiểm bổ sung | Ruff file Python của Văn, Node syntax JS auth, pip check, diff check đều qua | Không sửa code review/export/UI nghiệp vụ của thành viên khác |

Dữ liệu QA là DB tạm, tài khoản cấp rõ ràng và ảnh do test tạo; không phải pilot hay chứng minh ba job/frame CVAT tồn tại. Backup/restore hiện chưa có release đã publish từ review thật để đối chiếu snapshot guideline.

## Đối chiếu nghiệm thu

| TC | Trạng thái đợt này | Đầu vào còn chờ |
|---|---|---|
| TC01 | Đã kiểm phần API/auth/lưu ảnh; chờ UI tích hợp | Hòa T08 gọi multipart/DTO thật, chạy luồng bằng trình duyệt |
| TC02 | Các test backend hiện có qua; chưa nghiệm thu tìm/lọc trên UI | Hòa T14 và dữ liệu 30 case được import/review theo bàn giao |
| TC03 | Chưa nghiệm thu | Tùng T07: ba link CVAT thật và evidence mở đúng job/frame |
| TC04 | Auth và dependency role đã kiểm; chờ route review thật | Tùng T10 nối repository DB, dùng auth chung; reviewer khác tác giả kiểm lại |
| TC05 | Chưa kiểm tranh chấp trên API/DB review thật | Tùng T10 cùng route/repository và bước chạy đồng thời |
| TC06 | Test backend T17 qua với revision fixture; chờ luồng thực | Tùng T10 tạo revision bằng review thật; Hòa T19 lịch sử/chọn bản |
| TC07 | Test renderer/pre-work qua; chờ API/UI export | Tùng T18 nối snapshot/bytes vào DB, Hòa kiểm file và nút export T19 |
| TC08–TC10 | Chưa kiểm API/dashboard thật | Vũ T20/T21 và log kiểm có mẫu số; không dùng số giả |
| TC11 | Đã kiểm case/ảnh/auth/schema trên DB app đã migration | Bổ sung snapshot release khi T10/T18/T19 có đầu vào; Minh review T22 dự kiến |
| TC12 | Chưa đo | Log pilot thật từ Vũ; ngoài phạm vi kiểm độc lập hiện tại |

“Test qua” là kết quả kỹ thuật đã chạy; chưa đánh dấu các TC hoặc T22 Done vì còn phần phụ thuộc và review độc lập. Ba cảnh báo deprecation hiện có từ Starlette/httpx và model review được giữ nguyên.

## Evidence và cách chạy lại

- `tests/test_auth_integration.py`: auth/case/release permission bằng cookie thật.
- `tests/test_beta_restore_integration.py`: chạy CLI backup/verify/check-only/restore, mở lại app và so dữ liệu/ảnh/schema, chặn backup lỗi.
- `tests/test_releases.py`: backend T17, dùng fixture tạo revision, không phải route review thật.
- Evidence riêng: `M14_Project_Reports/evidence/10-12-2026/prep-08-12/` cạnh repo, gồm `pytest.txt`, `runtime-gates.json`, `browser-qa.json` và ảnh auth. Không commit DB/cookie/password hoặc báo cáo mentor vào repo.

```bash
.venv/bin/python -m pytest -q
.venv/bin/python -m pytest -q tests/test_auth_integration.py tests/test_beta_restore_integration.py
```

Ma trận nghiệm thu cuối T30 của Tùng ở `T30_TEST_MATRIX.md` được giữ nguyên. Chưa điền kết quả nghiệm thu hoặc review thay người khác.
