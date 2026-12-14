# Văn — hồ sơ điều phối và nghiệm thu 13/12/2026

**Cập nhật hiện hành 14/12:** xem [chốt hồ sơ và đầu vào còn thiếu](VAN_CLOSEOUT_20261214.md). `van` đã nhận `product` `8095deb` / PR #33; suite 376 test/71 subtest qua. Đọc lại Sheet thấy T07/T10/T18 và T15/T22 đã ghi hoàn thành/duyệt ngày 13/12; TC01–TC11 Đạt QA, TC12 Bị chặn. Mẫu export đã xác minh tồn tại/khớp hash. Các phiếu “chờ” bên dưới giữ làm lịch sử 13/12, không thay trạng thái mới này. T03, T31, T33 vẫn có đầu vào thật còn thiếu theo hồ sơ 14/12.

Thực hiện: Codex theo yêu cầu Văn “làm phần của Văn đi”. Người review/chốt cuối: **Văn** theo chỉ đạo trong chat; không coi nội dung Codex soạn là Văn đã duyệt.

## Kết quả hiện hành sau ủy quyền hoàn tất

Xem [VAN_FINAL_CLOSEOUT_20261213](VAN_FINAL_CLOSEOUT_20261213.md): rubric v0.2 đã được triển khai riêng, ba CVAT online thật đã kiểm, UI bổ sung/resubmit và race bộ lọc đã sửa, TC01–TC11 có evidence QA; TC12 người dùng và T32/nghiệm thu ngoài máy Văn vẫn cần đầu vào thực tế. Các mô tả chờ quyết định/bàn giao bên dưới là hồ sơ lịch sử theo lúc soạn.

## Nhận thêm bàn giao Vũ sau hồ sơ ban đầu

Đã nhận ZIP/raw CSV/JSON và review PR #27 ngày 13/12. [Kết quả review Vũ](VAN_VU_REVIEW_20261213.md) thay các mô tả “chờ raw log agent/VAN-R05 chưa có validator” ở hồ sơ lịch sử bên dưới: tái tính khớp 30 câu, 15 event/15 retry; fingerprint 40 ảnh khớp. Validator được nhận, audit reviewer đã sửa, toàn suite 369 test/71 subtest qua. Pilot người dùng và phê duyệt rubric mới vẫn chờ; không đổi kết quả TC thành Đạt.

## Bản và phạm vi được chuẩn bị

