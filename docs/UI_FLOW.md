# M14 — Luồng giao diện và Wireframe 4 màn hình chính (T04)

- **Task:** T04 — Phác thảo 4 màn hình chính
- **Owner:** Nguyễn Huy Thiên Hòa
- **Reviewer:** Trần Anh Văn
- **Mục đích:** Thống nhất luồng thao tác, trường dữ liệu, thông báo lỗi, trạng thái hiển thị và phân quyền giữa Frontend (`src/frontend/`) và Backend (T05/T09).

---

## 1. Sơ đồ luồng đi/đến giữa 4 màn hình

```mermaid
flowchart LR
    L["1. Danh sách & Tìm kiếm<br/>(#/cases)"] -->|"Click '+ Tạo case mới'"| C["2. Tạo case mới<br/>(#/cases/new)"]
    C -->|"Lưu thành công"| D["3. Chi tiết case<br/>(#/cases/:id)"]
    C -->|"Hủy"| L
    L -->|"Click vào 1 case"| D
    D -->|"Quay lại danh sách"| L
    D -->|"Role: Reviewer/Admin<br/>& status = pending"| R["4. Review quyết định<br/>(#/cases/:id/review)"]
    R -->|"Duyệt / Từ chối xong"| D
    R -->|"Hủy"| D
```

### Quy tắc điều hướng & phân quyền chung
- **Chưa đăng nhập (`anonymous`):** Chỉ được xem/tìm kiếm các case đã duyệt (nếu hệ thống cho phép chế độ đọc) hoặc chuyển về form đăng nhập; mọi thao tác tạo/sửa/duyệt bị chặn (API trả `401 Unauthorized`).
- **Annotator:** Xem danh sách, xem chi tiết, mở link CVAT, **tạo case mới**. Không thấy nút duyệt/từ chối; nếu gọi trực tiếp API duyệt sẽ nhận `403 Forbidden`.
- **Reviewer / Guideline Manager:** Có toàn bộ quyền của Annotator + quyền mở màn hình **Review quyết định** để Duyệt (`approved`), Yêu cầu bổ sung / Từ chối (`rejected`) hoặc Ghi quyết định mới.

---

## 2. Chi tiết 4 màn hình

### Màn hình 1 — Danh sách & Tìm kiếm case (`#/cases`)
![Wireframe Màn hình 1: Danh sách & Tìm kiếm](assets/wireframes/01-case-list.svg)

- **Mục đích:** Tra cứu nhanh quyết định gán nhãn cũ trước khi tạo câu hỏi mới; lọc theo từ khóa, dự án, tag, trạng thái và phiên bản guideline.
- **Trường nhập & bộ lọc:**
  - `q` (text): Từ khóa tìm kiếm theo tiêu đề, câu hỏi, `case_id` hoặc lý do quyết định.
  - `project` (select): Dự án (vd: `ADAS-Street-People`, `ADAS-Vehicles`).
  - `tag` (select/multi): Nhãn tình huống (vd: `occluded-pedestrian`, `reflection`, `night-vehicle`, `bicycle-rider`).
  - `status` (select): `all`, `pending` (Chờ duyệt), `approved` (Đã duyệt), `rejected` (Từ chối / Cần sửa), `superseded` (Hết hiệu lực — mặc định ẩn nếu không chọn).
  - `version` (select): Phiên bản guideline (vd: `v1.0`, `v1.1`).
  - Nút **Xóa lọc** (khôi phục toàn bộ danh sách mặc định).
- **Trạng thái giao diện:**
  - **Loading:** Hiển thị skeleton cards / spinner kèm text `"Đang tải danh sách case..."`.
  - **Rỗng (Empty):** Khi chưa có case hoặc không khớp bộ lọc → hiện thông báo `"Không tìm thấy case phù hợp"` + nút **"Xóa bộ lọc"** hoặc **"+ Tạo case mới"**.
  - **Lỗi (Error):** Mất kết nối hoặc API trả `5xx` → banner lỗi màu đỏ `"Không thể tải danh sách case. Vui lòng thử lại."` + nút **Thử lại**.
  - **Quyền (Permission):** Nút `+ Tạo case mới` chỉ hiện khi đã đăng nhập (`annotator` trở lên).

