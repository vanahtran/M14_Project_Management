# T28 — diễn tập kỹ thuật và tự review liên phần

11/12/2026 · Codex theo yêu cầu Minh chạy thay phần diễn tập Vũ và tự review các phạm vi Văn/Hòa/Tùng. Không phải approval GitHub từ các tài khoản thành viên. Không merge hoặc gửi tin nhắn thay thành viên.

## Cách chạy và giới hạn

Cơ sở product c60592f; minh đang có bàn giao PR #24. Dùng DB/ảnh tạm qua fixture migrated 0003_t20, cookie/CSRF/Origin thật, annotator và reviewer tách biệt. Tạo case bằng ảnh fixture, reviewer duyệt, publish rồi ghi reuse và truy vấn metrics. Không dùng gold_answers hoặc đưa đáp án cho người tham gia; không có người tham gia thật, không ghi số đo tốc độ/độ đúng người dùng vào raw log T26/T29. Các duration/participant fixture chỉ dùng test, không nhập vào DB nhóm hoặc Sheets Pilot.

Lần này là diễn tập tự động theo điều kiện kỹ thuật protocol, không hoàn thành T26 tuyển 3–5 người hay phỏng vấn UX. T28 có thể nhận và sửa lỗi từ diễn tập này, nhưng vẫn phải tiếp nhận thêm lỗi từ pilot thật sau đó.

## Phiếu bàn giao lỗi T28-R01

| Trường | Nội dung |
|---|---|
| Trigger | User có participant đúng, attempt pilot/app hợp lệ của scene A, POST reuse khai scene B khác nguồn |
| Trước sửa | API 201, event data_kind=pilot dù scene không thuộc lượt; metrics có thể tính một reuse không đúng tình huống của attempt |
| Kỳ vọng | 422, không ghi event/audit và không tăng reuse metrics |
| Tái hiện | tests/test_t28_rehearsal.py::test_pilot_attempt_cannot_claim_reuse_for_another_scene FAIL trước sửa |
| Sửa | reuse_service kiểm attempt.scene_key == body.scene_key cùng các kiểm project/participant/phase/method/data_kind |
| Bảo toàn | Không đổi schema, auth, review/export hoặc revision/release cũ; retry cũ giữ semantics idempotency |

Control diễn tập cùng file: đúng scene ghi 201 → retry 200 deduplicated/same ID → khác metadata 409 DUPLICATE_CONFLICT, CSRF sai 403; metrics cohort một event, DB một event/audit. Các fixture này được đánh dấu rõ test, không là hiệu quả pilot thật.

## Tự review phạm vi thành viên

| Phạm vi tự rà | Bằng chứng được chạy trong suite |
|---|---|
| Văn: auth/QA | test_auth_integration, beta restore, T22 path/restore, quyền/CSRF/logout/role server |
| Hòa: T08/T19 | test_pr19_ui_integration, release_filter_regressions, home_navigation; JS thật/DTO API, history và snapshot đúng version |
| Tùng: review/export/T17 | test_t10_t18_integration, test_releases, test_t17_integration; hai reviewer cạnh tranh, bất biến v1/v1.1, Markdown/PDF và ảnh/hash |
| Minh: dữ liệu/quyền | importer/restart/filter, T28 scene mapping, rollback/audit, reuse dedupe/metrics |

Đây là tự review nguồn và test; không có visual/browser retest mới, không chứng nhận job/frame CVAT thật, máy thành viên khác hoặc gate T30/T32. Không tự ghi những hạn chế này thành Đạt trên bảng nghiệm thu.

## Chạy lại

Từ gốc repo, Python venv cài requirements-dev, Node có sẵn; đặt PYTHONUTF8=1, DATABASE_URL mặc định trỏ Temp. Chạy `python -X utf8 -m pytest -q tests/test_t28_rehearsal.py tests/test_reuse_regressions.py tests/test_reuse_metrics.py`; chạy `python -X utf8 -m pytest -q` để kiểm toàn bộ. Fixture tự tạo DB/ảnh tạm, không dùng DB demo đang có.

Evidence riêng ngoài repo: `M14_Project_Reports/evidence/2026-12-11/minh-t28-rehearsal/` gồm full-suite.txt và junit.xml. Không đẩy DB/password/cookie/gold vào repo, không đánh dấu T26/T29 có kết quả người dùng từ các test này.

Kết quả sau sửa: **342 passed, 1 skipped, 71 subtests passed**, một cảnh báo TestClient/httpx; skip là quyền tạo symlink trên Windows. Hai test diễn tập đều qua; Ruff file test/service và diff check qua. Auth/review/export không có diff. Hash DB được bảo vệ khớp evidence trước. T28-R01 được sửa và retest, không phát hiện lỗi mới khác được xác nhận trong phạm vi suite; tự review kỹ thuật đủ để bàn giao bản sửa, không thay các nghiệm thu người dùng còn chờ.

