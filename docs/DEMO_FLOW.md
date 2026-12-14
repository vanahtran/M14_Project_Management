# T31 — Kịch bản demo M14 trong 5 phút

**Bản chuẩn bị hiện hành 14/12:** `product` `8095deb` / PR #33 đã nhận vào `van`, toàn suite 376 test/71 subtest qua. Dùng [hồ sơ 14/12](VAN_CLOSEOUT_20261214.md) để nhận bài và chọn bản rehearsal; đây chưa phải SHA release đã nghiệm thu. Ba link CVAT thật và mẫu MD/PDF đã có, không còn chờ tạo lại. T29 người dùng, buổi chạy cùng Tùng và T32/video vẫn chờ đầu vào thực. Lời dẫn/báo cáo cập nhật ở `../M14_Project_Reports/van-closeout-20261214/`.

Cập nhật 13/12/2026: cơ sở `product` `2ed4af4f52a0b1c576a69d67e8fcca6027b0a64e`. Văn review cuối theo chỉ đạo mới; Tùng phối hợp chạy thử và quay video. Bản QA tổng hợp đã chuẩn bị riêng trong `work/van-qa-20261213/ready`; ảnh/link fixture không thay CVAT thật. Kết quả T29 giữ tách agent QA với pilot người dùng. Xem [phiếu bàn giao](VAN_HANDOFF_20261213.md).

## Cập nhật thao tác đã kiểm 13/12

Codex đã chạy luồng thật hai role trên QA riêng: tạo case/ảnh/link CVAT online → request_info → owner bổ sung/gửi lại → approve → lịch sử → chọn snapshot v1/v1.1 → tải MD/PDF → reuse hai lần không tăng trùng → dashboard năm event → backup/restore. Tạo/publish release bằng API reviewer thật. Đây là rehearsal kỹ thuật của Codex, chưa ghi Tùng/Hòa/Minh tham gia.

CVAT online task 2833105, ba job/frame tại [CVAT_SETUP](CVAT_SETUP.md). Docker/CVAT local không chạy. Nội dung và source hiện hành ở [biên bản phần Văn](VAN_FINAL_CLOSEOUT_20261213.md). Giữ agent QA riêng và ghi pilot người dùng chưa đo; không dùng kết quả này làm số đo hiệu quả người dùng.

## Chuẩn bị

1. Chốt SHA đã nghiệm thu theo [release checklist](RELEASE_CHECKLIST.md). Dùng DB/ảnh demo riêng và backup trước buổi chạy; migrate tới head `0003_t20` theo [auth](AUTH_HANDOFF.md), cài dependency theo [backend](../src/backend/README.md), import theo [SEED_IMPORT.md](SEED_IMPORT.md).
2. Đặt `APP_ORIGIN` đúng origin. Tạo annotator/reviewer bằng CLI nhập mật khẩu kín, mở hai browser profile/context riêng. Không chiếu mật khẩu/cookie/gold.
3. Chuẩn bị case người/xe với ảnh/nguồn được review; một bản v1 và revision mới/v1.1. Ghi project/case/release ID thực vào phiếu buổi chạy. Seed giữ CVAT pending, không tự duyệt.
4. Dùng ba link CVAT thật đã kiểm trong [CVAT_SETUP](CVAT_SETUP.md) và sidecar task 2833105; kiểm lại quyền truy cập khi bắt đầu demo. Không yêu cầu Tùng tạo lại link đã có. URL hợp lệ cú pháp chưa chứng minh job/frame tồn tại.
5. Kiểm `/api/health` và `/openapi.json`: auth/reviews/releases/exports/reuse/metrics đúng môi trường. Capability=true chưa thay thao tác thật.
6. Chuẩn bị MD/PDF v1/v1.1, raw log và kết quả T29 nếu có; chưa có log ghi “Chưa đo”.

## Lời dẫn và thao tác

| Thời gian | Người/thao tác | Kết quả cần thấy |
|---|---|---|
| 0:00–0:30 | Văn giới thiệu M14 lưu/tra quyết định bên cạnh CVAT | MVP bounding box 2D người/xe; link/ảnh thủ công |
| 0:30–1:15 | Annotator tạo case có câu hỏi, ảnh, nguồn, CVAT; tải lại | Dữ liệu lưu bền; thiếu câu hỏi báo lỗi |
| 1:15–2:00 | Reviewer khác tác giả duyệt có lý do/quy tắc; mở lịch sử | Quyền server, annotator không tự duyệt; lưu người/ngày/revision |
| 2:00–2:40 | Tìm theo từ khóa/project/tag/status, mở case và CVAT | Lọc đúng, mở đúng job/frame thật, xóa lọc khôi phục danh sách |
| 2:40–3:35 | Chọn v1 rồi v1.1, xem quyết định thay thế, tải MD/PDF | v1 giữ nguyên; file đúng snapshot, ảnh, tiếng Việt |
| 3:35–4:15 | Bấm “Áp dụng quyết định”, nhập task/cảnh/ghi chú; gửi lại cùng dữ liệu | Không tăng trùng người/task/revision; dashboard đọc API; ghi rõ đây là demo |
| 4:15–5:00 | Văn trình bày kết quả và giới hạn | Người/lượt/mẫu số khớp raw log T29; chưa đo thì ghi “Chưa đo”; dẫn hướng dẫn/video |

Draft/publish hiện dùng API reviewer thật; UI Guideline dùng xem/chọn/xuất. Nếu cần tạo bản ngay, dùng payload [T17](T17_HANDOFF.md) và nói rõ thao tác API. Có thể chuẩn bị hai bản trước để giữ thời lượng. Backup/restore và tranh chấp reviewer dành cho phần hỏi đáp/QA ở [TEST_MATRIX.md](TEST_MATRIX.md).

## Phiếu buổi chạy thử với Tùng

| Trường | Hiện tại |
|---|---|
| SHA, môi trường, ngày giờ | Chờ buổi chạy thật |
| Project/case/release ID, ba link CVAT | ID demo điền khi chạy; ba link CVAT đã có tại CVAT_SETUP |
| Người thao tác hai role | Chờ xác nhận |
| Thời lượng, bước chưa qua | Chưa chạy thử cùng Tùng |
| Evidence/video, Văn review cuối | Chờ |

Bước lỗi phải ghi lỗi và phân biệt evidence đã kiểm với thao tác trực tiếp. Không dùng mock để ghi nghiệm thu hoặc tự xác nhận máy khác đã chạy.
