# Phần việc Văn — kiểm tra và bàn giao 11/12/2026

Thực hiện: Codex theo yêu cầu Văn. Cơ sở: nhánh `van` cập nhật fast-forward tới `product` tại `cf9d90755393a512b49efa086558a22f91e9c724`; PR #22 của Vũ tại `99b395690acec97058fa66224aca06ed1a42d622` chỉ được đọc, chưa merge. Đây là rà soát kỹ thuật của Codex, không phải chữ ký/approval của Văn, Tùng, Minh hoặc Hòa.

## Đầu ra của Văn

| Task | Đã thực hiện | Điều kiện còn chờ để đóng |
|---|---|---|
| T01/T02 | Giữ phạm vi MVP trong GUIDE; rà hồ sơ | Tùng review; bản gốc báo cáo khởi động/link người nhận mở được. Không tìm thấy bản gốc ở thư mục báo cáo hiện tại, không tạo lại và ghi ngày cũ |
| T03 | Rà phân công, chuẩn bị phiếu xác nhận riêng cho 5 thành viên | Từng người xác nhận task/reviewer/giờ; Tùng review |
| T13 | Soạn báo cáo hồi cứu 06/12 ngoài repo, ghi rõ ngày soạn 11/12 | Evidence T12 tại mốc, bản nộp/phản hồi và Tùng review; không hồi tố kết quả mới thành kết quả 06/12 |
| T15/T22 | Chạy lại suite, health/OpenAPI bằng auth/DB thật trên DB QA riêng; sửa fixture UI sau nút reuse mới | Minh review; giữ evidence T22 ngày 10/12; còn thiếu CVAT/máy thành viên khác |
| T25 | Giữ bản 10/12; bổ sung bản chuẩn bị 13/12 theo trạng thái thực 11/12 | Link nộp/phản hồi thực, T23/T24; không ghi đã đạt ngày 13/12 |
| T31 | Hoàn thiện kịch bản 5 phút, nội dung demo/báo cáo ngoài repo | T29 có kết quả thật và chạy thử cùng Tùng |
| T33 | Lập release checklist và backlog có owner | T30/T31/T32 đạt, Tùng review; chưa tag/release |

## Kiểm kỹ thuật đã chạy

- `.venv/bin/python -m pytest -q`: lần đầu **1 failed, 340 passed, 71 subtests passed**. Test `test_history_and_guideline_render_real_nested_dtos` dùng container giả thiếu `querySelectorAll`, trong khi UI reuse mới gọi hàm DOM chuẩn này. Thêm hàm trả danh sách rỗng vào fixture; giữ mọi assertion snapshot/history/export và code ứng dụng.
- Chạy lại toàn suite: **341 passed, 71 subtests passed**, một cảnh báo deprecation Starlette/httpx. Không có số liệu pilot trong kết quả này.
- `scripts/seed_data.py --check --json`: **30 case / 30 ảnh, 0 lỗi**, 30 cảnh báo CVAT pending; placeholder giữ trong metadata, URL công khai null. Không đồng nghĩa case đã duyệt.
- DB QA migration `0003_t20`, cookie/CSRF/Origin thật: tạo case → review → draft → publish qua route thật. Health `status=ok`, auth/reviews/releases/exports/reuse/metrics=true; OpenAPI có route tương ứng. PNG do fixture tạo; CVAT URL chỉ hợp lệ cấu trúc, không xác nhận job/frame thật.
- PR #22: 10 question ID duy nhất, gold ID khớp, mỗi câu có ba lựa chọn hợp lệ, related case tồn tại; 10 hash ảnh khác nhau, không trùng byte với 30 ảnh seed. Đã xem tổng quan 30 ảnh seed và 10 ảnh PR; kiểm hash không chứng minh độc lập scene hoặc tương đương độ khó.

Evidence riêng: `M14_Project_Reports/evidence/2026-12-11/van-closeout/` cạnh repo: log trước/sau, seed-validation.json, runtime.json, pilot-pr22-structure.json, ảnh tổng quan. DB/user/session QA ở `work/van-closeout-runtime/`, không commit hoặc đưa vào gói báo cáo.

## Kiểm browser reuse mới

Playwright/Chromium trên loopback 8021 với DB QA riêng: đăng nhập reviewer, mở Guideline v1, mở modal reuse, điền task/cảnh/ghi chú và gửi hai lần cùng payload. Cả hai hiển thị thành công; truy vấn DB chỉ có **1 reuse event**, `attempt_id=null`, `data_kind=operational`. Dashboard hiển thị 1 lượt/1 task khớp DB. Đây là operational trong DB QA hoàn toàn riêng, không phải số liệu vận hành thực hoặc pilot. Không nhập attempt/gold hay dùng URL CVAT fixture để ghi đã kiểm job/frame. Evidence: `browser-reuse-db.json` và ảnh dashboard desktop/mobile ngoài repo.

