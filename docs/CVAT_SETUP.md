# T07 — Hướng dẫn CVAT và kiểm link job/frame

- **Task:** T07 — Kiểm link CVAT tới đúng job/frame.
- **Owner:** Nguyễn Thế Tùng. **Reviewer:** Trần Anh Văn.
- **Phạm vi:** MVP chỉ lưu và mở link CVAT thủ công. Không gọi API CVAT, không đồng bộ annotation và không tải nội dung từ URL người dùng nhập.
- **Đầu ra:** `src/frontend/js/cvat-link.js` (helper), `tests/test_cvat_links.py` (test), tài liệu này và bảng bằng chứng ba link thật.

Trạng thái 13/12/2026: helper + test + hướng dẫn đã có trong `product`; ba link CVAT thật đã được mở và đối chiếu job/frame trong task online 2833105 (mục 8), evidence TC03 đã ghi trong [biên bản QA của Văn](VAN_FINAL_CLOSEOUT_20261213.md) và [T30_TEST_MATRIX](T30_TEST_MATRIX.md). **T07 chưa Done** vì còn chờ reviewer hiện hành Văn xác nhận nghiệm thu. Việc mở/kiểm ba job do Codex thực hiện theo ủy quyền Văn; tài liệu không ghi thay thao tác của thành viên.

## 1. Cấu trúc link được chấp nhận

Link chuẩn (ưu tiên dùng):

```text
https://<cvat-host>/tasks/<task_id>/jobs/<job_id>?frame=<frame>
```

Ví dụ định dạng:

```text
https://app.cvat.ai/tasks/12/jobs/42?frame=185
```

Helper cũng chấp nhận link mở trực tiếp job (không có `task_id`):

```text
https://<cvat-host>/jobs/<job_id>?frame=<frame>
```

Quy ước:

| Thành phần | Quy tắc |
|---|---|
| Giao thức | Chỉ `http` hoặc `https`. Production nên dùng `https`. |
| Host | Phải nằm trong allowlist; mặc định `app.cvat.ai`. |
| `task_id`, `job_id` | Số nguyên dương, không có số 0 ở đầu. |
| `frame` | Bắt buộc; số nguyên không âm (`0` hợp lệ). |
| Đường dẫn | `/tasks/{task_id}/jobs/{job_id}` hoặc `/jobs/{job_id}`, cho phép dấu `/` cuối. |
| Query/hash | `?frame=...` là chuẩn; helper vẫn đọc `#frame=...` cho link cũ. |
| Credentials | Không chấp nhận `user:password@host`. |
| Placeholder | `TBD_PENDING_T07_...` và chuỗi `PLACEHOLDER` bị từ chối, không hiển thị thành hyperlink. |

Không hỗ trợ trong bản này: link rút gọn, link qua proxy, URL có subpath tùy biến, hoặc link chỉ tới task mà không có job/frame. Nếu CVAT của nhóm chạy dưới subpath, cập nhật tài liệu và test trước khi dùng.

## 2. Allowlist host CVAT

Helper mặc định chỉ cho `app.cvat.ai`. Có ba cách mở rộng:

```html
<!-- Trước khi nạp cvat-link.js -->
<script>
  window.M14_CVAT_ALLOWED_HOSTS = ["app.cvat.ai", "cvat.example.org"];
</script>
```

```js
const info = M14CvatLink.parseCvatUrl(url, {
  allowedHosts: ["app.cvat.ai", "cvat.example.org"],
});
```

Hoặc dùng biến cấu hình:

```js
window.M14_CVAT_CONFIG = {
  allowedHosts: ["app.cvat.ai", "cvat.example.org"],
};
```

Backend (T09/T10) phải dùng cùng allowlist qua biến môi trường `CVAT_ALLOWED_HOSTS`; helper phía client chỉ để báo lỗi sớm, **không thay** kiểm tra phía server.

## 3. Mã lỗi và thông báo

