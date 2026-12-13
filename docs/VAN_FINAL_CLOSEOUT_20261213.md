# Văn — kết quả thực hiện và nghiệm thu kỹ thuật 13/12/2026

Codex thực hiện theo ủy quyền mới của Văn trong chat: hoàn thành các phần việc của Văn khi Văn đi có việc; tự tìm đầu vào; dùng CVAT online; được dọn phần thừa cần thiết. Các quyết định kỹ thuật dưới đây đã được thực hiện theo ủy quyền, không còn để Văn quay lại chọn phương án rubric. Không ghi rằng Văn/Tùng/Hòa/Minh trực tiếp làm các thao tác do Codex chạy.

## Bản chốt nhánh tải ảnh trả delta

Sau PR #28, kiểm tra hợp đồng thật của POST attachments cho thấy response chỉ gồm case_id/row_version/attachments. Client đã giữ metadata từ bước PATCH và gộp delta ảnh/version, nên retry resubmit sau upload không gửi PATCH metadata thừa. Test dùng response từ backend/auth thật: trước sửa 5 request, sau sửa 4 request, giữ expected_version=4 và không upload lại ảnh. Lượt GUI/restore ở biên bản PR #28 giữ nguyên phạm vi; bổ sung này được kiểm bằng regression hợp đồng.

Bản code `4b80d71b8c2b0e15dbcee7b21d787a43a70e561a`: toàn suite **376 test/71 subtest qua** trong 41,66 giây; clone sạch/venv riêng cũng **376/71** trong 41,13 giây. Có một cảnh báo dependency hiện có. Các số 375 bên dưới là lượt trước bổ sung này, không bị hồi tố thành số mới.

## Đã hoàn tất trong đợt này