- SHA ứng dụng ứng viên: `2ed4af4f52a0b1c576a69d67e8fcca6027b0a64e` (`product`, PR #25/#26 đã merge). Đây là bản để nhận bài/kiểm, chưa là SHA đã nghiệm thu T30.
- MVP: ADAS 2D người/xe; tạo → duyệt → tìm/CVAT → version → export → reuse/dashboard. Link CVAT/ảnh thủ công; không giao thêm AI/3D/plugin hoặc UI publish.
- Schema đã kiểm trên QA riêng: `0003_t20`. Auth/reviews/releases/exports/reuse/metrics=true; đã đối chiếu đường dẫn OpenAPI.
- Full suite 13/12: **355 passed, 71 subtests passed**, một cảnh báo Starlette/httpx, 32,64 giây. Thực hiện bằng Python 3.11.18/Node 24.12.0 trên máy Văn; không thay evidence máy thành viên khác.
- Kiểm readiness qua TestClient + SQLite migrated/ảnh thật: anonymous cases 401; annotator review 403; thiếu CSRF 403; reviewer review 201; publish 200; MD/PDF 200. Ảnh do QA tạo và CVAT URL là fixture; không chứng minh CVAT thật.
- TC05 tự kiểm: hai reviewer 201/409, chỉ một event/revision. TC11 tự kiểm lại: hai release/snapshot/ảnh/Markdown giữ đúng, app restore/PDF đọc được (xem kết quả riêng).

## Môi trường QA đã chuẩn bị trên máy Văn

| Trường | Giá trị |
|---|---|
| DB | `work/van-qa-20261213/ready/qa.db` |
| Ảnh | `work/van-qa-20261213/ready/uploads` |
| Origin | `http://127.0.0.1:8033` |
| Lệnh chạy | `zsh work/van-qa-20261213/ready/start-qa.sh` |
| Tài khoản QA | `qa_annotator`, `qa_reviewer`; mật khẩu riêng trong `credentials-local.json` cùng thư mục, mode 600 |
| Fixture | Project/case/revision/release đều ID 1, version `qa-v1`, dữ liệu tổng hợp |
| Server | Chưa để chạy nền; script trên khởi động khi người kiểm cần |
| Evidence | `../M14_Project_Reports/van-ban-giao-2026-12-13/evidence/` |

Môi trường này riêng với DB/demo đang dùng. Không copy credentials/DB vào Git hoặc gói báo cáo. Nhóm cần xác nhận DB/ảnh/origin/tài khoản thực dùng; không suy ra máy nhóm đã được triển khai. Fixture không được dùng để chốt dữ liệu/gold/pilot.

## Phiếu nhận và review từng TC

Người chạy kiểm dưới đây giữ theo Sheet; Văn review cuối tất cả. Cột kết quả/ngày nghiệm thu chưa điền Đạt chỉ từ test kỹ thuật.

| TC | Người chạy / hỗ trợ | Điều kiện cần xem | Trạng thái bàn giao |
|---|---|---|---|
| TC01 | Tùng | Tạo/xem case; thiếu trường/ảnh; reload/restart | QA/API có; chờ lượt nghiệm thu nhóm |
| TC02 | Tùng | Kết hợp/xóa bộ lọc, bản effective/lịch sử | QA/API có; chờ lượt nghiệm thu nhóm |
| TC03 | Văn; Tùng cấp đầu vào | Mở và đối chiếu ba job/frame CVAT thật | Chờ ba link thật và quyền truy cập |
| TC04 | Tùng; Minh hỗ trợ | Login/role/CSRF; annotator không duyệt | QA cookie/CSRF thật đã qua; chờ Văn xác nhận |
| TC05 | Minh | Duyệt/lịch sử/resubmit; hai reviewer 201/409 | tc05-result.json: một event/revision; chờ nghiệm thu nhóm |
| TC06 | Tùng; Minh/Hòa hỗ trợ | v1 → v1.1, v1 bất biến, lịch sử thay thế | Test version/restore qua; chờ nghiệm thu nhóm |
| TC07 | Hòa | Mở MD/PDF hai bản, kiểm ảnh/tiếng Việt | QA export thật 200; chờ kiểm chéo trên bản nhóm |
| TC08 | Tùng; Vũ/Hòa hỗ trợ | Reuse UI, retry/đồng thời, liên kết attempt | Test/UI evidence cũ có; chờ lượt nghiệm thu nhóm |
| TC09 | Tùng; Vũ/Minh hỗ trợ | Revision thay thế truy task đã áp dụng | Test có; chờ đối chiếu trên bản nhóm |
| TC10 | Tùng; Vũ/Hòa hỗ trợ | Đối chiếu dashboard với năm event biết trước | Test có; chờ lượt năm sự kiện trên bản nhóm |
| TC11 | Minh | Backup/restore DB+ảnh; mở app/export lại | restore-result.json đã có; chờ nghiệm thu nhóm |
| TC12 | Văn; Vũ tổ chức | Người mới baseline/pilot, đủ raw log, gold khóa | Sheet Pilot chưa đo; agent QA giữ riêng |

Mỗi lượt review ghi: SHA; môi trường; bước/input; expected/actual; evidence; người chạy; ngày/giờ thực; issue/PR/retest; quyết định cuối của Văn. Phiếu CSV để điền giữ ngoài repo. Tùng chủ trì tổng hợp T30; Hòa/Minh/Vũ tiếp tục phần của mình.

## T03 và nguồn xác nhận

Quyết định Văn review cuối đã có nguồn trực tiếp trong chat ngày 13/12; đã đồng bộ TEAM/RULES/CONG_VIEC và Sheet. Không tự xác nhận giờ/role thay các thành viên. Biểu mẫu nhận bài: “Tôi nhận [task], bàn giao tại [SHA/PR], đã kiểm [bước/kết quả/evidence], còn thiếu [đầu vào], giờ sẵn có [thực tế]”. Không gửi tin nhắn thay Văn trong đợt này.

## Hồ sơ phần Văn

| Task | Đã làm trong đợt này | Phần chưa thể đóng |
|---|---|---|
| T01 | Đối chiếu phạm vi hiện hành, giữ MVP và tiêu chí Sheet | Văn xác nhận cuối; không thêm UI publish |
| T02 | Giữ nguyên hồ sơ cũ, không tạo báo cáo mang ngày quá khứ | Cần link/bản gốc báo cáo khởi động và nguồn nộp |
| T03 | Cập nhật reviewer cuối; chuẩn bị phiếu nhận xác nhận | Bốn thành viên và giờ sẵn có chưa có xác nhận mới |
| T13 | Giữ bản hồi cứu 06/12 soạn 11/12 | Cần evidence/link nộp thật tại mốc, không hồi tố kết quả 13/12 |
| T15/T22 | Full suite, auth/CSRF/Origin, readiness và restore tự kiểm | Văn xem evidence, chốt kết quả; CVAT/máy nhóm riêng |
| T25 | Báo cáo 13/12 đã soạn ngoài repo theo SHA thực | Chưa có link nộp/feedback mentor; báo cáo 10/12 giữ nguyên |
| T31 | Cập nhật demo năm phút, slide PowerPoint sáu trang có speaker notes và hồ sơ số liệu | Chờ T29/raw log và diễn tập thật; slide ở `../M14_Project_Reports/van-ban-giao-2026-12-13/slides/M14-demo-2026-12-13.pptx`, cập nhật khi có số cuối |
| T33 | Checklist release/backlog và phiếu ký nhận đã chuẩn bị | Chờ TC/CVAT/pilot/T32; chưa tag/release |

## Việc cần nhận từ nhóm

1. Tùng: ba link CVAT + quyền/evidence; kết quả T30, clone sạch/video T32.
2. Hòa: kiểm file MD/PDF, UI/API mapping và lỗi/retest UI.
3. Minh: xác nhận kiểm review/version/restore trên môi trường nhóm và issue backend nếu có.
4. Vũ: link raw CSV/JSON/báo cáo agent, chốt guideline/gold/protocol, bằng chứng đóng VAN-R01–R03/R05, và cohort người dùng nếu giữ tiêu chí TC12 hiện tại.
5. Văn: xem evidence và chốt từng kết quả, xác nhận môi trường nhóm, hồ sơ/nơi nộp và lịch thực tế.

T24 đã được Vũ ghi Văn chốt ở bàn giao 12/12; hồ sơ hiện hành giữ phạm vi đó, chưa biến xác nhận chuyển lời thành review dữ liệu/gold. Agent QA không dùng thay pilot người dùng trong Sheet. Review cũ đã có không bị đổi người/ngày khi đổi reviewer cuối.

## Kiểm tra cập nhật Sheet

Đã đọc lại 33 ô reviewer, giữ nguyên toàn bộ review lịch sử và 12 kết quả TC Chưa chạy; ghi PD05 ngày 13/12, giữ người chạy kiểm. Đã kiểm bố cục trực tiếp Google Sheets. Tên reviewer ở `Cong viec!L7:L39` và `Quyet dinh!G11` giữ dạng văn bản vì lookup Contacts chưa xác minh được email khớp tên đầy đủ; không tự đoán email.