| Mã | Khi nào | Thông báo cho người dùng |
|---|---|---|
| `EMPTY` | Link rỗng | Chưa có link CVAT. |
| `NOT_A_URL` | Không parse được URL | Link CVAT không đúng định dạng URL. |
| `TOO_LONG` | Dài quá 2048 ký tự | Link CVAT dài quá giới hạn 2048 ký tự. |
| `UNSUPPORTED_PROTOCOL` | Không phải http/https | Link CVAT chỉ hỗ trợ http hoặc https. |
| `CREDENTIALS_NOT_ALLOWED` | Có username/password trong URL | Link CVAT không được chứa tên đăng nhập hoặc mật khẩu. |
| `HOST_NOT_ALLOWED` | Host ngoài allowlist | Tên miền CVAT không nằm trong danh sách được phép. |
| `INVALID_PATH` | Sai dạng task/job | Link phải trỏ tới job CVAT (dạng `/tasks/{task}/jobs/{job}` hoặc `/jobs/{job}`). |
| `MISSING_FRAME` | Thiếu `frame` | Link CVAT thiếu tham số frame. |
| `INVALID_FRAME` | `frame` không phải số nguyên không âm | Frame phải là số nguyên không âm. |
| `PLACEHOLDER` | Link tạm của seed | Đây là link tạm, chưa phải link CVAT thật. |

## 4. Cách lấy link job/frame trên CVAT

1. Đăng nhập CVAT và mở đúng project/task của nhóm.
2. Mở job cần ghi nhận, kéo tới đúng frame có tình huống khó.
3. Sao chép URL trên thanh địa chỉ. URL phải có `jobs/<id>` và `frame=<số>`.
4. Dán vào form tạo case của M14. Nếu helper báo lỗi, kiểm tra lại host, job và frame.
5. Đối chiếu ảnh trong M14 với frame đang mở trên CVAT trước khi lưu.

Không dùng link task chung, link không có frame, hoặc link có `frame` âm/không phải số. Không dán link có thông tin đăng nhập.

## 5. Cách dùng helper trong frontend

Nạp helper trước `cases.js`:

```html
<script src="js/cvat-link.js"></script>
<script src="js/api.js"></script>
<script src="js/cases.js"></script>
```

Kiểm tra và hiển thị:

```js
const info = M14CvatLink.parseCvatUrl(cvatUrl);

if (!info.ok) {
  showFieldError("cvat_url", info.message);
} else {
  const link = M14CvatLink.createCvatAnchor(cvatUrl);
  // link.href, link.textContent và data-* đã được set an toàn.
  document.querySelector("#cvat-link-slot").replaceChildren(link);
}
```

Không đưa URL hoặc nội dung người dùng nhập vào `innerHTML`. `createCvatAnchor` dùng `textContent` và `rel="noopener noreferrer"`.

Khi chỉ cần kiểm tra:

```js
M14CvatLink.isValidCvatUrl(url);   // true/false
M14CvatLink.getCvatFrame(url);     // number hoặc null
M14CvatLink.getCvatJobId(url);     // string hoặc null
M14CvatLink.formatCvatLabel(url);  // "Task 12 · Job 42 · Frame 185"
```

## 6. Xử lý placeholder của seed

`data/cases/seed_cases.json` đang có 30 giá trị dạng:

```text
TBD_PENDING_T07_JOB_01_FRAME_001
```

Các giá trị này **không phải URL** và không được mở như hyperlink. Khi import seed:

- Giữ nguyên placeholder trong `import_metadata` để truy vết.
- `cvat_url` trong database phải là `null`.
- UI hiển thị “Chưa có link CVAT thật”.
- Reviewer không được approve case nếu chưa có `cvat_url` thật (theo T05/T10).
- T07 điền link thật vào bảng bằng chứng bên dưới và cập nhật seed/importer khi có.

## 7. Đối chiếu với các nhánh đã có

Phần này là hợp đồng ghép T07 với frontend của Hòa, API của Minh và seed của Vũ. `cvat-link.js` chỉ là helper phía client; backend vẫn phải kiểm lại.

### 7.1. Nhánh `hoa` — frontend

