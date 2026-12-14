# M14 — Guideline Decision Log App · Các mốc triển khai

## Nhận PR #33 và rà phần Văn — 14/12/2026

Nhánh `van` đã nhận `product` `8095deb`; full suite hiện hành **376 passed, 71 subtests passed**, không skip, `pip check` sạch. Đã đối chiếu Sheet: T07/T10/T18 và T15/T22 đã ghi hoàn thành/duyệt 13/12; TC01–TC11 Đạt QA, TC12 Bị chặn. Xác minh 12/12 mẫu Markdown/PDF khớp hash bàn giao. Báo cáo/lời dẫn chuẩn bị ngoài repo, [hồ sơ mới và phiếu thiếu theo owner](docs/VAN_CLOSEOUT_20261214.md) là nguồn hiện hành. Vẫn thiếu pilot thật của Vũ, GUI máy khác/video T32 của Tùng và xác nhận T03 của từng người; chưa chốt T31/T33 hoặc tag/release.

## Hoàn tất phần kỹ thuật của Văn — 13/12/2026

Theo ủy quyền hoàn tất toàn bộ phần Văn, Codex đã tạo task CVAT online 2833105 và kiểm ba job/frame, triển khai bundle rubric v0.2 giữ nguyên QA cũ, sửa owner UI bổ sung/resubmit và race tìm kiếm. Full suite 375 test/71 subtest qua, browser hai role và backup/restore 13 bảng/6 ảnh/3 release qua. [Biên bản hiện hành](docs/VAN_FINAL_CLOSEOUT_20261213.md) liệt kê TC01–TC11 đã kiểm, TC12 và T32/nguồn xác nhận lịch sử chưa đủ; không tag release hoặc giả approval của thành viên.

## Đồng bộ nhánh Tùng — 13/12/2026

Đã fast-forward `tung` lên `origin/product` `12c69cb`; PR #14 (review/export) đã merge vào `product` từ 10/12. Chạy lại toàn suite trên head này: **375 passed, 1 skipped, 71 subtests passed** (skip symlink Windows, không phải lỗi). [CVAT_SETUP](docs/CVAT_SETUP.md) đã có sidecar ba link thật task 2833105 do Codex kiểm theo ủy quyền Văn; T10/T18 đã có evidence TC04/TC05/TC07 trong [biên bản Văn](docs/VAN_FINAL_CLOSEOUT_20261213.md). T07/T10/T18 vẫn chờ Văn xác nhận nghiệm thu cuối; chưa đánh dấu Done.

