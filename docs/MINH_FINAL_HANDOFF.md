# Minh — bàn giao và checklist nghiệm thu sau PR #24

## Trạng thái hiện hành — 12/12/2026

[PR #24](https://github.com/vanahtran/M14_Project_Management/pull/24) đã merge minh → product, merge commit [bf7f4ff](https://github.com/vanahtran/M14_Project_Management/commit/bf7f4ff80491b6392cbc04e58c5b151d68d089c7). Minh xác nhận Văn, Hòa và Tùng đồng ý qua tin nhắn; đã ghi nguồn xác nhận ở [bình luận trước merge](https://github.com/vanahtran/M14_Project_Management/pull/24#issuecomment-7631166228). Đây không phải các GitHub Approve được gửi từ tài khoản ba thành viên.

T05/T09/T17, importer, bản sửa T22, T28-R01 và form liên kết attempt đã bàn giao kỹ thuật. T28 tiếp tục nhận lỗi pilot; nghiệm thu cuối TC05/TC11 trên SHA/môi trường nhóm vẫn CHƯA CHẠY trong lần cập nhật này. Chỉ sửa tài liệu qua Chrome Browser Use, không chạy lệnh/test, không đọc/ghi/migrate/restore DB đang dùng. Không mở thêm scope UI guideline hoặc auth/review/export.

Các đoạn bên dưới mục Lịch sử là mốc cũ. “Chưa merge”, “chưa có browser retest” và “chờ review PR #24” trong hồ sơ lịch sử không thay thế trạng thái hiện hành ở đây. Duyệt PR không xác nhận pilot, CVAT hoặc triển khai máy nhóm đã hoàn tất.

## Chỉ mục evidence để bàn giao

| Phạm vi | Evidence trong repo | Kết quả và giới hạn |
|---|---|---|
| TC05 review đồng thời | [tc05-result.json](evidence/minh-pr24/tc05-result.json) | Hai reviewer qua auth/CSRF/Origin thật cùng expected_version=1: 201/409, một review/một revision, resolved/version 2; DB QA |
| TC11 restore | [restore-result.json](evidence/minh-pr24/restore-result.json) | 13 bảng so khớp trước login; hai release/revision/item; snapshot/detail và Markdown giữ nguyên; ảnh cùng bytes/SHA256; PDF xuất được; FK/integrity sạch. Không cam kết PDF giống từng byte |
| Nhóm nhận bàn giao | [run-summary.json](evidence/minh-pr24/run-summary.json) | 76 test nhận review; số 340 full suite là mốc cũ, không phải full suite mới nhất |
| Kiểm lại sau T28 | [recheck-20261212.json](evidence/minh-pr24/recheck-20261212.json) | 342 passed, 1 skipped, 71 subtests; TC05/TC11 tái xuất ở mốc trước form attempt |
| Form attempt và phản hồi chậm | [attempt-ui-review-20261212.json](evidence/minh-pr24/attempt-ui-review-20261212.json) | Full suite ở code head 1324119: 354 passed, 1 skipped, 71 subtests; skip symlink Windows |
| Chrome thật | [MINH_REUSE_BROWSER_20261212.md](MINH_REUSE_BROWSER_20261212.md) | Double click, retry, đóng/mở khi pending và success/422 cũ; 33 test liên quan qua; 3 event/3 audit trong DB QA; dữ liệu tổng hợp, không phải pilot người dùng |
| Seed/demo 30 case | [SEED_IMPORT.md](SEED_IMPORT.md), lịch sử demo bên dưới | 30 case/30 ảnh; rerun không trùng; CVAT pending. Chưa xác nhận DB máy nhóm |

Chi tiết log/JUnit giữ ngoài Git ở M14_Project_Reports/evidence/2026-12-11/minh-pr24-review/, 2026-12-12/minh-pr24-recheck/, minh-attempt-ui-review/ và minh-reuse-browser/. Repo chỉ chứa kết quả tổng hợp; không đẩy DB, credential, cookie/session/token hoặc thông tin người dùng. Evidence cũ giữ nguyên ngày/SHA, không đổi thành kết quả sau merge. Xem thêm [bàn giao evidence](evidence/minh-pr24/README.md).

## Checklist chuẩn bị nghiệm thu TC05/TC11 — chưa ghi Đạt

### Phiếu lượt kiểm

| Trường | Giá trị cần điền khi thực chạy |
|---|---|
| SHA product kiểm | Chưa chốt cho T30; bf7f4ff chỉ là mốc tích hợp PR #24 |
| Người kiểm/người xác nhận | Minh kiểm review/restore; Tùng điều phối T30, Văn xác nhận bản/môi trường |
| Ngày giờ, OS, Python/Node/dependency | Chưa ghi; điền theo thực tế |
| DB QA / upload QA / origin / backup / restore target | Chưa cấp; mọi đường dẫn phải riêng, không trỏ DB đang dùng |
| Tài khoản QA và vai trò | Owner annotator + hai reviewer độc lập; không ghi password vào evidence |
| Actual, log/JUnit, ảnh, lỗi/PR retest | Chưa chạy; không dùng kết quả cũ để tích Đạt |

### Điều kiện trước khi chạy

- [ ] Văn/Tùng chốt SHA và môi trường kiểm; ghi phiên bản schema thực tế, không chỉ nhìn tên nhánh.
- [ ] Dựng DB/ảnh QA riêng trên đúng SHA; dùng fixture tổng hợp, không tự duyệt seed CVAT pending.
- [ ] Xác nhận database_url, UPLOAD_DIR và APP_ORIGIN đều thuộc QA; restore target và backup tách nhau, không chứa nhau, không nằm trong DB/ảnh đang dùng.
- [ ] Tài khoản owner và hai reviewer khác owner, session/CSRF/Origin thật. Không bypass auth hoặc sửa role client.
- [ ] Ghi dấu vết trước/sau cho QA; nếu có đối chiếu DB được bảo vệ, chỉ hash/đọc, không migrate/ghi/checkpoint DB đang dùng.

### TC05 — review đồng thời

- [ ] Tạo case tổng hợp hợp lệ có ảnh trong DB QA, ghi id/status/row_version ban đầu.
- [ ] Hai reviewer độc lập gửi approve cùng expected_version, đồng thời trên cùng case.
- [ ] Expected: đúng một 201 và một 409; chỉ một review event/một decision revision; status resolved, row_version tăng đúng một lần. Với fixture version 1, sau kiểm là version 2.
- [ ] Đối chiếu reviewer thắng/ngày/lý do/revision và audit thật; response thua không ghi thêm dữ liệu.
- [ ] Annotator và request thiếu/sai CSRF bị chặn đúng hợp đồng, không làm biến đổi case; không suy ra quyền từ UI.
- [ ] Lưu payload đã lọc, status response, counts/assertion, log/JUnit và SHA. Mở issue nếu lệch; chạy lại tình huống cũ sau sửa.

### TC11 — backup/restore đủ dữ liệu

- [ ] Fixture QA có hai decision revision và hai published release (v1/v1.1), snapshot/item và ảnh thật; ghi id/hash/detail/Markdown làm chuẩn trước backup.
- [ ] Backup SQLite bằng backup API và ảnh qua công cụ T22; luôn truyền DB/ảnh/out rõ ràng. Không dùng mặc định data/app.db, không copy nóng file .db bỏ quên WAL.
- [ ] Verify manifest/hash/migration; chạy check-only rồi restore vào target QA mới, không dùng --force với dữ liệu có sẵn.
- [ ] So khớp toàn bộ hàng/tập bảng của nguồn QA và bản restore trước login; hai revision/release/item và current pointer còn đúng. Không cố định 13 bảng nếu schema bản cuối đã đổi.
- [ ] Release detail/snapshot và Markdown v1/v1.1 giữ nguyên; mọi ảnh đủ bytes/size/SHA256. PDF xuất được và kiểm tiếng Việt/ảnh/nội dung; không yêu cầu bytes PDF giống tuyệt đối.
- [ ] PRAGMA integrity_check=ok, foreign_key_check không có lỗi. App QA mở lại bản restore đọc đúng case/release/ảnh; kiểm session/quyền/CSRF/logout và retry reuse không tăng trùng.
- [ ] Kiểm negative trên bản sao QA: manifest path Windows/UNC/traversal, ảnh/hash hỏng, restore chồng backup hoặc target không rỗng đều bị từ chối, backup gốc giữ nguyên.
- [ ] Lưu manifest đã lọc, bảng đối chiếu, hash, log/JUnit, ảnh/PDF mẫu riêng; không commit DB/credentials.

### Tham chiếu cho người chạy test

Các lệnh dưới đây chỉ là chuẩn bị, CHƯA chạy trong lần sửa tài liệu này. Chỉ thực hiện trong checkout/venv QA đúng SHA với env trỏ DB/ảnh QA riêng; pytest dùng fixture tạm.

~~~text
python -X utf8 -m pytest -q tests/test_t10_t18_integration.py
python -X utf8 -m pytest -q tests/test_t22_restore_integration.py tests/test_backup_restore.py tests/test_t22_path_regressions.py tests/test_pr19_review_regressions.py
~~~

Đây là hai nhóm hồi quy liên quan, không thay toàn bộ T30. Theo [T22_BACKUP_RESTORE.md](T22_BACKUP_RESTORE.md), luôn cấp đường dẫn QA cho --db/--images/--out và --backup/--target; xem --check-only trước restore. Không chạy restore vào DB demo/nhóm đang dùng trong checklist này.

### Phiếu kết quả và đóng việc

| Ca | Expected | Actual / evidence / issue | Trạng thái |
|---|---|---|---|
| TC05 | 201/409, một review/revision, version đúng, không ghi nhầm quyền | Chưa chạy trên SHA T30 | Chờ |
| TC11 | Đủ release/snapshot/ảnh; hash/integrity/FK đúng; app/export dùng được | Chưa chạy trên SHA T30 | Chờ |

- [ ] Minh ghi kết quả thực; Tùng/Văn xác nhận phạm vi và môi trường, gắn link tại tab Công việc/Nghiệm thu. Lần này chưa cập nhật Sheets.
- [ ] Có lỗi dữ liệu/quyền: tạo issue T28, bước tái hiện, expected/actual, file liên quan, test hồi quy và retest; bảo vệ snapshot/revision cũ.
- [ ] Nếu pilot thật không phát sinh lỗi: cần biên bản có nguồn để chốt T28, không ghi Done chỉ vì không có issue trên GitHub.
- [ ] T26/T29 của Vũ, CVAT T07 của Tùng, T30/T32 và quyết định release/tag của nhóm vẫn chờ evidence riêng; không tự nhận hoặc đóng thay.

## Lịch sử bàn giao trước merge PR #24

**Cập nhật 12/12:** thông tin bên dưới ghi mốc demo ban đầu. Bản kiểm mới nhất trên PR #24 và trạng thái sẵn sàng bàn giao xem [MINH_REVIEW_20261211.md](MINH_REVIEW_20261211.md) và [T28_TECHNICAL_REHEARSAL.md](T28_TECHNICAL_REHEARSAL.md). T28-R01 từ diễn tập kỹ thuật đã sửa và có hồi quy; tiếp tục chờ phát sinh từ pilot thật, không còn mô tả toàn bộ T28 là chưa có đầu vào. Codex đã tự rà các phạm vi Văn/Hòa/Tùng theo yêu cầu Minh, không ghi thay approval của tài khoản thành viên.


Đối chiếu product f89eab1 ngày 10/12/2026. PR #19 đã merge; nhánh minh đồng bộ product, gồm UI/API của Hòa và QA mới của Văn. Không thực hiện merge PR trong lần bàn giao này.


## Đã thực hiện


- T05/T09/T17: schema/API, case/upload/SQLite, revision và release snapshot đã merge.
- Importer 30 case: transaction/rollback/idempotency; scripts/seed_data.py --check tại product f89eab1 đạt 30 case/30 ảnh, 0 lỗi, 30 cảnh báo CVAT pending. Không coi placeholder là link thật hoặc evidence duyệt.
- T15/T22 review: auth/quyền/session/CSRF, restore hai revision/hai release/snapshot/ảnh/Markdown/PDF đã kiểm trên DB tạm. Lỗi path Windows, containment và restore đè cây backup đã sửa, thêm hồi quy và merge qua PR #19.
- Nhận seed Vũ vào bản demo riêng mới tại `%LOCALAPPDATA%/GuidelineHubDemo/M14-product-f89eab1`: sao chép nhất quán DB demo đã import bằng SQLite backup API, nâng schema 0002_t17 → 0003_t20, chạy preview/apply/rerun importer nguồn hiện hành. Hai lượt apply đều inserted=0, unchanged=30, copied_images=0. Không làm lại hoặc nhân đôi case đã nhập.
- Demo mới có 30 case open/demo, 30 ảnh, 0 review/revision/release; CVAT pending đủ 30. verification.json và preview/apply/rerun.json nằm ngoài repo cùng DB; start-demo.ps1 mở app loopback port 8014. Credentials annotator giữ kín trong demo-login.txt, không commit/chia sẻ công khai.
- Hash DB đang dùng, DB demo cũ và WAL/SHM không đổi so với evidence review trước. Không migrate DB đang dùng, không tự duyệt dữ liệu, không tạo tài khoản reviewer thay người điều phối.


## Nhận và kiểm trên máy nhóm


Văn xác nhận đường dẫn DB/ảnh demo nhóm thực sự dùng; bản demo mới hiện chỉ ở máy Minh, chưa phải xác nhận đã triển khai máy nhóm. Dùng hướng dẫn SEED_IMPORT.md nếu cần import vào DB nhóm khác. Không copy cookie/credential hoặc đẩy DB lên Git. Người điều phối cấp reviewer riêng; Tùng bổ sung link CVAT thật rồi reviewer khác owner mới duyệt/phát hành. Không dùng seed pending để giả lập nghiệm thu CVAT hay tự nâng dữ liệu demo thành pilot.


## Ranh giới còn lại


- Hòa/Vũ: xác nhận hành động UI ghi reuse nếu kịch bản yêu cầu; Minh cung cấp API/model và sửa lỗi backend có bước tái hiện.
- Tùng: link CVAT thật/evidence T07. Văn/Tùng: nghiệm thu nhóm/T22/T30, backup/restore trên DB nhóm và video/clone sạch theo phân công.
- T28 của Minh phụ thuộc pilot T26: tiếp nhận lỗi dữ liệu/quyền, tái hiện rồi sửa và thêm hồi quy. Không đánh dấu T28 Done trước pilot hoặc nhận thêm tính năng thay thành viên.
- Bảng Công việc/Nghiệm thu: gắn link PR #7/#10/#13/#16/#18/#19 và evidence T15/T22/demo phù hợp; ghi người thực kiểm. Lần này không cập nhật Google Sheets hoặc gửi tin nhắn thay nhóm; không ghi approval của thành viên khi chỉ có Codex tự kiểm.

