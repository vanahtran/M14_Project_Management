# T05 — Bàn giao nhanh cho Hòa và Tùng

**Minh · 05/12/2026 · Nhánh `minh` → [PR #3 vào `product`](https://github.com/vanahtran/M14_Project_Management/pull/3).** Trạng thái: tài liệu chờ review; chưa có code T09 hoặc API chạy được. Các endpoint dưới đây là hợp đồng để thống nhất trước khi triển khai.

## 1. Phương án đề nghị chốt

**Python 3.11 + FastAPI/Pydantic + SQLAlchemy/Alembic + SQLite; frontend HTML/CSS/JavaScript.** Frontend và `/api` cùng origin; ảnh lưu file riêng, metadata trong database. Dùng session cookie, role kiểm phía server. Giữ bản đồ file hiện có của nhóm; T09 mới khóa dependency sau kiểm tương thích.

## 2. Hòa — đối chiếu bốn màn hình T04/T08

Mọi đường dẫn sau có tiền tố `/api`; gọi tập trung qua `src/frontend/js/api.js`.

| Màn hình | Hợp đồng cần dùng |
|---|---|
| Danh sách/tìm kiếm | `GET /cases`: `q`, `project_id`, `tag`, `status`, `page`, `page_size`; trả `{items,page,page_size,total}` |
| Tạo case | `GET /projects` để chọn project; `POST /cases` multipart gồm `metadata` JSON và `images` lặp; thành công 201 trả CaseDetail |
| Chi tiết | `GET /cases/{id}`; ảnh lấy qua `GET /attachments/{id}` có session; hiển thị câu hỏi, CVAT, trạng thái và quyết định nếu có |
| Review | `GET /cases/{id}/history`, `POST /cases/{id}/reviews` do Tùng triển khai T10; UI dùng `permissions` từ server |

- Metadata bắt buộc: `project_id`, `title`, `question`, `image_source_ref`, `image_source_note`. Có thể thêm `description`, `category`, `tags`, `cvat_url`; xem JSON đầy đủ trong [API, mục 4](API.md).
- Tạo case kèm 1–5 ảnh JPEG/PNG, tối đa 5 MiB/ảnh. Client không gửi `created_by`, `role`, `status` hoặc thời điểm hệ thống.
- Giữ `id` số nội bộ riêng với `case_code` như `ADAS-001`. Giữ `row_version` mới nhất để gửi `expected_version` khi sửa/review.
- `401`: yêu cầu đăng nhập; `403`: báo thiếu quyền; `409`: báo xung đột và tải lại; `422`: hiển thị lỗi từng trường; upload quá lớn `413`.
- Login/me trả `csrf_token`; gửi `X-CSRF-Token` cho POST/PATCH có session, trừ login. Không tự suy quyền từ nút đang hiện.
- Có đủ trạng thái tải/rỗng/lỗi; dùng `/health.capabilities` để ẩn/khóa phần chưa triển khai. T09 trước T17 trả `409 FEATURE_NOT_READY` nếu chọn `release_id` hoặc `scope=effective`.

## 3. Tùng — giao tiếp module review T10 và tích hợp T12

Tùng sở hữu `routes/reviews.py`, `services/review_service.py`, test review và tích hợp. Minh cung cấp `db.py`, `models.py`, `auth.py` và dependency `get_current_user`/`require_reviewer`; thống nhất thay đổi file lõi trước khi sửa song song.

| Action | Điều kiện và kết quả |
|---|---|
| `request_info` | `open` → `needs_info`; bắt buộc `reason`, không tạo revision |
| `reject` | `open/needs_info` → `rejected`; bắt buộc `reason`, không tạo revision |
| `approve` lần đầu | `open` → `resolved`; có ảnh và CVAT thật; ghi decision revision bất biến |

Body approve minh họa; ID và nội dung không phải quyết định đã được phê duyệt:

```json
{"expected_version":1,"action":"approve","reason":"Lý do minh họa để review hợp đồng.","decision_text":"Nội dung xử lý do reviewer xác nhận.","guideline_ref":"R01","supersedes_revision_id":null,"change_reason":null}
```

Server lấy người/thời điểm duyệt từ session/hệ thống. Chỉ reviewer khác người tạo case được duyệt; annotator gọi API trực tiếp vẫn phải bị chặn. Event review + revision + trạng thái/version case + audit cùng một transaction; version cũ trả 409, không tạo revision trùng.

Auth tối thiểu cần có trước khi mở review ở T10; Minh/Tùng cần xác nhận thứ tự bàn giao, T15 hoàn thiện quyền sau đó. T07 bổ sung host và ba link CVAT thật; placeholder seed giữ `cvat_url=null`, chưa đủ điều kiện approve. Import seed T12 giữ `reference_answer` làm ghi chú nháp cho reviewer, không tự tạo approved revision.

## 4. Ranh giới phiên bản và phản hồi cần nhận

`resolved` nghĩa đã có quyết định, có thể vẫn **chưa phát hành**. T17 mới tạo release snapshot; T18 export theo `release_id`; T20 ghi reuse/metrics. Quyết định chính thức để reuse phải thuộc release hiện hành; dữ liệu demo và số liệu đo thực được phân biệt rõ.

- [ ] **Hòa:** xác nhận bốn màn hình dùng được DTO, multipart, phân trang, lỗi và quyền; nêu trường/hành vi cần sửa nếu có.
- [ ] **Tùng:** xác nhận model/auth interface, ba action review, transaction và cách nhận CVAT/seed; nêu vướng ở T10/T12 nếu có.

Ghi phản hồi gắn commit đã đọc theo [mẫu review của nhóm](templates/REVIEW_RECORD.md), gồm phần đồng ý/cần sửa và lý do; checklist trên chưa phải xác nhận thay hai thành viên. Reviewer T05 là Hòa. Không tự ghi Done/nghiệm thu khi chưa có phản hồi thật.

Chi tiết có thẩm quyền: [ARCHITECTURE](ARCHITECTURE.md) · [DATA_MODEL](DATA_MODEL.md) · [API v0.1](API.md). Trang này chỉ tóm tắt; nếu phát hiện lệch hợp đồng, sửa đồng bộ trong PR trước khi code.