1. Nhận thêm bàn giao Minh `74e892e`, xác minh GitHub Actions thành công ở [run 49080481348](https://github.com/vanahtran/M14_Project_Management/actions/runs/49080481348); đồng thời nhận lượt CI #2 trên `da33936` ([49082472448](https://github.com/vanahtran/M14_Project_Management/actions/runs/49082472448)), PR #29 đã merge; giữ rõ hai bản ứng dụng và test tự động Ubuntu, không gọi đó là người khác đã thao tác UI.
2. Chốt rubric nội bộ theo [bundle v0.2](../data/pilot/versions/rubric-v0.2-20261213/README.md): cargo cố định thuộc xe, giả người không gán pedestrian, bỏ quầng sáng, bán tải dùng car, xe lăn box phần người, 15 px ảnh gốc, trường hợp che khuất mơ hồ chuyển reviewer. Bỏ câu phụ không đủ căn cứ của ADAS-026; sửa reference ADAS-008. Có manifest riêng, chưa có lượt đo mới; đầu vào/gold/ảnh/release cũ không bị ghi đè.
3. Chốt cách dùng báo cáo: số agent chỉ là QA kỹ thuật. Giữ tiêu chí người dùng của Sheet; không đổi thành agent để tự chốt Done. Bộ QA mới không tuyên bố hai tập tương đương độ khó/scene độc lập. Không cần Vũ chạy lại cùng lượt agent cũ chỉ để tạo lại số.
4. Tạo [task CVAT online M14 2833105](https://app.cvat.ai/tasks/2833105), mở đúng ba ảnh/frame. Chi tiết [CVAT_SETUP](CVAT_SETUP.md), [sidecar](../data/cvat/verified-links-20261213.json). Chỉ ba case được kiểm link thật; không ghi cả 30 đã kiểm.
5. Bảo toàn full backup hai bản lo6, kiểm cùng 48 file gốc/192 shape, rồi dọn task cũ 2829797 theo quyền Văn cấp để có chỗ tạo M14. Giữ lo6-fixed 2830649 và lo5 2829793. Backup ở `../M14_Project_Reports/cvat-preserved-20261213/`; khôi phục bằng Create from backup sẽ nhận ID mới. Docker Desktop/CVAT local không chạy.
6. Sửa hai lỗi thấy trong QA thật: [#30](https://github.com/vanahtran/M14_Project_Management/issues/30) thiếu UI owner bổ sung/resubmit; [#31](https://github.com/vanahtran/M14_Project_Management/issues/31) response tìm kiếm cũ ghi đè. Năm test resubmit và một hồi quy search FAIL trước/PASS sau. UI đã retest hai role và đổi nhanh filters; không sửa auth/schema/review repository của nhóm.
7. Cập nhật quickstart/backend/frontend/T32 để bỏ hướng dẫn pre-work lỗi thời; clone sạch với venv/dependency riêng đã kiểm. Chuẩn bị báo cáo hiện hành, phiếu nhận bài và backlog theo owner; hồ sơ ngoài repo, không gửi mail hoặc giả phản hồi mentor.

## Clone sạch và hướng dẫn đã chạy

Từ clone GitHub mới, venv mới cài requirements-dev (không copy DB/uploads/dependency), đã kiểm bản `d0543fadbc34df438bb6675c938dd3df1249e5ca`: **375 test/71 subtest qua** trong 32,63 giây. Đã chạy quickstart: Alembic 0003_t20, CLI tạo hai role qua mật khẩu kín, import bộ v0.2 30 case/30 ảnh/3 link thật/27 pending; lần hai inserted=0, unchanged=30; Uvicorn health đủ capability, anonymous cases 401, login 200 và list 30 case. Server clone sạch đã dừng sau smoke. Đây là cùng máy Văn; không gán thành người khác đã chạy GUI.

## Bản kiểm và evidence

Full suite **375 passed, 71 subtests passed**, 1 cảnh báo dependency, 32,94 giây. Các kiểm chạy trên cây code của nhánh `van` được đưa vào PR #28; sau merge đối chiếu tree và ghi SHA thực vào manifest bàn giao/Sheet. Case và release QA là dữ liệu tổng hợp trên DB/ảnh riêng, không phải pilot người dùng.

- App QA: 127.0.0.1:8034; restore: 127.0.0.1:8035; schema 0003_t20.
- Browser CUA đã quan sát thao tác và ảnh; screenshots nằm trong chat, không bịa đường dẫn PNG lưu cục bộ.
- Evidence số/DB/hash/log/JUnit và export mẫu: `../M14_Project_Reports/final-closeout-20261213/`. DB/credentials/backup QA ở `work/final-closeout-20261213`, không đưa vào Git hoặc gói gửi.
- [Evidence tổng hợp](evidence/van-final-closeout-20261213.json). Các server QA chỉ bật lúc kiểm; trạng thái dừng được ghi khi kết thúc.

## TC01–TC12

“Đạt QA” nghĩa đã kiểm đủ bước kỹ thuật trên môi trường nêu trên bởi Codex theo ủy quyền. Đây không phải tuyên bố có pilot người dùng, video hoặc thành viên khác đã chạy máy riêng.

| TC | Kết quả | Evidence/kết quả thực |
|---|---|---|
| TC01 | Đạt QA | Tạo case bằng UI, thiếu câu hỏi báo lỗi; tải ảnh thật/link CVAT thật; reload còn dữ liệu. Case 6 và ảnh giữ đúng sau restore. |
| TC02 | Đạt QA | Đổi nhanh project/tag/status sau sửa trả 2 case; q không có trả 0; xóa lọc 6; chọn v1 trả 5. Hồi quy response cũ thành công/lỗi không ghi đè. |
| TC03 | Đạt QA online | Mở ba job 4821127/4821128/4821129 thuộc task 2833105; frame 0/1/2 và ảnh ADAS-001/011/030 đúng trong CVAT online. |
| TC04 | Đạt QA | Auth/cookie/CSRF/Origin thật; anon 401, annotator review 403, thiếu CSRF 403; UI annotator không có form duyệt. Test auth/role trong suite đã qua. |
| TC05 | Đạt QA | UI request_info v2 → owner bổ sung v3 → resubmit open v4 → reviewer approve resolved v5, history có actor/ngày/lý do/revision. Test đồng thời 201/409, một event/revision. |
| TC06 | Đạt QA | v1/v1.1 khác revision; UI chọn v1 giữ quyết định cũ; publish bản QA thứ ba qua API thật, JSON/Markdown ba release giữ nguyên sau restore. |
| TC07 | Đạt QA | Tải MD/PDF v1/v1.1 từ nút UI. Mỗi PDF 5 ảnh/5 trang, có tiếng Việt; đã xem toàn bộ trang render. Ảnh/hash thiếu bị chặn trong integration tests. |
| TC08 | Đạt QA | UI ghi reuse cùng payload hai lần, DB chỉ có một event cho task CVAT frame 2. Năm event demo riêng giữ nguyên; race/rollback kiểm bằng tests. |
| TC09 | Đạt QA | Endpoint impacted-tasks của revision cũ trả task đã ghi; đối chiếu revision thay thế. Hồ sơ Vũ 5 revision ×3 task cũng tái tính khớp. |
| TC10 | Đạt QA | Năm event demo chuẩn: dashboard/API đúng 5 case/5 event/5 task; tính tay mean từ timestamp khớp làm tròn API. Cohort pilot rỗng hiện Chưa đo 0/0. |
| TC11 | Đạt QA | Backup/verify/check-only/restore vào đích mới: 13 bảng giống từng hàng trước login, 6 ảnh cùng hash/bytes, 3 release/detail/Markdown đúng; app restore và PDF dùng được. |
| TC12 | Bị chặn | Không có raw log/người tham gia thật được xác nhận. Agent QA có báo cáo riêng, không được ghi thành pilot người dùng hoặc tự đổi tiêu chí. |

## Hồ sơ gốc đã tìm thấy

Sau khi đọc lại note của Sheet và tìm đúng repo A-038, đã tìm nguyên bản `nhat-ky-tuan/tuan-04.md` (Git tạo 03/12, 5f8e1fc/72db10e), `tuan-05.md` (06/12, fa16919) và báo cáo 10/12 `tuan-06.md`. Đã copy nguyên bytes vào thư mục original-reports ngoài repo, ghi hash và nguồn. [Provenance](evidence/original-report-provenance-20261213.json) giữ dấu vết tiếp nhận; không sửa nội dung bản cũ hoặc bịa xác nhận nộp. Đã tái chạy snapshot code 304e68a trong thư mục tạm vào 13/12: đúng 105 unittest qua, củng cố số được ghi trong báo cáo 06/12 mà không hồi tố lượt chạy mới. Các ghi nhận “chưa tìm thấy” trong hồ sơ trước là trạng thái lúc đó, đã được thay bằng kết quả tìm hiện tại.

## Trạng thái từng phần Văn

| Task | Đầu ra đã làm | Phần còn thiếu thực tế |
|---|---|---|
| T01 | Phạm vi MVP và reviewer cuối đã chốt theo chỉ đạo; không mở thêm AI/3D/plugin/UI publish | Không cần quyết định phạm vi kỹ thuật thêm |
| T02 | Đã tìm bản gốc A-038/nhat-ky-tuan/tuan-04.md, có lịch sử Git 03/12; giữ nguyên bytes, hash và bản sao ngoài repo | Hoàn tất tiếp nhận/review báo cáo; chưa khẳng định đã nộp mentor |
| T03 | Ghi Văn nhận điều phối/review, owner giữ nguyên, có phiếu xác nhận | Chưa có đủ xác nhận vai trò/giờ của từng người; không điền thay |
| T13 | Đã tìm bản gốc tuan-05.md lập 06/12, chốt product 304e68a; giữ nguyên đánh giá ĐỎ/chưa tích hợp và link bằng chứng tại mốc | Hoàn tất review báo cáo theo đúng thời điểm; không biến QA mới thành kết quả 06/12, chưa xác nhận nộp mentor |
| T15 | Auth/role/CSRF/Origin được review và kiểm thật; tests + browser hai role | Không có lỗi chặn trong phạm vi đã kiểm |
| T22 | Quyền/version/export/restore có bằng chứng thực, hai lỗi UI mới đã sửa/retest | Phần QA kỹ thuật hoàn tất; không biến thành pilot/máy thành viên khác |
| T25 | Báo cáo 10/12 giữ nguyên, báo cáo 13/12 cập nhật đầy đủ số/khoảng đo/rủi ro | Chưa gửi mentor hoặc có feedback mới; chỉ giao bộ sẵn nộp |
| T31 | Kịch bản và nội dung demo cập nhật; đã đi qua tạo/request_info/resubmit/approve/version/export/reuse/restore | Chưa có số pilot người dùng hoặc buổi phối hợp Tùng; không ghi Tùng đã tham gia |
| T33 | Checklist, manifest bàn giao, backlog có owner và điều kiện release đã chốt | Chưa tag/release cuối khi TC12/T32 còn thiếu; không hạ tiêu chí để ghi hoàn thành |

## Đầu vào còn lại có owner

- **Vũ:** cohort/log người tham gia theo T23/T26/T29; bundle QA v0.2 đã được chuẩn bị, bộ đo hiệu quả vẫn cần thiết kế cân đối theo protocol. Không dùng agent thay người.
- **Tùng/Hòa:** T32, người khác chạy clone/GUI và video thực; CI Ubuntu của Minh và clone sạch trên máy Văn là hai bằng chứng riêng, không điền tên người khác.
- **Từng thành viên/Văn:** xác nhận giờ/role thực và bằng chứng nộp/phản hồi lịch sử nếu có. Đã tìm repo, báo cáo cục bộ, Drive và Gmail liên quan; không tìm thấy nguồn xác nhận mới để điền.

Không còn chờ Văn quay lại chọn rubric hoặc cho phép tích hợp. Những mục trên cần dữ liệu/người thật, không thể hoàn thành bằng việc đổi trạng thái trên Sheet.
