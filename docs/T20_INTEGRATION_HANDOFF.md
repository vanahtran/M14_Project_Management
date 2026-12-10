# Bàn giao tích hợp reuse/metrics PR #15

10/12/2026 · Minh sửa theo yêu cầu của người dùng · nhánh `minh`, PR vào `product`. Đây là kết quả tự rà của Codex, không phải approval của Văn/Tùng/Vũ. Chưa merge PR.

## Cơ sở tích hợp

- Giữ code Vũ ở PR #15 (`4291990`), đồng bộ `product` (`d6fcef9`, có UI T14/T19 của Hòa) và ghi nhận ancestry `main` (`7ac9337`) trên `minh`.
- Xử lý năm file xung đột: app giữ cả router reuse và `install_review_export`; hai test health dùng schema `0003_t20` và capability đã tích hợp; index/app JS giữ guideline/lịch sử và thêm dashboard.
- Không sửa module auth, dependency quyền/CSRF, repository hoặc route review/export. Không thêm đường duyệt case và không thay DB đang dùng/DB demo riêng.
- Suite phát hiện `product` T14 đã thay validator CVAT chung bằng regex đơn giản trong `cases.js`; khôi phục lời gọi helper chung để chặn host/frame sai hoặc helper chưa tải, giữ các phần tìm kiếm/lọc của Hòa. Test frontend sẵn có bắt được hồi quy này.

## Bốn lỗi đã sửa

| Lỗi | Hành vi sau sửa |
|---|---|
| Suy participant từ người ghi log | So `User.participant_code` với attempt; từ chối mapping thiếu/sai; nhận attempt của đúng participant dù reviewer ghi hộ |
| Attempt demo thành event pilot | Chỉ nhận attempt pilot thật; không đổi loại dữ liệu case nguồn; pilot vẫn dùng được case demo đã phát hành |
| Bỏ qua kết quả validator CVAT | Kiểm `CvatUrlInfo.ok`, dùng allowlist Settings kể cả danh sách rỗng, lỗi trả 422 trước khi ghi |
| Hai retry đồng thời trả lỗi UNIQUE | Rollback khi tranh chấp, đọc lại event và so toàn bộ metadata; cùng payload trả 200 dedupe, khác payload trả 409, chỉ một audit |

Event/audit ghi cùng transaction. Con trỏ current release được kiểm lại sau insert/khóa ghi SQLite; nếu vừa có release mới thì rollback, không nhận lượt mới trên bản cũ. Retry event đã tạo đúng vẫn được trả lại sau khi guideline thay đổi.

## Kiểm tra và chạy

```powershell
$env:PYTHONUTF8 = '1'
.\.venv\Scripts\python.exe -X utf8 -m pytest -q
node --check src/frontend/js/app.js
node --check src/frontend/js/dashboard.js
```

Test mới ở `tests/test_reuse_regressions.py` dùng auth/CSRF/Origin thật và luồng tạo case → reviewer duyệt → phát hành → reuse → metrics, kiểm cả export Markdown/PDF. Test tranh chấp buộc cả hai request đọc chưa có event trước khi ghi; không chỉ thử hai POST nối tiếp. Test lỗi audit xác nhận rollback không để event mồ côi.

Kết quả cục bộ ban đầu 10/12/2026 tại `4fbfdf8`: **285 passed, 71 subtests passed** cho toàn suite, gồm **17 ca hồi quy mới**; một cảnh báo deprecation TestClient/httpx từ dependency. Bảy ca kiểm độc lập đã FAIL trên PR #15 gốc đều PASS sau sửa. Ruff các file Python sửa và `node --check` cho app/cases/dashboard đều đạt. Kết quả này không phải nghiệm thu UI trên máy thành viên khác.

## Sửa hai lỗi phát hiện khi tự review PR #18

- Retry đọc chưa có event, request khác ghi xong rồi publish: trước khi trả `RELEASE_NOT_CURRENT`, service đọc lại khóa UNIQUE và so metadata với event đã commit. Payload giống trả 200 cùng id/created_at; khác metadata trả `DUPLICATE_CONFLICT`, không ghi đè. Lượt mới thực sự trên release cũ vẫn bị chặn. Không đổi transaction publish hay auth/review/export.
- Dashboard đánh số lượt tải và chỉ render dữ liệu/lỗi từ lượt mới nhất, tránh phản hồi cũ ghi đè bộ lọc vừa chọn. Không đổi API hoặc cách tính metrics.
- Thêm 6 ca hồi quy (2 API và 4 JS đảo thứ tự success/error); cả 6 FAIL trên code trước sửa và PASS sau sửa. Nhóm reuse/metrics/dashboard: **27 passed**. Test dùng dữ liệu tạm; không thay DB đang dùng hoặc DB demo riêng.
- Kiểm toàn suite sau sửa: **291 passed, 71 subtests passed**, một cảnh báo dependency TestClient/httpx. Ruff các file Python sửa, Node syntax dashboard và diff check đạt. Diff không đổi auth/dependencies/integration hoặc repository/route review/export; chưa merge PR.

Migration mới `0003_t20` từ Vũ tạo `answer_attempts`/`reuse_events`; health trả `503 SCHEMA_NOT_READY` nếu thiếu hai bảng, tránh báo sẵn sàng metrics trên DB T17 cũ. Test upgrade DB T17 đã có auth/session/review/release kiểm giữ snapshot/export, audit, foreign key và ghi reuse sau upgrade. Khi triển khai sau review cần backup DB/ảnh rồi chạy Alembic upgrade trên đúng môi trường theo hướng dẫn backend. Lần sửa này chỉ migrate DB tạm của test. Không tự đổi participant mapping trong dữ liệu thật; người điều phối pilot phải xác nhận mapping trước khi đo. API nhập/chấm attempt không nằm trong thay đổi này.

Phần cần nhóm nghiệm thu riêng: click luồng UI đầy đủ trên máy khác, participant/protocol pilot thật và số liệu thực. Test backend không thay nghiệm thu người dùng.
