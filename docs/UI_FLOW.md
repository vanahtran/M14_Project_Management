# M14 — Luồng giao diện và Wireframe (T04 · Đồng bộ theo API & Code thực tế)

- **Task:** T04 — Phác thảo 4 màn hình chính (đồng bộ theo [API.md](API.md) và `src/frontend/`)
- **Owner:** Nguyễn Huy Thiên Hòa
- **Reviewer:** Trần Anh Văn
- **Mục đích:** Thống nhất luồng thao tác, trạng thái case, phân quyền xác thực, trường dữ liệu và mã lỗi giữa Frontend (`src/frontend/`) và Backend (`src/backend/`).

---

## 1. Sơ đồ luồng đi/đến giữa các màn hình

```mermaid
flowchart LR
    A["Đăng nhập<br/>(/login.html)"] -->|"Login thành công<br/>(m14_session + CSRF)"| L["1. Danh sách & Tìm kiếm<br/>(/index.html#/cases)"]
    L -->|"Click '+ Tạo case mới'"| C["2. Tạo case mới<br/>(#/cases/new)"]
    C -->|"POST /api/cases thành công"| D["3. Chi tiết & Review case<br/>(#/cases/:id)"]
    C -->|"Hủy"| L
    L -->|"Click vào 1 case"| D
    D -->|"Quay lại danh sách"| L
    D -->|"Reviewer (khác người tạo)<br/>mở form Review / Thay đổi quyết định"| D
    L -->|"Menu Guideline / Lịch sử / Dashboard"| G["Guideline (#/guidelines)<br/>Lịch sử (#/history) · Dashboard (#/dashboard)"]
```

### Quy tắc xác thực & phân quyền thực tế
- **Chưa đăng nhập (`401 AUTH_REQUIRED`):** Không có chế độ `anonymous` đọc dữ liệu nghiệp vụ. Mọi endpoint `/api/projects`, `/api/cases`, `/api/guideline-releases`, `/api/reuse-events` đều yêu cầu cookie `m14_session` (HttpOnly). UI hiển thị nút **Đăng nhập** dẫn về `/login.html`; các thao tác ghi (`POST`/`PATCH`) bắt buộc kèm header `X-CSRF-Token`.
- **Annotator:** Xem danh sách, xem chi tiết, mở link CVAT, **tạo case mới**, sửa/resubmit case của chính mình khi ở trạng thái `open` / `needs_info`, và ghi nhận áp dụng quyết định (`POST /api/reuse-events`). Không thấy form Review; nếu gọi API duyệt sẽ nhận `403 FORBIDDEN`.
- **Reviewer:** Có toàn bộ quyền của Annotator + quyền duyệt/cập nhật quyết định trực tiếp trong trang **Chi tiết case (`#/cases/:id`)** *(trừ case do chính mình tạo)*, phát hành Guideline Release và xem Dashboard (`/api/metrics`).

---

## 2. Chi tiết 4 màn hình chính (T04)

### Màn hình 0 — Đăng nhập (`/login.html`)
- **Mục đích:** Xác thực tài khoản qua `POST /api/auth/login`, nhận cookie `m14_session` và `csrf_token` trong bộ nhớ trang, sau đó tự động chuyển về `/index.html#/cases`.
- **Hiển thị trên thanh điều hướng:** Khi đã đăng nhập, nút `Đăng nhập` đổi thành `Chào, {username}` + vai trò (`Annotator` / `Reviewer`) + nút `Đăng xuất` (`POST /api/auth/logout`).

### Màn hình 1 — Danh sách & Tìm kiếm case (`#/cases`)
![Wireframe Màn hình 1: Danh sách & Tìm kiếm](assets/wireframes/01-case-list.svg) *(bố cục tham chiếu ban đầu)*

