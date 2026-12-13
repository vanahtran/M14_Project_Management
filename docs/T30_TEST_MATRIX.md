# T30 — Ma trận kiểm thử nghiệm thu TC01–TC12

- **Task:** T30 — Kiểm thử nghiệm thu bản cuối. **Owner:** Nguyễn Thế Tùng. **Reviewer:** Trần Anh Văn.
- **Trạng thái:** **Khung pre-work, chưa chạy nghiệm thu.** Bảng dưới là kế hoạch/ô evidence; mọi ô kết quả để **Chưa kiểm**. Không đánh dấu đạt khi chưa chạy trên app thật.
- **Điều kiện chạy đủ:** sau T20/T21/T27/T28, trên commit đã merge `product`, có database/ảnh thật và tài khoản 2 role.
- **Nguồn chuẩn:** tab Nghiệm thu bên ngoài (TC01–TC12) và tiêu chí trong `CONG_VIEC.md`; tài liệu này chỉ là checklist nội bộ, không thay tab chính thức.

## Cập nhật điều phối 13/12/2026

Bản ứng dụng ứng viên: `product` `2ed4af4`. Văn nhận review cuối tất cả TC; Tùng vẫn chủ trì T30, người chạy test/hỗ trợ giữ nguyên. Các vai trò reviewer trong khung lịch sử bên dưới chỉ là phối hợp kỹ thuật, không thay quyết định này. Full suite 13/12 và kiểm readiness của Codex là evidence kỹ thuật, chưa tự đổi cột kết quả nghiệm thu sang Đạt. Mọi TC phải có actual/SHA/evidence và xác nhận cuối của Văn; phần Văn cũng do Văn chốt theo chỉ đạo trong chat.

## 1. Quy ước

| Nhãn | Nghĩa |
|---|---|
| **Chưa kiểm** | Chưa chạy, không được ghi đạt |
| **Đạt** | Đã chạy đúng bước, có evidence, người review xác nhận |
| **Không đạt** | Có lỗi; mở issue, ghi mã lỗi và commit |
| **Chặn** | Thiếu dependency/môi trường; ghi rõ thiếu gì |

Evidence tối thiểu: commit SHA, lệnh/click, dữ liệu đầu vào, kết quả thực tế, ảnh/log/video, ngày giờ và người chạy. Không dùng ảnh chụp màn hình không thấy dữ liệu hoặc log tự viết.

## 2. Ma trận TC01–TC12

| TC | Nội dung | Task chính | Điều kiện trước | Cách kiểm | Kết quả hiện tại | Evidence cần |
|---|---|---|---|---|---|---|
| TC01 | Tạo case + ảnh, tải lại còn dữ liệu; thiếu trường/ảnh lỗi rõ | T09, T12 | App + DB + `UPLOAD_DIR` chạy | Tạo case 1–5 ảnh; restart; mở detail; thử thiếu `question`, ảnh sai/lớn | **Chưa kiểm** | Request/response, case id, ảnh/hash sau restart |
| TC02 | Tìm/lọc q, project, tag, status, version; rỗng không lỗi | T09, T14 | Có ≥ 30 case seed | Kết hợp bộ lọc, xóa lọc, page rỗng, tiếng Việt có/không dấu | **Chưa kiểm** | Query + kết quả, ảnh UI |
| TC03 | 3 link CVAT mở đúng job/frame; link sai bị báo | T07 | Có 3 link thật + quyền CVAT | Mở từng link, kiểm job/frame; thử placeholder/host sai | **Chưa kiểm** | 3 link thật, ảnh job/frame, người xác nhận |
| TC04 | Annotator không duyệt được; reviewer khác creator duyệt được; chưa login bị chặn | T10, T15 | Auth + 2 role | Gọi trực tiếp API bằng session annotator/creator/reviewer; thiếu CSRF | **Chưa kiểm** | Mã HTTP, response, không có review/revision thừa |
| TC05 | Hai review cùng version: một thành công, một 409, chỉ một revision | T10 | Case `open` đủ ảnh/CVAT | Gửi 2 request song song cùng `expected_version` | **Chưa kiểm** | Hai response, DB chỉ 1 event/revision |
| TC06 | v1 rồi v1.1; snapshot v1 không đổi; truy người/ngày/thay thế | T17, T19 | Module release | Publish v1, sửa case, publish v1.1; đọc lại v1 | **Chưa kiểm** | Release detail v1 trước/sau, UI lịch sử |
| TC07 | Export v1/v1.1 đúng snapshot; ảnh không cắt; tiếng Việt đúng; release thiếu báo rõ | T18, T19 | T17 + ảnh | Export cả hai bản; mở file; thử release id sai/thiếu ảnh | **Chưa kiểm** | File .md/.pdf, ảnh, text tiếng Việt, lỗi 404/409 |
| TC08 | Reuse cùng người/task/revision không đếm hai lần | T20 | API reuse | Gửi trùng tuần tự và song song | **Chưa kiểm** | Response, count trong DB/metrics |
| TC09 | Revision thay thế truy được task bị ảnh hưởng | T20 | Có reuse + revision mới | Gọi impacted-tasks cho revision cũ/mới | **Chưa kiểm** | Danh sách task, query DB |
| TC10 | Metrics khớp 5 sự kiện biết trước; mẫu số/null đúng | T20, T21 | Log mẫu | Tính tay 5 event, so API/dashboard | **Chưa kiểm** | 5 event, số tính tay, response metrics |
| TC11 | Backup/restore database + ảnh snapshot; case/release/ảnh/hash còn | T22 | DB beta + ảnh | Backup, restore sang thư mục mới, so case/release/ảnh/hash | **Chưa kiểm** | Manifest, report restore, so sánh trước/sau |
| TC12 | Mỗi lượt pilot có mã người/case/điều kiện/thời gian/độ đúng; không sửa gold | T23, T29 | Protocol + log | Đối chiếu log gốc với tab Pilot | **Chưa kiểm** | Log gốc (lưu ngoài repo), người xác nhận |