---

### Màn hình 2 — Tạo case mới (`#/cases/new`)
![Wireframe Màn hình 2: Tạo case mới](assets/wireframes/02-case-create.svg)

- **Mục đích:** Annotator ghi nhận tình huống khó gặp trên CVAT kèm ảnh minh họa và link tới đúng job/frame để Reviewer xử lý.
- **Trường nhập & Validation (Client + Server):**

| Trường (`field`) | Kiểu | Bắt buộc | Quy tắc kiểm tra & Thông báo lỗi |
|---|---|---:|---|
| `title` | Text (max 150 ký tự) | Có | Rỗng → `"Vui lòng nhập tiêu đề ngắn gọn cho case."` |
| `project` | Select | Có | Chưa chọn → `"Vui lòng chọn dự án."` |
| `category` | Select (`person` / `vehicle` / `other`) | Có | Chưa chọn → `"Vui lòng chọn đối tượng bounding box."` |
| `question` | Textarea (min 15 ký tự) | Có | Rỗng / quá ngắn → `"Vui lòng mô tả rõ câu hỏi hoặc điểm phân vân (tối thiểu 15 ký tự)."` |
| `cvat_url` | URL | Có | Sai định dạng URL hoặc thiếu `jobs/` / `frame=` → `"Link CVAT không hợp lệ. Cần trỏ tới đúng job và frame (vd: ...?frame=123)."` |
| `image` | File (`jpg/png/webp`, ≤ 5MB) hoặc `image_url` | Có | Thiếu ảnh → `"Vui lòng tải lên ảnh minh họa tình huống."`; sai định dạng/quá dung lượng → `"Chỉ hỗ trợ JPG/PNG/WEBP tối đa 5MB."` |
| `tags` | Comma-separated / Chips | Không | Tối đa 8 tag, mỗi tag ≤ 30 ký tự. |
| `proposed_decision` | Textarea | Không | Gợi ý hướng xử lý của người tạo (nếu có). |

- **Trạng thái giao diện:**
  - **Loading:** Khi bấm **Gửi case**, nút chuyển trạng thái `"Đang lưu..."` và disable để tránh gửi trùng (double submit).
  - **Rỗng (Empty):** Form trắng với placeholder hướng dẫn và khung preview ảnh trống `"Chưa chọn ảnh minh họa"`.
  - **Lỗi (Error):** Lỗi từng trường hiển thị ngay dưới input tương ứng; lỗi API (`400`/`422`/`500`) hiển thị banner ở đầu form.
  - **Quyền (Permission):** Nếu chưa đăng nhập (`401`) → chuyển hướng hoặc hiện thông báo yêu cầu đăng nhập.

---

### Màn hình 3 — Chi tiết case (`#/cases/:id`)
![Wireframe Màn hình 3: Chi tiết case](assets/wireframes/03-case-detail.svg)

- **Mục đích:** Xem đầy đủ bối cảnh câu hỏi, phóng to ảnh minh họa, mở lại đúng job/frame trên CVAT, xem quyết định đã duyệt và lịch sử thay thế (nếu có).
- **Thông tin hiển thị:**
  - Header: `case_id`, `title`, badge trạng thái (`pending` / `approved` / `rejected` / `superseded`), `project`, `category`, `tags`, người tạo, ngày tạo.
  - Khối ảnh & CVAT: Ảnh minh họa (click để xem kích thước lớn), nút **"Mở trên CVAT ↗"** (kiểm tra link hợp lệ trước khi mở tab mới).
  - Khối câu hỏi & đề xuất: Nội dung `question` và `proposed_decision`.
  - Khối quyết định chính thức: `decision` (kết luận gán nhãn), `rationale` (lý do/căn cứ guideline), `reviewer`, `reviewed_at`, `guideline_version`.
  - Hành động phụ: Nút **"Đánh dấu đã áp dụng (Reuse)"** (chuẩn bị cho T20) và nút **"Đi tới Review"** (nếu đủ quyền).