Form tạo case và trang chi tiết dùng chung validator T07. `src/frontend/js/api.js` chứa ba URL mock. `index.html` nạp helper trước `cases.js`:

```html
<script src="js/cvat-link.js"></script>
<script src="js/api.js"></script>
<script src="js/cases.js"></script>
<script src="js/app.js"></script>
```

```js
// Thay thân hàm local bằng một dòng:
function isValidCvatUrl(url) {
  return Boolean(window.M14CvatLink && window.M14CvatLink.isValidCvatUrl(url));
}
```

- Dùng `M14CvatLink.parseCvatUrl(url)` để lấy `reason`/`message` thay cho thông báo chung.
- Trang chi tiết hiện in `${escapeHtml(c.cvat_url)}` và tự ghép `<a href=...>`. Thay bằng: nếu `parseCvatUrl` lỗi thì hiện “Chưa có link CVAT thật” hoặc `message`; nếu hợp lệ thì gắn anchor từ `M14CvatLink.createCvatAnchor(url)`.
- Ba URL mock trong `js/api.js` của Hòa (`tasks/12/jobs/42?frame=185`, `tasks/12/jobs/45?frame=92`, `tasks/14/jobs/41?frame=304`) đã có test pass.
- Nếu helper không tải được, giao diện từ chối link thay vì dùng validator lỏng hơn. `tests/test_cvat_frontend_integration.py` kiểm tra trang chi tiết và thứ tự nạp script.

### 7.2. Nhánh `minh` — API T05

| Input | Helper | Trạng thái API |
|---|---|---|
| `null`/rỗng | `EMPTY` | `missing` |
| `TBD_PENDING_T07...` | `PLACEHOLDER` | `pending_verification` |
| URL đúng cấu trúc + host | `ok: true` | `provided` |
| URL sai | `ok: false` + `reason` | trả `422`, không lưu |

- API dùng `cvat_url` và `cvat_link_status`; helper không tự ghi DB.
- Backend dùng `CVAT_ALLOWED_HOSTS`; helper không thay kiểm tra server.
- `provided` chỉ xác nhận đúng cấu trúc/allowlist, không xác nhận đã mở đúng frame.

### 7.3. Nhánh `vu` — seed

- 30 `cvat_link` hiện là placeholder; `M14CvatLink.isCvatPlaceholder(value)` nhận diện.
- Importer map placeholder → `cvat_url=null`, `cvat_link_status=pending_verification`, giữ raw trong `import_metadata`.
- Test `test_seed_placeholders_are_rejected` bảo đảm không placeholder nào bị hiển thị thành hyperlink.

### 7.4. `product`

Helper đã vào `product` qua PR #4; frontend hiện dùng API/auth thật. Backend vẫn kiểm link độc lập.

## 8. Bằng chứng kiểm ba link thật — 13/12/2026

Codex thực hiện theo ủy quyền Văn khi yêu cầu hoàn tất toàn bộ phần Văn và dùng CVAT online. Task thật **M14-T07-2D-QA-2026-12-13**, ID **2833105**, ba ảnh seed có nguồn trong SOURCES, segment size 1/overlap 0. Đã mở từng job trong trình duyệt và đối chiếu tên ảnh, số frame, nội dung ảnh thực.

