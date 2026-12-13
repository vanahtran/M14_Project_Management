# M14 — Guideline Decision Log App · Công việc triển khai

Phân công đối chiếu ngày **03/12/2026** với [Google Sheets — tab Cong viec](https://docs.google.com/spreadsheets/d/1m2G86c2vRVnkY17Z9KEA75iBWuXUWj5J-uHEhPuJTVI/edit?gid=891297318#gid=891297318). Trạng thái, lịch, review và bằng chứng thực tế cập nhật trong Google Sheets; tài liệu repo ghi phạm vi công việc và tiêu chí. Khi đổi phân công, cập nhật bảng chung và các file này trong cùng đợt thay đổi.

<!-- m14-review-policy: final-reviewer=Trần Anh Văn; allow-own-tasks=true -->

## Reviewer hiện hành — 13/12/2026

Văn nhận review cuối toàn bộ task theo chỉ đạo trong chat; owner và người chạy test không đổi. Reviewer bên dưới đã cập nhật sang Văn, kể cả hồ sơ Văn theo chỉ đạo này. Không chuyển các review cũ thành approval của Văn và không tự đánh dấu Done. Xem [TEAM.md](TEAM.md) và [hồ sơ điều phối](docs/VAN_HANDOFF_20261213.md).

## Cách nhận việc và nghiệm thu

1. Xem [TEAM.md](TEAM.md), nhận đúng Task ID trong Google Sheets và tạo issue theo mẫu Công việc M14.
2. Đọc file cần tạo/sửa, phụ thuộc, reviewer và tiêu chí ở task bên dưới trước khi tạo nhánh.
3. Chốt công nghệ tại T05. Các đường dẫn code dưới đây là **file dự kiến tạo**, chưa phải xác nhận chúng đã tồn tại hoặc ứng dụng đã chạy được.
4. Viết code theo [GUIDE.md](GUIDE.md), mở PR kèm cách kiểm tra; Văn review cuối theo [RULES.md](RULES.md).
5. Cập nhật trạng thái, bằng chứng/PR và ngày xong ở tab Cong viec; kết quả test ở tab Nghiem thu. Cột M của Cong viec lưu bằng chứng/PR; cột H của Nghiem thu lưu evidence, còn cột M của Nghiem thu là file kiểm tra/tham chiếu.

Đề xuất công nghệ: FastAPI/Python + SQLite ở backend, HTML/CSS/JavaScript thuần ở frontend. Khi T05 chốt phương án khác, cập nhật các đường dẫn trước khi bắt đầu code. Báo cáo, slide, video và log có dữ liệu cá nhân lưu ở nơi riêng; `work/` chỉ là file tạm trên máy, không được Git theo dõi.

## Chuẩn bị phần việc của Văn trước 12:00 ngày 06/12

Phần tài liệu cục bộ T01/T02/T03 được chuẩn bị trên nhánh `van`, chưa push; T13 đang chờ đầu vào T12, chưa có báo cáo kết quả mốc hoàn chỉnh. Xem [bộ bàn giao tuần 1](docs/WEEK1_HANDOFF.md): phạm vi T01 ở GUIDE.md, xác nhận T03 ở TEAM.md, báo cáo T02/T13 giữ ngoài repo. T04/T06/T07/T11/T12 là các đầu vào Văn review, không đổi owner sang Văn. Chỉ chốt Done sau evidence và review thực tế; không dùng prototype thay T12.

## Danh sách task

- **Trần Anh Văn:** [T01](#t01), [T02](#t02), [T03](#t03), [T13](#t13), [T15](#t15), [T22](#t22), [T25](#t25), [T31](#t31), [T33](#t33).
- **Nguyễn Huy Thiên Hòa:** [T04](#t04), [T08](#t08), [T14](#t14), [T19](#t19), [T27](#t27).
- **Đinh Hữu Minh:** [T05](#t05), [T09](#t09), [T17](#t17), [T28](#t28).
- **Tạ Xuân Anh Vũ:** [T06](#t06), [T11](#t11), [T16](#t16), [T20](#t20), [T21](#t21), [T23](#t23), [T24](#t24), [T26](#t26), [T29](#t29).
- **Nguyễn Thế Tùng:** [T07](#t07), [T10](#t10), [T12](#t12), [T18](#t18), [T30](#t30), [T32](#t32).

<a id="t01"></a>

## T01 — Chốt phạm vi MVP

- **Owner:** Trần Anh Văn. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 1, 2 giờ dự kiến. **Phụ thuộc:** Không có task bắt buộc trước đó.
- **File cần tạo/sửa:** `GUIDE.md`; `CHECKPOINTS.md`.
- **Thực hiện:** Đối chiếu MVP 5 phần; ghi ngoài phạm vi; xác nhận tiêu chí với nhóm.
- **Tiêu chí hoàn thành:** GUIDE.md mô tả case→duyệt→guideline→reuse; phạm vi được lead xác nhận.
- **Đầu ra bàn giao:** Tài liệu phạm vi và PR review.
- **Bắt đầu/lưu ý:** Đã xong theo bảng cũ; chỉ bổ sung truy vết, không tự duyệt.

<a id="t02"></a>

## T02 — Lập và lưu báo cáo khởi động

- **Owner:** Trần Anh Văn. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 1, 1 giờ dự kiến. **Phụ thuộc:** Không có task bắt buộc trước đó.
- **File cần tạo/sửa:** Ngoài repo: M14_Project_Reports/bao-cao-M14-03-12-2026.md.
- **Thực hiện:** Giữ báo cáo khởi động ở nơi lưu báo cáo riêng; gắn link bản chung vào cột M khi có.
- **Tiêu chí hoàn thành:** Báo cáo truy cập được tại nơi lưu riêng; không đưa báo cáo vào repo main.
- **Đầu ra bàn giao:** Link báo cáo riêng và người review.
- **Bắt đầu/lưu ý:** Task lịch sử; không tạo lại báo cáo trong GitHub.

<a id="t03"></a>

## T03 — Xác nhận vai trò và giờ tham gia

- **Owner:** Trần Anh Văn. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 1, 2 giờ dự kiến. **Phụ thuộc:** Không có task bắt buộc trước đó.
- **File cần tạo/sửa:** `TEAM.md`; `CONG_VIEC.md`; `RULES.md`.
- **Thực hiện:** Xác nhận vai trò, reviewer, giờ mỗi tuần với 5 người; ghi quy ước nhánh và nhận task.
- **Tiêu chí hoàn thành:** 5 người xác nhận phần việc; mỗi task có owner/reviewer khác nhau; cập nhật Nhan su theo xác nhận thật.
- **Đầu ra bàn giao:** TEAM.md, quy tắc nhận việc và bảng nhân sự cập nhật.
- **Bắt đầu/lưu ý:** Bắt đầu ngay; không đánh dấu đã xác nhận thay thành viên.

<a id="t04"></a>

## T04 — Phác thảo 4 màn hình chính

- **Owner:** Nguyễn Huy Thiên Hòa. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 1, 4 giờ dự kiến. **Phụ thuộc:** T01.
- **File cần tạo/sửa:** `docs/UI_FLOW.md`; `docs/assets/wireframes/`.
- **Thực hiện:** Vẽ danh sách/tìm kiếm, tạo case, chi tiết, review; mô tả loading, rỗng, lỗi và quyền từng màn.
- **Tiêu chí hoàn thành:** 4 màn có luồng đi/đến, trường nhập và lỗi; Minh đối chiếu được với API.
- **Đầu ra bàn giao:** Wireframe và UI_FLOW.md được review.
- **Bắt đầu/lưu ý:** Bắt đầu ngay theo MVP; đồng bộ với T05 trước khi code.

<a id="t05"></a>

## T05 — Thiết kế schema và API

- **Owner:** Đinh Hữu Minh. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 1, 4 giờ dự kiến. **Phụ thuộc:** T01.
- **File cần tạo/sửa:** `docs/ARCHITECTURE.md`; `docs/API.md`; `docs/DATA_MODEL.md`; `GUIDE.md`.
- **Thực hiện:** Chốt với nhóm đề xuất FastAPI/Python + SQLite + HTML/CSS/JS thuần; định nghĩa schema, endpoint, xác thực/role và JSON ví dụ.
- **Tiêu chí hoàn thành:** Có case, user/role, decision_revision, release, reuse; API có request/response và mã lỗi; Hòa/Tùng thống nhất giao tiếp.
- **Đầu ra bàn giao:** Quyết định công nghệ, schema và API để ba người code song song.
- **Bắt đầu/lưu ý:** Bắt đầu ngay; bản đồ file code bên dưới là đề xuất, đổi stack phải cập nhật trước code.

<a id="t06"></a>

## T06 — Chuẩn bị 10 case được phép dùng

- **Owner:** Tạ Xuân Anh Vũ. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 1, 6 giờ dự kiến. **Phụ thuộc:** T01.
- **File cần tạo/sửa:** `data/cases/seed_cases.json`; `data/images/`; `data/SOURCES.md`; `docs/GUIDELINE.md`.
- **Thực hiện:** Chọn 10 case người/xe; ghi case_id, ảnh, câu hỏi, tag, nguồn/quyền và đáp án tham chiếu.
- **Tiêu chí hoàn thành:** 10 case có ID duy nhất, ảnh mở được, nguồn được phép; quy tắc có căn cứ và reviewer xác nhận.
- **Đầu ra bàn giao:** 10 case mẫu + nguồn + guideline ban đầu.
- **Bắt đầu/lưu ý:** Bắt đầu ngay; JSON theo schema T05 trước khi import.

<a id="t07"></a>

## T07 — Kiểm link CVAT tới đúng job/frame

- **Owner:** Nguyễn Thế Tùng. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 1, 3 giờ dự kiến. **Phụ thuộc:** T01.
- **File cần tạo/sửa:** `docs/CVAT_SETUP.md`; `src/frontend/js/cvat-link.js`; `tests/test_cvat_links.py`.
- **Thực hiện:** Ghi cấu trúc link job/frame thật; tạo hàm kiểm tra/hiển thị link; thử 3 vị trí khác nhau và link lỗi.
- **Tiêu chí hoàn thành:** 3 link mở đúng job/frame; link không hợp lệ được báo; không cần API CVAT để chạy MVP. TC03.
- **Đầu ra bàn giao:** Hướng dẫn CVAT + helper + bằng chứng kiểm tra.
- **Bắt đầu/lưu ý:** Chuẩn bị ngay; ghép helper sau khi chốt T05.

<a id="t08"></a>

## T08 — Dựng giao diện tạo và xem case

- **Owner:** Nguyễn Huy Thiên Hòa. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 1, 6 giờ dự kiến. **Phụ thuộc:** T04,T05.
- **File cần tạo/sửa:** `src/frontend/index.html`; `src/frontend/css/styles.css`; `src/frontend/js/app.js`; `src/frontend/js/api.js`; `src/frontend/js/cases.js`.
- **Thực hiện:** Khởi tạo frontend; làm danh sách, tạo và xem case; nối API T09 qua api.js; xử lý tải ảnh và lỗi.
- **Tiêu chí hoàn thành:** Tạo case hợp lệ, tải lại còn dữ liệu; mở chi tiết đủ ảnh/câu hỏi/link; thiếu trường hiện lỗi. TC01.
- **Đầu ra bàn giao:** Frontend chạy được + cách chạy trong src/frontend/README.md.
- **Bắt đầu/lưu ý:** Sau T04/T05; được dùng mock JSON trước, phải ghi rõ và thay bằng API.

<a id="t09"></a>

## T09 — API tạo, đọc và lưu case

- **Owner:** Đinh Hữu Minh. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 1, 6 giờ dự kiến. **Phụ thuộc:** T05.
- **File cần tạo/sửa:** `src/backend/app.py`; `src/backend/db.py`; `src/backend/models.py`; `src/backend/routes/cases.py`; `src/backend/requirements.txt`; `tests/test_cases.py`.
- **Thực hiện:** Khởi tạo FastAPI và SQLite; endpoint tạo/list/detail/search; kiểm tra dữ liệu, lưu ảnh; seed dữ liệu thử.
- **Tiêu chí hoàn thành:** Case lưu bền sau restart; thiếu câu hỏi bị từ chối; query project/tag/status/version đúng hợp đồng; không lỗi khi rỗng. TC01/TC02.
- **Đầu ra bàn giao:** API chạy được + dependency và hướng dẫn backend.
- **Bắt đầu/lưu ý:** Sau T05; backend giả định theo đề xuất; db.py/models.py do Minh quản lý.

<a id="t10"></a>

## T10 — Xây reviewer flow bản đầu

- **Owner:** Nguyễn Thế Tùng. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 1, 5 giờ dự kiến. **Phụ thuộc:** T05,T09.
- **File cần tạo/sửa:** `src/backend/routes/reviews.py`; `src/backend/services/review_service.py`; `tests/test_reviews.py`; `docs/API.md`.
- **Thực hiện:** Tùng làm module duyệt/từ chối; Minh cung cấp model và auth dependency; Hòa ghép giao diện trong cases.js.
- **Tiêu chí hoàn thành:** Chuyển trạng thái hợp lệ; lưu người/thời gian/lý do và revision; annotator bị từ chối phía server. TC04/TC05.
- **Đầu ra bàn giao:** Module review, test API và hợp đồng phản hồi.
- **Bắt đầu/lưu ý:** Sau T05/T09; Tùng không sửa models.py/auth.py song song với Minh.

<a id="t11"></a>

## T11 — Chốt protocol baseline và pilot

- **Owner:** Tạ Xuân Anh Vũ. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 1, 4 giờ dự kiến. **Phụ thuộc:** T06.
- **File cần tạo/sửa:** `docs/PILOT_PROTOCOL.md`; `data/pilot/questions.json`; `data/pilot/gold_answers.json`.
- **Thực hiện:** Chốt bộ case tương đương, đáp án khóa, phép đo thời gian/độ đúng/reuse; mô tả cách tuyển và đồng thuận.
- **Tiêu chí hoàn thành:** Có quy trình baseline/pilot, tiêu chí đúng, mẫu log và cách xử lý thiếu lượt; không thay gold theo kết quả.
- **Đầu ra bàn giao:** Protocol và bộ câu hỏi/đáp án tham chiếu.
- **Bắt đầu/lưu ý:** Sau T06; không chia gold qua màn hình người tham gia.

<a id="t12"></a>

## T12 — Tích hợp và demo luồng đầu tiên

- **Owner:** Nguyễn Thế Tùng. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 1, 3 giờ dự kiến. **Phụ thuộc:** T07,T08,T09,T10.
- **File cần tạo/sửa:** `scripts/seed_data.py`; `tests/test_smoke.py`; `docs/DEMO_FLOW.md`; `GUIDE.md`.
- **Thực hiện:** Import seed; nối frontend/backend/CVAT; chạy đường đi tạo→duyệt→tìm→mở CVAT bằng dữ liệu mẫu.
- **Tiêu chí hoàn thành:** Máy thành viên khác chạy theo GUIDE; luồng chính qua 2 role hoạt động với API thật; có log/video. TC01–TC05.
- **Đầu ra bàn giao:** Script seed, smoke test và kịch bản demo.
- **Bắt đầu/lưu ý:** Sau T07/T08/T09/T10; Hòa sửa UI, Minh sửa API khi tích hợp.

**Điều phối trước trưa 10/12:** Văn tổ chức tích hợp/QA; giữ owner lịch sử của công cụ/module T12 là Tùng, không nhận làm thay.

**Phân công giữ nguyên:** Theo bảng Văn đã gửi trước trưa thứ Năm 10/12: giữ nguyên phân công đợt này; chưa phân công lại việc giai đoạn sau. Reviewer là dự kiến, chưa ghi nhận xác nhận/duyệt thay thành viên.

<a id="t13"></a>

## T13 — Tổng hợp báo cáo mốc 06/12

- **Owner:** Trần Anh Văn. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 1, 1 giờ dự kiến. **Phụ thuộc:** T12.
- **File cần tạo/sửa:** Ngoài repo: báo cáo mốc 06/12; `trong repo: CHECKPOINTS.md`.
- **Thực hiện:** Lấy demo/PR từ T12; ghi việc xong, vướng, cam kết; lưu báo cáo ngoài repo main.
- **Tiêu chí hoàn thành:** Báo cáo có link bằng chứng thật, rủi ro và đầu ra kỳ sau; CHECKPOINTS phản ánh đúng trạng thái.
- **Đầu ra bàn giao:** Link báo cáo riêng và demo.
- **Bắt đầu/lưu ý:** Sau T12; chỉ hướng dẫn/kế hoạch ở repo main.

<a id="t14"></a>

## T14 — Hoàn thiện tìm kiếm và bộ lọc

- **Owner:** Nguyễn Huy Thiên Hòa. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 2, 6 giờ dự kiến. **Phụ thuộc:** T08,T09.
- **File cần tạo/sửa:** `src/frontend/js/search.js`; `src/frontend/js/cases.js`; `tests/test_search.py`; `docs/API.md`.
- **Thực hiện:** Làm từ khóa/project/tag/status/version, xóa lọc và trạng thái rỗng; dùng query API cases của T09.
- **Tiêu chí hoàn thành:** Bộ lọc kết hợp trả đúng case; không lẫn quyết định hết hiệu lực; xóa lọc khôi phục danh sách. TC02.
- **Đầu ra bàn giao:** Search UI và test đối chiếu dữ liệu seed.
- **Bắt đầu/lưu ý:** Sau T08/T09; nếu API thiếu tham số, mở issue cho Minh thay vì lọc giả.

<a id="t15"></a>

## T15 — Phân quyền ở backend

- **Owner:** Trần Anh Văn. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 2, 5 giờ dự kiến. **Phụ thuộc:** T09,T10.
- **File cần tạo/sửa:** `src/backend/services/auth_service.py`; `src/backend/services/auth_workflow.py`; `src/backend/routes/auth.py`; adapter DB/session; `src/backend/app.py`; `tests/test_permissions.py`.
- **Thực hiện:** Làm đăng nhập, role phía server và ràng buộc quyền tại API; lấy identity từ xác thực, không tin role client.
- **Tiêu chí hoàn thành:** Annotator gọi trực tiếp API duyệt nhận từ chối; reviewer đúng quyền duyệt được; tài khoản chưa đăng nhập bị chặn. TC04.
- **Đầu ra bàn giao:** Auth, ma trận quyền và test trực tiếp API.
- **Bắt đầu/lưu ý:** Văn hoàn thiện auth dựa trên code Tùng, bàn giao tại docs/AUTH_HANDOFF.md (PR #12). Tùng giữ review/export. Chưa nghiệm thu luồng UI/review/export thật.

**Phân công giữ nguyên:** Theo bảng Văn đã gửi trước trưa thứ Năm 10/12: giữ nguyên phân công đợt này; chưa phân công lại việc giai đoạn sau. Reviewer là dự kiến, chưa ghi nhận xác nhận/duyệt thay thành viên.

<a id="t16"></a>

## T16 — Bổ sung bộ case lên khoảng 30

- **Owner:** Tạ Xuân Anh Vũ. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 2, 6 giờ dự kiến. **Phụ thuộc:** T06.
- **File cần tạo/sửa:** `data/cases/seed_cases.json`; `data/SOURCES.md`; `docs/GUIDELINE.md`.
- **Thực hiện:** Bổ sung khoảng 30 case tổng cộng; rà trùng; thêm reviewer, quy tắc và nguồn vào dữ liệu.
- **Tiêu chí hoàn thành:** Khoảng 30 case hợp lệ, review được truy vết, ảnh không thiếu; seed chạy lại được không tạo bản trùng.
- **Đầu ra bàn giao:** Bộ case mở rộng đã review.
- **Bắt đầu/lưu ý:** Sau T06; duy trì ID và schema; không ghi đã review nếu chưa có người xác nhận.

<a id="t17"></a>

## T17 — Chụp revision và phát hành guideline

- **Owner:** Đinh Hữu Minh. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 2, 7 giờ dự kiến. **Phụ thuộc:** T15.
- **File cần tạo/sửa:** `src/backend/routes/guidelines.py`; `src/backend/services/version_service.py`; `src/backend/models.py`; `tests/test_versions.py`.
- **Thực hiện:** Tạo revision bất biến, phát hành release snapshot và liên kết bản thay thế; đảm bảo thao tác nhất quán.
- **Tiêu chí hoàn thành:** Phát hành v1 rồi v1.1 không đổi nội dung v1; truy vết người/ngày và quyết định thay thế. TC06.
- **Đầu ra bàn giao:** API release/revision và test bất biến.
- **Bắt đầu/lưu ý:** Sau T15; thống nhất payload với Hòa/Tùng trước T18/T19.

<a id="t18"></a>

## T18 — Xây export Markdown/PDF

- **Owner:** Nguyễn Thế Tùng. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 2, 7 giờ dự kiến. **Phụ thuộc:** T17.
- **File cần tạo/sửa:** `src/backend/routes/exports.py`; `src/backend/services/export_service.py`; `tests/test_exports.py`; `src/backend/requirements.txt`.
- **Thực hiện:** Xuất Markdown/PDF từ release_id cố định; kèm ảnh, ID, revision và font tiếng Việt; thống nhất dependency với Minh.
- **Tiêu chí hoàn thành:** v1/v1.1 xuất khớp snapshot tương ứng; ảnh không cắt, tiếng Việt đúng; release không tồn tại báo rõ. TC07.
- **Đầu ra bàn giao:** Module export và mẫu xuất kiểm tra lưu riêng.
- **Bắt đầu/lưu ý:** Sau T17; Hòa là reviewer; Tùng không tự nghiệm thu export của mình.

<a id="t19"></a>

## T19 — Giao diện lịch sử và guideline

- **Owner:** Nguyễn Huy Thiên Hòa. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 2, 6 giờ dự kiến. **Phụ thuộc:** T17.
- **File cần tạo/sửa:** `src/frontend/js/guidelines.js`; `src/frontend/js/history.js`; `src/frontend/index.html`.
- **Thực hiện:** Hiển thị release, revision cũ và bản thay thế; chọn phiên bản để xem/xuất qua API.
- **Tiêu chí hoàn thành:** Chọn v1 vẫn xem đúng nội dung cũ sau khi có v1.1; lịch sử hiển thị người/ngày và trạng thái. TC06/TC07.
- **Đầu ra bàn giao:** UI guideline/lịch sử nối API thật.
- **Bắt đầu/lưu ý:** Sau T17; phối hợp endpoint export T18.

<a id="t20"></a>

## T20 — Ghi reuse và liên kết task

- **Owner:** Tạ Xuân Anh Vũ. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 3, 5 giờ dự kiến. **Phụ thuộc:** T17.
- **File cần tạo/sửa:** `src/backend/routes/reuse.py`; `src/backend/routes/metrics.py`; `src/backend/services/reuse_service.py`; `tests/test_reuse.py`; `tests/test_metrics.py`.
- **Thực hiện:** Ghi người/task/revision; chống ghi trùng; truy task bị ảnh hưởng khi revision thay thế; cung cấp số liệu thật cho dashboard.
- **Tiêu chí hoàn thành:** Cùng người/task/revision không tính hai lần; task ảnh hưởng tra được; endpoint metrics có mẫu số và thời gian. TC08/TC09/TC10.
- **Đầu ra bàn giao:** Reuse/metrics API và test log mẫu.
- **Bắt đầu/lưu ý:** Tuần 3, làm đầu tuần trước T21/T26; API reuse/metrics hoàn tất rồi mới chạy pilot chính thức.

**Phân công giữ nguyên:** Theo bảng Văn đã gửi trước trưa thứ Năm 10/12: giữ nguyên phân công đợt này; chưa phân công lại việc giai đoạn sau. Reviewer là dự kiến, chưa ghi nhận xác nhận/duyệt thay thành viên.

<a id="t21"></a>

## T21 — Dashboard số liệu vận hành

- **Owner:** Tạ Xuân Anh Vũ. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 3, 5 giờ dự kiến. **Phụ thuộc:** T20.
- **File cần tạo/sửa:** `src/frontend/js/dashboard.js`; `src/frontend/index.html`; `docs/METRICS.md`.
- **Thực hiện:** Hiển thị số case, thời gian xử lý và lượt reuse từ API metrics; ghi định nghĩa và mẫu số.
- **Tiêu chí hoàn thành:** Đối chiếu đúng 5 sự kiện test; không hardcode số liệu; không có log hiển thị chưa đo. TC10.
- **Đầu ra bàn giao:** Dashboard có truy vết định nghĩa chỉ số.
- **Bắt đầu/lưu ý:** Giữ Vũ thực hiện sau API T20 theo bảng đã gửi; nhãn tuần/giờ là ước lượng gốc, chưa chia lại kế hoạch sau mốc hiện tại.

**Phân công giữ nguyên:** Theo bảng Văn đã gửi trước trưa thứ Năm 10/12: giữ nguyên phân công đợt này; chưa phân công lại việc giai đoạn sau. Reviewer là dự kiến, chưa ghi nhận xác nhận/duyệt thay thành viên.

<a id="t22"></a>

## T22 — Kiểm thử quyền, version và export

- **Owner:** Trần Anh Văn. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 2, 5 giờ dự kiến. **Phụ thuộc:** T15,T18,T19.
- **File cần tạo/sửa:** `tests/test_permissions.py`; `tests/test_versions.py`; `tests/test_exports.py`; `tests/test_reuse.py`; `docs/TEST_MATRIX.md`; `scripts/backup_data.py`; `scripts/restore_data.py`; `tests/test_restore.py`.
- **Thực hiện:** Chạy quyền/version/export và backup/restore cho beta; ghi lỗi thành issue. Hòa kiểm export do Tùng viết. Viết scripts/backup_data.py và scripts/restore_data.py cho TC11; reuse/metrics kiểm ở T30 tuần 3.
- **Tiêu chí hoàn thành:** TC04/TC06/TC07/TC11 có kết quả thật và evidence; lỗi chặn beta được xử lý. TC08/TC09/TC10 để T30 sau khi có T20/T21.
- **Đầu ra bàn giao:** Test matrix và evidence tại tab Nghiem thu; PR tại tab Cong viec.
- **Bắt đầu/lưu ý:** Tuần 2; 5h ước lượng cho kiểm tra beta, backup/restore. Chưa chạy không ghi đạt.

**Bàn giao lại 08/12/2026:** Văn nhận phần thực hiện còn lại theo chỉ đạo trong chat; giữ nguyên công cụ/tài liệu Tùng đã chuẩn bị. Chưa có evidence nghiệm thu, không đánh dấu Done hoặc xác nhận reviewer thay thành viên.

<a id="t23"></a>

## T23 — Chạy pilot thử và tuyển người dùng

- **Owner:** Tạ Xuân Anh Vũ. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 2, 4 giờ dự kiến. **Phụ thuộc:** T11,T22.
- **File cần tạo/sửa:** `docs/PILOT_PROTOCOL.md`; `docs/PILOT_RUNBOOK.md`; ngoài repo: danh sách người tham gia.
- **Thực hiện:** Tuyển người dùng thử; rehearsal luồng beta tạo/tìm/duyệt/version/export, dùng mẫu ghi log theo protocol; kiểm thao tác, không lộ đáp án.
- **Tiêu chí hoàn thành:** Có người tham gia xác nhận; diễn tập ghi đủ trường thời gian/đúng/sai; lỗi thao tác được ghi và sửa.
- **Đầu ra bàn giao:** Runbook và log rehearsal lưu riêng.
- **Bắt đầu/lưu ý:** Sau T11/T22; rehearsal có thể ghi log thủ công. Pilot chính thức chờ reuse T20; thông tin cá nhân lưu riêng.

<a id="t24"></a>

## T24 — Review phạm vi và khóa tính năng

- **Owner:** Tạ Xuân Anh Vũ. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 2, 2 giờ dự kiến. **Phụ thuộc:** T22,T23.
- **File cần tạo/sửa:** `CHECKPOINTS.md`; `CONG_VIEC.md`; `docs/RELEASE_CHECKLIST.md`.
- **Thực hiện:** Vũ chủ trì rà soát phạm vi beta và case, tổng hợp tính năng hoãn/lỗi; Văn chốt ưu tiên và điều kiện chuyển sang pilot.
- **Tiêu chí hoàn thành:** Beta tạo/tìm/duyệt/version/export đủ điều kiện rehearsal; có danh sách tồn đọng và kế hoạch reuse/dashboard tuần 3; Văn xác nhận phạm vi.
- **Đầu ra bàn giao:** Checklist beta và backlog sau MVP.
- **Bắt đầu/lưu ý:** Vũ owner, Tùng reviewer; Văn chốt phạm vi. Không mở thêm AI/3D/plugin.

<a id="t25"></a>

## T25 — Báo cáo mốc 10/12 và 13/12

- **Owner:** Trần Anh Văn. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 2, 2 giờ dự kiến. **Phụ thuộc:** T14.
- **File cần tạo/sửa:** Ngoài repo: báo cáo 10/12 và 13/12; `trong repo: CHECKPOINTS.md`.
- **Thực hiện:** Tổng hợp demo và evidence theo mốc; nêu phần chưa làm và điều chỉnh kế hoạch.
- **Tiêu chí hoàn thành:** Hai mốc có link demo/PR/test thật, rủi ro và cam kết; không đưa báo cáo vào main.
- **Đầu ra bàn giao:** Link báo cáo riêng.
- **Bắt đầu/lưu ý:** Theo mốc tương ứng; không chờ hết T24 mới cập nhật mốc 10/12.

<a id="t26"></a>

## T26 — Chạy pilot chính thức

- **Owner:** Tạ Xuân Anh Vũ. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 3, 6 giờ dự kiến. **Phụ thuộc:** T20,T23,T24.
- **File cần tạo/sửa:** `docs/PILOT_RUNBOOK.md`; ngoài repo/work/: raw log pilot; tab Pilot.
- **Thực hiện:** Chạy baseline/pilot theo protocol; ghi từng lượt bằng dữ liệu thực, giữ raw log và đáp án đã khóa.
- **Tiêu chí hoàn thành:** Mỗi lượt có mã người/case/điều kiện/thời gian/độ đúng; không sửa gold theo câu trả lời. TC12.
- **Đầu ra bàn giao:** Log gốc và dữ liệu nhập tab Pilot.
- **Bắt đầu/lưu ý:** Sau T20/T23/T24; chạy pilot đầu/giữa tuần 3 để còn thời gian sửa và nghiệm thu.

<a id="t27"></a>

## T27 — Sửa lỗi giao diện từ pilot

- **Owner:** Nguyễn Huy Thiên Hòa. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 3, 5 giờ dự kiến. **Phụ thuộc:** T26.
- **File cần tạo/sửa:** `src/frontend/js/cases.js`; `src/frontend/js/search.js`; `src/frontend/js/guidelines.js`; `src/frontend/js/dashboard.js`.
- **Thực hiện:** Chỉ sửa module bị issue pilot; thêm bước tái hiện và kiểm lại UI liên quan.
- **Tiêu chí hoàn thành:** Issue có bước tái hiện, PR sửa và bằng chứng retest trên tình huống cũ; không làm hỏng luồng tạo/tìm/review.
- **Đầu ra bàn giao:** PR sửa lỗi frontend theo từng issue.
- **Bắt đầu/lưu ý:** Sau T26; chỉ sửa file liên quan, không viết lại toàn bộ UI.

<a id="t28"></a>

## T28 — Sửa lỗi dữ liệu và quyền

- **Owner:** Đinh Hữu Minh. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 3, 5 giờ dự kiến. **Phụ thuộc:** T26.
- **File cần tạo/sửa:** `src/backend/routes/`; `src/backend/services/`; `src/backend/models.py`; `tests/test_regressions.py`.
- **Thực hiện:** Sửa lỗi dữ liệu/quyền theo issue; bổ sung regression cho lỗi đã xác nhận; bảo vệ dữ liệu cũ.
- **Tiêu chí hoàn thành:** Tái hiện lỗi cũ rồi test qua sau sửa; revision/release cũ và quyền giữ đúng; có phương án migration nếu đổi schema.
- **Đầu ra bàn giao:** PR backend và regression test.
- **Bắt đầu/lưu ý:** Sau T26; chỉ rõ file thực tế trong issue trước sửa.

<a id="t29"></a>

## T29 — Tổng hợp baseline/pilot và giới hạn

- **Owner:** Tạ Xuân Anh Vũ. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 3, 4 giờ dự kiến. **Phụ thuộc:** T26.
- **File cần tạo/sửa:** `scripts/analyze_pilot.py`; `docs/METRICS.md`; ngoài repo: kết quả baseline/pilot.
- **Thực hiện:** Tính thời gian, độ đúng, reuse từ log thực; đối chiếu tab Pilot và ghi giới hạn mẫu.
- **Tiêu chí hoàn thành:** Tái tính được từ raw log; có số người/số lượt/mẫu số; không có log thì không tạo số liệu.
- **Đầu ra bàn giao:** Script phân tích và link kết quả lưu riêng.
- **Bắt đầu/lưu ý:** Sau T26; dữ liệu cá nhân, báo cáo kết quả không commit vào main.

<a id="t30"></a>

## T30 — Kiểm thử nghiệm thu bản cuối

- **Owner:** Nguyễn Thế Tùng. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 3, 5 giờ dự kiến. **Phụ thuộc:** T20,T21,T27,T28.
- **File cần tạo/sửa:** `tests/test_smoke.py`; `docs/TEST_MATRIX.md`; `docs/RELEASE_CHECKLIST.md`; tab Nghiem thu.
- **Thực hiện:** Chạy lại TC01–TC12 sau sửa lỗi; Hòa kiểm export, Minh kiểm review/restore, Văn kiểm CVAT/pilot.
- **Tiêu chí hoàn thành:** Toàn bộ ca bắt buộc đạt với evidence/ngày kiểm; lỗi chặn đã đóng; chưa chạy không ghi đạt.
- **Đầu ra bàn giao:** Kết quả Nghiem thu và checklist release.
- **Bắt đầu/lưu ý:** Sau T20/T21/T27/T28; kiểm đủ reuse/metrics mới bổ sung; tester khác tác giả phần chính.

<a id="t31"></a>

## T31 — Chuẩn bị demo và báo cáo cuối

- **Owner:** Trần Anh Văn. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 3, 4 giờ dự kiến. **Phụ thuộc:** T29.
- **File cần tạo/sửa:** `docs/DEMO_FLOW.md`; ngoài repo: slide và báo cáo cuối.
- **Thực hiện:** Chuẩn bị kịch bản 5 phút, chọn case, đối chiếu số liệu và nêu giới hạn; lưu slide/báo cáo riêng.
- **Tiêu chí hoàn thành:** Demo có tạo→duyệt→tìm→version→export; số liệu khớp raw log; phân biệt đã làm/roadmap.
- **Đầu ra bàn giao:** Kịch bản trong repo; link slide/báo cáo ngoài repo.
- **Bắt đầu/lưu ý:** Sau T29; chạy thử với Tùng trước bàn giao.

<a id="t32"></a>

## T32 — Quay video demo và kiểm cách chạy

- **Owner:** Nguyễn Thế Tùng. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 3, 4 giờ dự kiến. **Phụ thuộc:** T30.
- **File cần tạo/sửa:** `README.md`; `GUIDE.md`; `src/frontend/README.md`; `src/backend/README.md`; ngoài repo: video demo.
- **Thực hiện:** Cho thành viên khác clone và chạy theo hướng dẫn; quay video dự phòng sau khi test đạt.
- **Tiêu chí hoàn thành:** Người khác chạy từ clone sạch bằng lệnh đã ghi; không cần file riêng trên máy tác giả; video mở được.
- **Đầu ra bàn giao:** PR hướng dẫn đã kiểm + link video riêng.
- **Bắt đầu/lưu ý:** Sau T30; 4h cho clone sạch, kiểm hướng dẫn và quay video. Không tự ghi đạt khi máy khác chưa chạy.

**Giữ phân công cũ:** chưa chuyển T32 cho Văn; việc sau mốc hiện tại sẽ tính khi làm xong đợt này.

**Phân công giữ nguyên:** Theo bảng Văn đã gửi trước trưa thứ Năm 10/12: giữ nguyên phân công đợt này; chưa phân công lại việc giai đoạn sau. Reviewer là dự kiến, chưa ghi nhận xác nhận/duyệt thay thành viên.

<a id="t33"></a>

## T33 — Bàn giao bản cuối và backlog sau pilot

- **Owner:** Trần Anh Văn. **Reviewer:** Trần Anh Văn.
- **Kế hoạch:** tuần 3, 2 giờ dự kiến. **Phụ thuộc:** T30,T31,T32.
- **File cần tạo/sửa:** `CHECKPOINTS.md`; `CONG_VIEC.md`; `docs/RELEASE_CHECKLIST.md`; `README.md`.
- **Thực hiện:** Chốt release/tag sau nghiệm thu; ghi lỗi còn lại, việc sau pilot và owner; dẫn link tài liệu bàn giao.
- **Tiêu chí hoàn thành:** Có tag trỏ đúng commit đã test, hướng dẫn chạy và backlog có owner; báo cáo giữ ngoài main.
- **Đầu ra bàn giao:** Release và tài liệu bàn giao.
- **Bắt đầu/lưu ý:** Sau T30/T31/T32; chỉ tạo release thật khi đạt điều kiện.

## Truy vết nghiệm thu

[Tab Nghiem thu](https://docs.google.com/spreadsheets/d/1m2G86c2vRVnkY17Z9KEA75iBWuXUWj5J-uHEhPuJTVI/edit?gid=1350362792#gid=1350362792) có TC01–TC12 và file kiểm tra tương ứng. T22 kiểm beta ở tuần 2 (quyền, version, export, backup/restore); T30 kiểm đầy đủ sau khi reuse/metrics/dashboard và sửa lỗi hoàn tất ở tuần 3. Không đánh dấu đạt khi chưa chạy; lưu evidence và ngày kiểm thật.

T01/T02 giữ nguyên là task lịch sử. Trạng thái hiển thị trong Google Sheets không thay thế điều kiện review/evidence để được tính Done. Báo cáo của T02/T13/T25/T31 được lưu riêng ngoài repo main.