Lượt 13/12 trên commit code `75e7277` (PR #33; sau đó chỉ thêm tài liệu): clone mới + venv riêng, full suite **375 passed, 1 skipped, 71 subtests**, `pip check` sạch; E2E HTTP tạo case → request_info → resubmit → approve → publish → export Markdown/PDF qua auth thật. T32 vẫn chờ thành viên khác chạy GUI và video; không đánh dấu Done.

## Nhận bàn giao Vũ — 13/12/2026

PR #27 (`51770d5`) đã qua review kỹ thuật; raw CSV/JSON tái tính khớp 30 câu, mỗi điều kiện 15/15, 15 event/15 retry và 3 task/revision. Nhận manifest tái lập cohort agent; chưa coi là khóa trước đo cho cohort mới. Audit kế hoạch đã hỗ trợ chính sách Văn review cuối có khai báo; toàn suite **369 test/71 subtest** qua. [Kết luận và rubric đề xuất](docs/VAN_VU_REVIEW_20261213.md) phân biệt QA agent với pilot người dùng; chưa ghi approval của Văn hoặc Done/TC12.

## Điều phối phần Văn — 13/12/2026

Văn nhận review cuối toàn bộ task/TC theo chỉ đạo trong chat; owner/người chạy kiểm không đổi. Đã lập [hồ sơ nghiệm thu và bàn giao](docs/VAN_HANDOFF_20261213.md), cập nhật phân công và chuẩn bị báo cáo 13/12/T31 ngoài repo. Bản ứng dụng ứng viên `2ed4af4`; chỉ tự kiểm kỹ thuật, chưa xác nhận TC/CVAT/pilot người dùng hoặc tag release. Các reviewer ghi trong biên bản cũ giữ nghĩa lịch sử.

## Cập nhật 13/12/2026 — tích hợp toàn bộ nhánh thành viên

Đối chiếu `product` tại `bf7f4ff`: Hòa/Tùng/Văn đã tích hợp; ghép thêm cập nhật bàn giao/evidence của Minh `2581e80` và Vũ `42f45aa` qua nhánh `van` và PR vào `product`. Không có xung đột nội dung. Toàn suite **355 passed, 71 subtests passed**, seed 30 case/30 ảnh, 0 lỗi, 30 CVAT pending. Chi tiết nguồn và đề xuất việc tiếp cho từng người ở [biên bản tích hợp 13/12](docs/INTEGRATION_20261213.md). Lượt đo agent QA của Vũ đã có bàn giao; pilot có người tham gia, CVAT thật, T30/T32 và release cần evidence riêng. Chưa đổi task/TC sang Done hoặc tạo tag.

## Cập nhật 11/12/2026 — Văn rà và chuẩn bị kết thúc dự án

Nhánh `van` đã cập nhật `product` tại `cf9d907`. Toàn suite sau sửa fixture DOM cho nút reuse mới: **341 passed, 71 subtests passed**; health/OpenAPI trên DB QA migration `0003_t20` xác nhận module đã đăng ký. Seed dry-run 30 case/30 ảnh, 0 lỗi, 30 CVAT pending. Đây là tự kiểm kỹ thuật của Codex, không thay approval/nghiệm thu nhóm.

Đã cập nhật [demo T31](docs/DEMO_FLOW.md), lập [release checklist T33](docs/RELEASE_CHECKLIST.md), ghi [review đầu vào của Văn](docs/VAN_CLOSEOUT_REVIEW.md), báo cáo hồi cứu T13 và bản chuẩn bị T25/T31 ở `M14_Project_Reports/` ngoài repo. Chờ xác nhận T03, Minh review T15/T22, ba link CVAT thật, xử lý review dữ liệu/protocol, rehearsal/pilot/raw log và T30/T32. PR #22 đọc tại `99b3956`, chưa merge/approve trong đợt này. Chưa đổi task/TC sang Done, chưa tag/release.

Phân công đối chiếu ngày **03/12/2026** với [Google Sheets — tab Cong viec](https://docs.google.com/spreadsheets/d/1m2G86c2vRVnkY17Z9KEA75iBWuXUWj5J-uHEhPuJTVI/edit?gid=891297318#gid=891297318). Trạng thái, lịch, review và bằng chứng thực tế cập nhật trong Google Sheets; tài liệu repo ghi phạm vi công việc và tiêu chí. Khi đổi phân công, cập nhật bảng chung và các file này trong cùng đợt thay đổi.

**Mốc đang giữ nguyên:** phân công trước trưa thứ Năm 10/12 theo bảng Văn đã gửi ở TEAM.md: Văn auth/tích hợp/QA; Hòa UI T08/T14/T19; Minh T09/T17; Vũ T20/T21 và rà 30 case; Tùng T07/T10/T18. Chưa chia việc giai đoạn sau; các tuần/giờ dưới đây là lịch gốc, không thay bảng mốc hiện hành.

Các mốc sau là kế hoạch, chưa phải xác nhận hoàn thành. Giờ dự kiến và phụ thuộc chi tiết ở [CONG_VIEC.md](CONG_VIEC.md); owner/reviewer ở [TEAM.md](TEAM.md).

## Tuần 1 · 30/11–06/12/2026 — Luồng đầu tiên

- **Trần Anh Văn:** [T01](CONG_VIEC.md#t01), [T02](CONG_VIEC.md#t02), [T03](CONG_VIEC.md#t03), [T13](CONG_VIEC.md#t13).
- **Nguyễn Huy Thiên Hòa:** [T04](CONG_VIEC.md#t04), [T08](CONG_VIEC.md#t08).
- **Đinh Hữu Minh:** [T05](CONG_VIEC.md#t05), [T09](CONG_VIEC.md#t09).
- **Tạ Xuân Anh Vũ:** [T06](CONG_VIEC.md#t06), [T11](CONG_VIEC.md#t11).
- **Nguyễn Thế Tùng:** [T07](CONG_VIEC.md#t07), [T10](CONG_VIEC.md#t10), [T12](CONG_VIEC.md#t12).

Điều kiện kiểm tra:

- T03 xác nhận phân công và thời gian; T04/T05 thống nhất màn hình, schema, API và công nghệ trước khi tích hợp.
- T06 có 10 case hợp lệ; T07 kiểm đúng job/frame CVAT.
- T08/T09/T10 nối được tạo case → review; T12 dùng API thật để tạo → duyệt → tìm → mở lại CVAT, chạy theo GUIDE trên máy thành viên khác. TC01–TC05 được kiểm theo phạm vi triển khai.
- T11 chốt protocol và đáp án tham chiếu trước pilot. T13 tổng hợp mốc 06/12 ở nơi lưu báo cáo riêng.

### Ghi nhận cục bộ của Văn ngày 05/12

- Làm trên nhánh `van`, chưa push phần việc của Văn.
- Đã tổng hợp phạm vi T01 theo kế hoạch hiện có, giữ bản báo cáo khởi động T02 ngoài repo và tạo mẫu thu xác nhận T03 chưa điền.
- Phần độc lập đã có: tài liệu phạm vi/luồng T01, lưu nguyên bản T02, đối chiếu phân công và mẫu xác nhận T03, danh mục bằng chứng và bản nháp đề nghị review cục bộ. Các đầu ra này chưa thay cho xác nhận hoặc nghiệm thu.
- T13 đang chờ đầu vào T12; chưa hoàn thành báo cáo kết quả mốc hoặc xác nhận nghiệm thu.
- Các đầu vào review T04/T06/T07/T11/T12 chưa được nhận trên checkout đã kiểm. Không kết luận tác giả chưa làm; không triển khai hoặc điền thay.
- Không tự đặt giờ bàn giao/cam kết cho thành viên; chờ phản hồi thật. Chi tiết người/task/đầu vào đang chờ ở [WEEK1_HANDOFF.md](docs/WEEK1_HANDOFF.md).

## Tuần 2 · 07–13/12/2026 — Beta, guideline và export

- **Trần Anh Văn:** [T15](CONG_VIEC.md#t15), [T22](CONG_VIEC.md#t22), [T25](CONG_VIEC.md#t25).
- **Nguyễn Huy Thiên Hòa:** [T14](CONG_VIEC.md#t14), [T19](CONG_VIEC.md#t19).
- **Đinh Hữu Minh:** [T17](CONG_VIEC.md#t17).
- **Tạ Xuân Anh Vũ:** [T16](CONG_VIEC.md#t16), [T23](CONG_VIEC.md#t23), [T24](CONG_VIEC.md#t24).
- **Nguyễn Thế Tùng:** [T18](CONG_VIEC.md#t18).

Điều kiện kiểm tra:

- Hòa hoàn thiện tìm kiếm T14 và lịch sử guideline T19; Văn làm auth/phân quyền T15 dựa trên code Tùng, Minh làm revision/release T17 và review auth dự kiến. Giữ bảng đã gửi trước trưa thứ Năm; chưa xác nhận tích hợp nhóm hoặc Done.
- T18 xuất đúng snapshot, ảnh và tiếng Việt. Hòa kiểm lại export của Tùng.
- T16 nâng bộ case lên khoảng 30 case được review, có nguồn hợp lệ.
- T22 kiểm beta: TC04/TC06/TC07/TC11 cho quyền, phiên bản, export và khôi phục dữ liệu; có evidence và lỗi chặn được xử lý.
- T23 diễn tập beta theo protocol, có thể ghi log thủ công; không dùng số giả hoặc để lộ gold answer.
- Vũ chủ trì rà soát T24, Tùng review, Văn chốt phạm vi beta. T25 cập nhật mốc 10/12 và 13/12 ở nơi lưu báo cáo riêng.
- **Reuse/metrics T20 và dashboard T21 chuyển sang tuần 3.** Beta tuần 2 chưa cần hai phần này để rehearsal; pilot chính thức chờ T20. Không ghi beta đã có tính năng chưa triển khai.

## Chuẩn bị mốc 10/12 cập nhật ngày 08/12

- Văn đã hoàn thiện auth backend và trang `/login.html` dựa trên code Tùng, giữ nguyên module review/export và UI nghiệp vụ. Code đã kiểm `92aa87c`, PR #12 chờ review chưa merge/review độc lập.
- Toàn suite 223 test và 71 subtest qua; có 13 test auth thật và 1 test mới chạy backup/restore CLI trên DB app đã migration có case/ảnh. Browser desktop/mobile kiểm login/reload/logout qua. Kết quả này không thay nghiệm thu luồng nhóm hoặc TC đầy đủ.
- Đã soạn kịch bản demo, ma trận QA và danh sách nhận bài ở [THURSDAY_HANDOFF.md](docs/THURSDAY_HANDOFF.md), [TEST_MATRIX.md](docs/TEST_MATRIX.md), [DEMO_FLOW.md](docs/DEMO_FLOW.md).
- T25 có bản nháp chuẩn bị `M14_Project_Reports/bao-cao-M14-10-12-2026.md` cạnh repo và evidence riêng. Chưa nộp, chưa Tùng review, không ghi kết quả tương lai.
- Chờ Hòa UI thật T08/T14/T19; Tùng review/export nối DB/route T10/T18 và ba link CVAT T07; Vũ reuse/metrics/dashboard T20/T21. Minh T09/T17 đã có; cần phối hợp seed và review chéo theo phân công dự kiến.
- Văn không triển khai thay các module còn chờ; chưa ghi T15/T22/T25 hoặc TC01–TC12 Done và chưa chia lại việc giai đoạn sau.

## Cập nhật 09/12/2026 — nối T10/T18

- Tùng đã thêm repository SQLite và route review/history/resubmit, export Markdown/PDF trên nhánh `tung`; dùng auth/cookie/CSRF chung, `/api/health` báo `reviews`/`exports` true. Suite **227 passed, 71 subtests**; PR chờ review.
- Chưa ghi T10/T18 Done: còn evidence TC04/TC05/TC07 trên UI/máy nhóm, mẫu export, xác nhận reviewer và ba link CVAT T07.

## Tuần 3 · 14–20/12/2026 — Reuse, pilot và bàn giao

- **Trần Anh Văn:** [T31](CONG_VIEC.md#t31), [T33](CONG_VIEC.md#t33).
- **Nguyễn Huy Thiên Hòa:** [T27](CONG_VIEC.md#t27).
- **Đinh Hữu Minh:** [T28](CONG_VIEC.md#t28).
- **Tạ Xuân Anh Vũ:** [T20](CONG_VIEC.md#t20), [T21](CONG_VIEC.md#t21), [T26](CONG_VIEC.md#t26), [T29](CONG_VIEC.md#t29).
- **Nguyễn Thế Tùng:** [T30](CONG_VIEC.md#t30), [T32](CONG_VIEC.md#t32).

Thứ tự và điều kiện kiểm tra:

1. Vũ hoàn tất T20 đầu tuần: reuse không tính trùng, truy vết task ảnh hưởng và API metrics từ log thật.
2. Vũ làm T21 sau T20; Vũ chạy pilot T26 khi T20/T23/T24 đủ điều kiện. Dashboard đối chiếu được mẫu số; khi chưa có dữ liệu ghi chưa đo.
3. T26 triển khai đầu/giữa tuần để còn thời gian T27/T28 sửa lỗi và T29 phân tích; giữ raw log, không sửa gold theo kết quả.
4. T30 chạy lại TC01–TC12 sau T20/T21/T27/T28, bao gồm reuse và metrics. Evidence/ngày kiểm đầy đủ; lỗi chặn đã đóng.
5. T31 chuẩn bị kịch bản demo và tài liệu riêng; T32 kiểm clone sạch trên máy khác, cập nhật hướng dẫn chạy và quay video dự phòng.
6. T33 chỉ tag/release đúng commit đã kiểm khi T30/T31/T32 hoàn tất; bàn giao giới hạn và backlog có owner.

## Công suất và quy tắc chốt mốc

Chưa ước lượng lại công suất hoặc phân công thêm giai đoạn sau. Giữ giờ task gốc ở CONG_VIEC.md; không dùng tổng giờ tính trong các đợt chia lại đã rút lại làm cam kết của thành viên.

Chỉ tính hoàn thành khi đạt tiêu chí task, reviewer khác owner xác nhận, có evidence/PR và ngày hoàn thành thực tế. Báo cáo và bản nộp mentor lưu riêng ngoài repo main.

## Cập nhật 10/12/2026 — Văn chạy T22 sau PR #19

Code kiểm `792be3b`: Chromium desktop/mobile với hai role thật và app restore riêng. TC04/TC06/TC07/TC11 có evidence tự kiểm kỹ thuật; draft/publish dùng API thật trong browser do chưa có UI. Restore giữ toàn bộ hàng 13 bảng, snapshot/ảnh và MD/PDF; toàn suite 330 passed, 71 subtests passed. Chi tiết [T22_BROWSER_QA.md](docs/T22_BROWSER_QA.md).

Còn lỗi T22-B01 ở T14/TC02: chọn release khi chưa chọn project trả 422, có cách tránh chọn project trước. Chưa sửa lỗi hoặc nghiệm thu trên máy thành viên khác; chờ Minh review T22 và Hòa kiểm export. Không đánh dấu T22/TC Done, không ghi approval thay thành viên. Bảng chung chưa cập nhật trong đợt này.

### Retest T22-B01/T22-N01 — 10/12/2026

Văn/Codex sửa đồng bộ project/release ở UI, xóa số đếm cũ khi tải lỗi và thêm favicon chung. Hai hồi quy mới FAIL trước sửa/PASS sau sửa; toàn suite 332 passed, 71 subtests passed. Browser desktop/mobile: 8 bước filter đều HTTP 200, favicon 200, không lỗi console/tràn ngang. Hai lỗi đã qua retest cục bộ; không thay approval hoặc đóng T22 thay Minh. Evidence trước/sau ở [T22_BROWSER_QA.md](docs/T22_BROWSER_QA.md).

### Review PR #20 trước merge — 10/12/2026

Văn yêu cầu Codex review kỹ và merge nếu đạt. Đã sửa thêm lọc draft và state/dropdown lệch khi projects tải thiếu; giữ nguyên màn Guideline/draft và backend nhóm. Ba hồi quy mới FAIL trước sửa/PASS sau sửa, toàn suite 335 passed, 71 subtests passed; browser kiểm lại published filter/draft view/export/favicon qua. Kết quả tự review không phải approval của Minh/Tùng/Hòa và không tự đóng T22.