| Case | Job | Frame | Link thật | Người kiểm/ngày |
|---|---:|---:|---|---|
| ADAS-001 | 4821127 | 0 | [Mở CVAT](https://app.cvat.ai/tasks/2833105/jobs/4821127?frame=0) | Codex theo ủy quyền Văn, 13/12/2026 |
| ADAS-011 | 4821128 | 1 | [Mở CVAT](https://app.cvat.ai/tasks/2833105/jobs/4821128?frame=1) | Codex theo ủy quyền Văn, 13/12/2026 |
| ADAS-030 | 4821129 | 2 | [Mở CVAT](https://app.cvat.ai/tasks/2833105/jobs/4821129?frame=2) | Codex theo ủy quyền Văn, 13/12/2026 |

[Sidecar có hash ảnh](../data/cvat/verified-links-20261213.json) dùng để đối chiếu/import. Bộ rubric v0.2 chứa ba link này; bộ seed QA cũ/manifest cũ giữ nguyên để tái lập. Không biến 27 case còn lại thành CVAT đã kiểm. Tài khoản phải có quyền CVAT; không công khai credentials hoặc mở thêm quyền chia sẻ.

Đã đối chiếu SHA-256 của ba ảnh seed trong data/images/ với sidecar ngày 13/12: cả ba khớp.

Đã tạo case qua UI M14 có link ADAS-001 thật, tải lại vẫn giữ đúng link/ảnh; đây là DB QA riêng. Các URL fixture trong test cũ vẫn chỉ kiểm cấu trúc.

### Bảo toàn task cũ và hạn mức online

Tài khoản online ban đầu đủ ba task. Theo quyền xóa do Văn cấp trong chat, trước dọn đã xuất **full backup** của task lo6 cũ `2829797` và bản giữ `2830649`, tắt lightweight backup, kiểm CRC. Cả hai có cùng **48 file dữ liệu gốc/192 shape**. Chỉ dọn bản lo6 cũ để giải phóng một slot; giữ lo6-fixed và lo5. Backup ở `../M14_Project_Reports/cvat-preserved-20261213/`, không đưa lên Git. Có thể phục hồi bằng CVAT **Create from backup**, task khôi phục sẽ nhận ID mới.

Chỉ dùng CVAT online. Docker Desktop đã tắt, không triển khai CVAT local.

## 9. Test tự động

Yêu cầu: Python 3 và Node.js (để chạy trực tiếp helper JavaScript).

```bash
python -m unittest discover -s tests -p "test_cvat_links.py" -v
```

Test hiện có 11 nhóm kiểm tra:

- 3 vị trí hợp lệ khác nhau (task/job/frame, job-only, host cấu hình).
- Frame trong hash của link cũ.
- Link rỗng, placeholder, sai URL, `javascript:`, `data:`, FTP, có credentials, host lạ, sai path, thiếu frame, frame âm/thập phân/chữ.
- URL quá dài.
- Allowlist host dạng mảng và chuỗi.
- `getCvatFrame`/`getCvatJobId` trả `null` với link lỗi.
- Helper không gọi mạng (`fetch`, `XMLHttpRequest`, `sendBeacon`, `WebSocket`).
- Toàn bộ placeholder `TBD_PENDING_T07_...` hiện có trong seed bị từ chối và không tạo nhãn hyperlink.
- Ba URL mock của nhánh `hoa` được chấp nhận.
- `isCvatPlaceholder` nhận diện đúng placeholder seed và không nhầm URL hợp lệ.

Các URL trong test là URL tổng hợp; test **không** chứng minh một job CVAT thật mở đúng. Bằng chứng thật nằm ở mục 8.

## 10. Checklist T07

- [x] Tài liệu cấu trúc link job/frame và allowlist.
- [x] Helper kiểm tra/hiển thị link, không gọi API CVAT.
- [x] Test cho link hợp lệ, link lỗi và placeholder.
- [x] Ba link CVAT thật mở đúng job/frame (mục 8), Codex kiểm theo ủy quyền Văn.
- [x] Review kỹ thuật thực hiện theo ủy quyền Văn trong chat; không ghi Văn trực tiếp mở từng frame.
- [x] Cập nhật evidence/TC03: TC03 trong biên bản QA 13/12 và T30_TEST_MATRIX.
- [ ] Văn xác nhận nghiệm thu T07.

## 11. Giới hạn và việc cần phối hợp

- Helper không xác nhận link “mở đúng frame” — chỉ kiểm tra cấu trúc. Việc mở và đối chiếu phải làm thủ công.
- Nếu CVAT đổi format URL, cập nhật `TASK_JOB_PATH`/`JOB_ONLY_PATH`, test và tài liệu này.
- Backend T09/T10 phải validate lại bằng allowlist; không tin kết quả từ client.
- Ba link thật và evidence TC03 đã có; còn chờ Văn xác nhận nghiệm thu trước khi đánh dấu T07 Done.