- **Mục đích:** Tra cứu quyết định gán nhãn trước khi tạo câu hỏi mới; lọc kết hợp theo từ khóa, dự án, tag, trạng thái và phiên bản release.
- **Trường nhập & bộ lọc (`GET /api/cases`):**
  - `q` (text): Từ khóa tìm kiếm theo mã `case_code`, tiêu đề, câu hỏi.
  - `project_id` (select): Dự án lấy từ `GET /api/projects`.
  - `tag` (select): Nhãn tình huống.
  - `status` (select): `all`, `open` (Mở / Chờ duyệt), `needs_info` (Cần bổ sung), `resolved` (Đã chốt), `rejected` (Từ chối).
  - `release_id` (select): Phiên bản guideline release lấy từ `GET /api/guideline-releases`.
  - Nút **Xóa lọc**: Khôi phục toàn bộ bộ lọc về mặc định.
- **Trạng thái giao diện:**
  - **Loading:** Hiển thị khung `"Đang tải danh sách case..."`.
  - **Rỗng (Empty):** Khi không có case khớp bộ lọc → `"Không tìm thấy case phù hợp với bộ lọc hiện tại."` + nút **Xóa bộ lọc** và **+ Tạo case mới**.
  - **Lỗi (Error):** Nếu `401` → nhắc đăng nhập (`/login.html`); nếu lỗi mạng/`5xx` → banner đỏ kèm thông báo từ `error.message`.
  - **Quyền (Permission):** Chỉ tải dữ liệu khi đã đăng nhập (`GET /api/auth/me` hợp lệ).

---

### Màn hình 2 — Tạo case mới (`#/cases/new`)
![Wireframe Màn hình 2: Tạo case mới](assets/wireframes/02-case-create.svg) *(bố cục tham chiếu ban đầu)*

- **Mục đích:** Annotator/Reviewer ghi nhận tình huống khó gặp trên CVAT kèm ảnh minh họa và thông tin nguồn ảnh hợp lệ.
- **Trường nhập & Validation (`POST /api/cases` — `multipart/form-data` gồm `metadata` JSON + `images`):**

| Trường | Kiểu | Bắt buộc | Quy tắc kiểm tra & Thông báo lỗi |
|---|---|---:|---|
| `title` | Text (1–200 ký tự) | Có | Rỗng → `"Vui lòng nhập tiêu đề case."` |
| `project_id` | Select (ID > 0) | Có | Chưa chọn → `"Vui lòng chọn dự án."` |
| `category` | Select (`person` / `vehicle` / `other`) | Không | Tùy chọn phân loại đối tượng |
| `question` | Textarea (1–10000 ký tự) | Có | Rỗng → `"Vui lòng nhập câu hỏi."` |
| `description` | Textarea | Không | Mô tả bổ sung / gợi ý hướng xử lý |
| `cvat_url` | URL (`app.cvat.ai`) | Không | Nếu nhập phải đúng host allowlist trên server (`422 VALIDATION_ERROR` nếu sai) |
| `images` | File (`image/jpeg`, `image/png`, 1–5 ảnh, ≤ 5MB/ảnh) | Có | Chưa chọn file → `"Vui lòng chọn ít nhất 1 file ảnh JPEG hoặc PNG."` |
| `image_source_ref` | Text (1–500 ký tự) | Có | Rỗng → `"Vui lòng nhập nguồn ảnh."` |
| `image_source_note` | Text (1–2000 ký tự) | Có | Rỗng → `"Vui lòng nhập ghi chú quyền dùng ảnh."` |
| `tags` | Comma-separated (≤ 10 tag, ≤ 40 ký tự/tag) | Không | Chuẩn hóa lowercase, loại trùng phía backend |

- **Trạng thái giao diện:**
  - **Loading:** Nút chuyển `"Đang gửi..."` và disable để tránh gửi trùng.
  - **Rỗng (Empty):** Khung preview ảnh hiển thị `"Chưa chọn ảnh minh họa (JPEG hoặc PNG)"`.
  - **Lỗi (Error):** Lỗi từng trường hiển thị ngay dưới input (`[data-err]`); lỗi API (`400`/`413`/`415`/`422`/`500`) hiện banner + Toast đỏ.
  - **Quyền (Permission):** Nếu `401` → hiện thông báo yêu cầu đăng nhập.

---