## Tự review lại 12/12

Head kiểm `554ce40`; toàn suite chạy lại **342 passed, 1 skipped, 71 subtests passed**, một cảnh báo TestClient/httpx. TC05/TC11 tái xuất JSON và log/JUnit riêng tại evidence/2026-12-12/minh-pr24-recheck; summary đã lọc ở docs/evidence/minh-pr24/recheck-20261212.json. Không có lỗi mới xác nhận được trong phạm vi test; không cần thêm thay đổi code sản phẩm. DB được bảo vệ vẫn khớp hash trước.

Giới hạn luồng pilot: M14Reuse trong app.js hiện POST task/scene/note nhưng không có attempt_id. Vì vậy thao tác UI trên case demo/operational không được diễn giải thành event pilot; bản sửa scene chỉ áp dụng khi caller cung cấp attempt hợp lệ qua API. Trước T26 thật, Vũ/Hòa cần chốt cơ chế ghi/nhập attempt được điều phối và liên kết UI/API. Không tắt kiểm scene hoặc tự nâng data_kind để tránh giới hạn này. Đây là đầu vào tích hợp pilot còn chờ, không phải lỗi mới được gán đã sửa trong T28-R01.

## Bổ sung form liên kết attempt 12/12

Đoạn giới hạn trên ghi trạng thái trước thay đổi này. Form reuse nay có chọn ngữ cảnh thông thường/demo hoặc pilot. Chọn pilot bắt buộc nhập attempt_id nguyên dương an toàn; form gửi số qua adapter/auth/CSRF hiện hành, không nhận actor/data_kind. Chọn thường gửi null, tắt/xóa ô attempt; mỗi lần mở modal đặt lại trạng thái, tránh giữ nhầm mã lượt trước.

Người điều phối phải cung cấp attempt đã tồn tại thuộc participant của tài khoản đang đăng nhập, project phù hợp, phase pilot/method app/data_kind pilot và scene_key giống ô Mã cảnh. Form không tạo/chấm/hoàn thành attempt. Backend vẫn quyết định và từ chối 404/422 nếu mã thiếu/sai/không khớp; UI giữ form mở, hiện lỗi và cho sửa. Lượt in_progress có thể ghi reuse nhưng chỉ valid/completed mới vào metrics theo hợp đồng. Không đổi case nguồn demo thành pilot.

Kiểm UI JS thật ở test_reuse_attempt_ui.py: số hợp lệ và null, rỗng/0/âm/thập phân/ký pháp mũ/quá giới hạn, lỗi 404/422 giữ form, mở lại xóa attempt. Kết hợp test_t28_rehearsal.py kiểm cookie/CSRF và backend/mapping/metrics: nhóm 12 test qua. Đây vẫn là kiểm tự động, không là số liệu pilot người dùng hoặc visual/browser retest.

Toàn suite sau thêm attempt UI: **352 passed, 1 skipped, 71 subtests passed**, một cảnh báo TestClient/httpx; skip symlink thiếu quyền Windows. Ruff test mới, Node syntax app.js và diff check qua. Không đổi backend/auth/review/export hoặc DB đang dùng. Evidence riêng `evidence/2026-12-12/minh-pilot-attempt-ui/` có full-suite.txt/JUnit và đối chiếu DB hash.

### Tự review form attempt — xử lý phản hồi chậm

Phát hiện form có thể submit lần nữa khi request còn chờ; sau Hủy → mở case khác → gửi lượt mới, phản hồi success/error của form cũ có thể đóng modal mới hoặc ghi lỗi/bật nút của lượt mới. Hai test Node success/error tái hiện FAIL trước sửa. Bổ sung state pending/active theo mỗi lần mở, dọn handler khi mở lại và bỏ qua callback của form đã đóng; không chặn hoặc thay đổi kết quả request đã gửi ở server. Đóng modal không có nghĩa hủy event ở backend; retry vẫn dùng khóa task/revision theo hợp đồng.

Sau sửa nhóm form attempt/backend rehearsal đạt **14 passed**. Test mới xác nhận chỉ một request khi gọi submit hai lần, modal lượt mới vẫn mở/pending, lỗi cũ không xuất hiện. Không đổi API/auth/review/export; kiểm bằng JS thật trong Node, chưa có visual retest browser hoặc người tham gia thật.

Toàn suite tự review sau sửa: **354 passed, 1 skipped, 71 subtests passed**, một cảnh báo TestClient/httpx; ca skip symlink quyền Windows. Ruff/Node syntax/diff check qua. Evidence `evidence/2026-12-12/minh-attempt-ui-review/` ngoài repo gồm log/JUnit/hash; summary an toàn ở docs/evidence/minh-pr24/attempt-ui-review-20261212.json. DB đang dùng/demo giữ nguyên; chưa merge.