## Review đầu vào của Văn

| Task / owner | Kết quả rà | Phần cần bổ sung |
|---|---|---|
| T04 — Hòa | Đủ 4 wireframe, luồng, loading/rỗng/lỗi/quyền; hợp đồng đề xuất còn khác API hiện hành | Hòa/Minh chốt mapping `pending/approved` sang `open/resolved/needs_info/rejected`; `project/version/limit` sang `project_id/release_id/page_size`; lỗi `error.fields`; role thực annotator/reviewer |
| T06/T16 — Vũ | Seed/ảnh đọc được, ID duy nhất; importer có test migration/idempotence | Chốt guideline bên dưới và evidence nguồn/quyền. Có tác giả/giấy phép trong SOURCES chưa thay xác minh nguồn |
| T07/TC03 — Tùng | Validator/helper có test; 30 seed vẫn pending; thiếu evidence 3 link | Tùng bàn giao link/quyền, Văn mở đối chiếu job/frame; chưa nghiệm thu TC03 |
| T11 — Vũ, PR #22 | Đề mới khớp chủ thể chính trên ảnh tổng quan hơn bản product; cấu trúc JSON/gold đủ | Chốt căn cứ guideline, độ khó trước đo; chưa approve/merge PR #22 |
| T12 — Tùng | Route thật và suite tích hợp chạy được trên DB QA | Log/video luồng hai role có CVAT thật, evidence máy thành viên khác |
| T23/T26/TC12 — Vũ | Có protocol/runbook; sheet lần đọc 11/12 chưa đo | Xác nhận người tham gia/đồng thuận, rehearsal, raw log, scene và participant mapping |
| T24 — Vũ; Văn chốt phạm vi | Giữ MVP 2D người/xe, link/ảnh thủ công; code chính đã tích hợp | Chưa khóa pilot khi T22/T23, dữ liệu/protocol và CVAT chưa được kiểm chéo; Vũ lập biên bản, Tùng review |
| T29 — Vũ | Có script, chưa có raw log thật để đối chiếu | Kiểm hợp lệ từng lượt và mẫu số trước tổng hợp; giữ “Chưa đo” |

## Vấn đề cần khép trước khóa pilot

| ID | Phát hiện cụ thể | Owner / xác minh lại |
|---|---|---|
| VAN-R01 | PR #22 vẫn nói bộ đề tương đương nhưng cặp theo vị trí khác kỹ năng: BASE_01 biển báo / PILOT_01 rider+glare; BASE_02 hai rider / PILOT_02 cargo+ma-nơ-canh; có câu yêu cầu hai quyết định thay vì một | Vũ lập mapping kỹ năng/độ khó và thứ tự/counterbalance, Văn kiểm lại trước kết luận hiệu quả app |
| VAN-R02 | Gold PILOT_02/ADAS-007 nêu thùng cố định thuộc motorcycle nhưng V04 chỉ phân loại xe; R04 nói hình in/biển/màn hình, chưa nói ma-nơ-canh. Motion blur/glare cũng cần căn cứ rõ | Vũ đề xuất guideline, dẫn rule đã review; khóa gold theo phiên bản trước đo |
| VAN-R03 | ADAS-008 xếp bán tải thùng bạt là truck nhưng V01 xếp bán tải car; ADAS-026 bao xe lăn vào box người trong khi R06 chưa quy định người ngồi xe lăn; ngưỡng ≥20% và 12–15px chưa có cách đo/batch chốt | Vũ chốt quyết định nội dung, reviewer xác nhận trước làm đáp án tham chiếu |
| VAN-R04 | Nhân sự chưa xác nhận; Vũ tuần 3 là 20h trên 12h giả định | Văn thu giờ thật trước chốt lịch, giữ owner, không cam kết/chia lại thay nhóm |
| VAN-R05 | Script T29 nhận thời gian/điểm dù thiếu participant/question, nhận thời gian 0 và chưa kiểm finite, chưa loại lặp theo ID lượt; chưa tự đối chiếu gold/hash/protocol | Vũ xác nhận cách kiểm đầu vào bằng script hoặc biên bản độc lập; Văn kiểm mẫu số trước công bố |

Không sửa dataset, protocol, gold hoặc module của thành viên. Các phát hiện là đầu vào để tác giả trả lời; không tự ghi approval hay chuyển task sang Done.