### Màn hình 3 & 4 — Chi tiết case & Review quyết định tích hợp (`#/cases/:id`)
![Wireframe Màn hình 3: Chi tiết case](assets/wireframes/03-case-detail.svg)
![Wireframe Màn hình 4: Review quyết định](assets/wireframes/04-case-review.svg) *(bố cục tham chiếu; thực tế form Review nằm trực tiếp trong trang Chi tiết)*

- **Mục đích:** Xem đầy đủ câu hỏi, ảnh minh họa (click để phóng to), link CVAT, quyết định chính thức và thực hiện **Review quyết định** ngay trên cùng màn hình khi đủ quyền (`permissions.can_review === true`).
- **Luồng hiển thị Review trong Chi tiết case:**
  - Nếu `status` là `open` hoặc `needs_info` (chưa chốt): Hiển thị trực tiếp form Review (`action`: `approve` / `request_info` / `reject`, `decision_text`, `guideline_ref`, `reason`), nút submit là **Xác nhận Review**.
  - Nếu `status === "resolved"` (đã có quyết định chính thức): Ẩn form Review, hiển thị nút **Thay đổi quyết định**. Khi Reviewer bấm nút này mới mở form Review và nút submit đổi thành **Xác nhận cập nhật review** (tự gửi kèm `supersedes_revision_id` và `change_reason` để tạo revision mới).
  - Trước khi gửi `POST /api/cases/{case_id}/reviews`, hệ thống luôn bật **Modal xác nhận cuối cùng** (`M14Confirm`) và hiển thị **Toast** khi thành công/lỗi.
  - Nếu case đã thuộc release `published` (`effective_decision` có `release_item_id`), hiển thị nút **Áp dụng quyết định (Ghi reuse)** (`POST /api/reuse-events`).
- **Trạng thái giao diện:**
  - **Loading:** `"Đang tải chi tiết case..."`.
  - **Rỗng / 404:** `"Không tìm thấy case."` + nút quay lại danh sách.
  - **Lỗi (Error):** `409 VERSION_CONFLICT` / `409 REVISION_CONFLICT` / `422` hiển thị ngay trong `#review-error` + Toast đỏ.
  - **Quyền (Permission):** Khối Review chỉ render khi `c.permissions?.can_review` là `true` (tài khoản `reviewer` và `user.id !== case.created_by` và `status !== "rejected"`).

---

## 3. Bảng đối chiếu hợp đồng API thực tế ([API.md](API.md))

| Màn hình | Method & Endpoint | Query / Payload chính | Response / Mã lỗi chính |
|---|---|---|---|
| M0: Đăng nhập | `POST /api/auth/login`<br/>`GET /api/auth/me`<br/>`POST /api/auth/logout` | `{ username, password }` | `200`: `{ user, csrf_token, expires_at }` <br/> `401`: `INVALID_CREDENTIALS` / `AUTH_REQUIRED` |
| M1: Danh sách | `GET /api/projects`<br/>`GET /api/cases` | `?q=&project_id=&tag=&status=&release_id=&page=1&page_size=20` | `200`: `{ items, page, page_size, total }` <br/> `401` / `422` / `500` |
| M2: Tạo case | `POST /api/cases` | `multipart/form-data`: `metadata` (JSON) + `images` (1–5 file JPEG/PNG) | `201`: `CaseDetail` <br/> `400` / `401` / `413` / `415` / `422` |
| M3 & M4: Chi tiết & Review | `GET /api/cases/{case_id}`<br/>`POST /api/cases/{case_id}/reviews` | `{ expected_version, action, reason, decision_text?, guideline_ref?, supersedes_revision_id?, change_reason? }` | `200`: `CaseDetail` / `ReviewResult` <br/> `401` / `403 FORBIDDEN` / `404` / `409 VERSION_CONFLICT` |
| Reuse & Guideline | `POST /api/reuse-events`<br/>`GET /api/guideline-releases`<br/>`GET /api/guideline-releases/{id}/export` | `ReuseEventCreateBody` / `?format=markdown\|pdf` | `201`/`200` (idempotent) · `409 DUPLICATE_CONFLICT` · `422` |

Mọi lỗi API trả theo cấu trúc chuẩn `{ error: { code, message, fields, request_id } }`.