## 3. Test tự động đã có (không thay TC)

Các test dưới đây khóa logic trước khi app lên; chạy trên mọi commit:

```bash
python -m unittest discover -s tests -p "test_reviews.py" -v          # T10: 24 test
python -m unittest discover -s tests -p "test_cvat_url.py" -v         # T07 backend: 9 test
python -m unittest discover -s tests -p "test_cvat_links.py" -v       # T07 helper: 11 test
python -m unittest discover -s tests -p "test_seed_data.py" -v        # T12: 21 test
python -m unittest discover -s tests -p "test_exports.py" -v          # T18: 17 test
python -m unittest discover -s tests -p "test_backup_restore.py" -v   # T22: 16 test
python -m unittest discover -s tests -v                               # toàn bộ
```

Mapping gần đúng:

| Test | Phần của TC |
|---|---|
| `test_reviews.py` | TC04/TC05 logic quyền, version, revision |
| `test_cvat_links.py`, `test_cvat_url.py` | TC03 cấu trúc link; **không** xác nhận job/frame tồn tại |
| `test_seed_data.py` | TC01/TC02 dữ liệu seed; **không** thay API/UI |
| `test_exports.py` | TC07 renderer; **không** thay file/ảnh thật |
| `test_backup_restore.py` | TC11 cơ chế; **không** thay DB beta |

## 4. Phân công review chéo

| Mảng | Người chạy | Người kiểm |
|---|---|---|
| CVAT/TC03, pilot/TC12 | Văn | Tùng |
| Review/version/TC04–TC06 | Minh | Tùng/Văn |
| Export/TC07 | Tùng | Hòa |
| Restore/TC11 | Tùng | Minh |
| Reuse/metrics/TC08–TC10 | Minh/Hòa | Tùng |

Đợt 13/12: người chạy kiểm bàn giao evidence; Văn chốt mọi kết quả Đạt theo chỉ đạo hiện hành. Codex không tự ghi approval của Văn.

## 5. Trình tự chạy đề xuất

1. Chốt commit `product` và môi trường; ghi SHA, phiên bản Python/Node/OS.
2. Chạy toàn bộ test tự động; lưu log.
3. Seed 30 case; kiểm TC01/TC02.
4. Chạy luồng 2 role: tạo → review → tìm → mở CVAT (TC03–TC05).
5. Publish v1/v1.1, export, kiểm ảnh/tiếng Việt (TC06/TC07).
6. Reuse/metrics/dashboard (TC08–TC10).
7. Backup/restore sang thư mục mới (TC11).
8. Đối chiếu log pilot (TC12).
9. Mở issue cho mọi "Không đạt"; sửa xong chạy lại đúng TC đó.
10. Điền tab Nghiệm thu + cập nhật `CHECKPOINTS.md`; chỉ T30 Done khi tất cả TC bắt buộc Đạt.

## 6. Checklist T30

- [x] Khung TC01–TC12 + mapping task/test.
- [x] Quy ước evidence và review chéo.
- [ ] Chạy sau T20/T21/T27/T28.
- [ ] Điền kết quả/ngày/người chạy thật.
- [ ] Đóng issue lỗi chặn.
- [ ] Văn review T30.

Chưa có kết quả thật thì cột kết quả vẫn là **Chưa kiểm**.