- **Trạng thái giao diện:**
  - **Loading:** Skeleton cho khối ảnh và nội dung chi tiết.
  - **Rỗng / Không tồn tại (Empty/404):** Khi `case_id` không có → `"Không tìm thấy case này hoặc case đã bị xóa."` + nút quay về danh sách.
  - **Lỗi (Error):** Lỗi tải ảnh → placeholder `"Không tải được ảnh minh họa"`; lỗi link CVAT → cảnh báo `"Link CVAT không đúng định dạng job/frame"`.
  - **Quyền (Permission):** Nút **"Review quyết định"** chỉ hiển thị với `reviewer` / `admin`; với `annotator` chỉ hiện trạng thái đang chờ duyệt.

---

### Màn hình 4 — Review / Duyệt quyết định (`#/cases/:id/review`)
![Wireframe Màn hình 4: Review quyết định](assets/wireframes/04-case-review.svg)

- **Mục đích:** Reviewer đối chiếu ảnh + câu hỏi + link CVAT, sau đó đưa ra quyết định chính thức (`approved` hoặc `rejected`), lý do và tag/phiên bản guideline áp dụng.
- **Trường nhập & Validation:**

| Trường (`field`) | Kiểu | Bắt buộc | Quy tắc kiểm tra & Thông báo lỗi |
|---|---|---:|---|
| `action` | Radio (`approve` / `reject`) | Có | Chưa chọn → `"Vui lòng chọn Duyệt hoặc Từ chối."` |
| `decision` | Textarea | Có khi `approve` | Rỗng khi chọn Duyệt → `"Vui lòng nhập kết luận quyết định gán nhãn."` |
| `rationale` | Textarea | Có | Rỗng → `"Vui lòng nêu lý do / căn cứ guideline cho quyết định này."` |
| `guideline_ref` | Text / Select | Không | Liên kết mục guideline tham chiếu (vd: `GL-ADAS-P02`). |

- **Trạng thái giao diện:**
  - **Loading:** Khóa nút **Xác nhận quyết định** trong lúc gửi request.
  - **Rỗng (Empty):** Ô nhập quyết định & lý do để trống, hiển thị sẵn `proposed_decision` của annotator để tham khảo.
  - **Lỗi (Error):** Hiển thị lỗi validate tại trường thiếu; nếu API trả `409 Conflict` (case đã có người khác duyệt trước) → `"Case này đã được xử lý trước đó. Vui lòng tải lại."`.
  - **Quyền (Permission):** Nếu `annotator` truy cập trực tiếp URL `#/cases/:id/review` → hiển thị màn hình chặn `"Bạn không có quyền duyệt quyết định (yêu cầu vai trò Reviewer)."` + nút quay lại chi tiết case. Backend vẫn bắt buộc kiểm tra lại ở API (`403 Forbidden`).

---

## 3. Bảng đối chiếu hợp đồng API cho Backend (T05 / T09)

Bảng này giúp **Đinh Hữu Minh (T05)** đối chiếu các endpoint và trường dữ liệu mà Frontend (T08, T10, T14) cần:

| Màn hình | Method & Endpoint đề xuất | Query / Payload chính | Response / Mã lỗi cần xử lý |
|---|---|---|---|
| M1: Danh sách | `GET /api/cases` | `?q=&project=&tag=&status=&version=&page=1&limit=20` | `200`: `{ items: [...], total }` <br/> `500`: Lỗi hệ thống |
| M2: Tạo case | `POST /api/cases` | `title, project, category, question, cvat_url, image (hoặc image_url), tags[], proposed_decision` | `201`: `{ id, ...case }` <br/> `400/422`: `{ detail, field_errors }` <br/> `401`: Chưa đăng nhập |
| M3: Chi tiết | `GET /api/cases/{case_id}` | Path param `case_id` | `200`: Chi tiết case + `decision` + `revisions[]` <br/> `404`: Không tìm thấy |
| M4: Review | `POST /api/cases/{case_id}/review` | `{ action: "approve" \| "reject", decision, rationale, guideline_ref }` | `200`: Case đã cập nhật trạng thái <br/> `401`: Chưa đăng nhập <br/> `403`: Không phải Reviewer <br/> `409`: Đã duyệt trước đó |
