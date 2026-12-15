# Frontend — M14 Guideline Decision Log App

## Trang giới thiệu Prague Night — preview riêng

Mở `/m14-preview.html` trên server M14, hoặc xem [bản preview chia sẻ riêng](https://vanahtran.github.io/m14-prague-night-preview/). Trang này độc lập với `home.html`, `index.html` và luồng nghiệp vụ hiện hành.

- HTML ở `m14-preview.html`; CSS/JS và tài nguyên chỉ thuộc preview ở `preview/`.
- Ví dụ số liệu ở `preview/simulation/` là tổng hợp từ 40 dòng tự đặt, ghi nhãn mô phỏng trên từng thẻ; không nhập DB/pilot. Có CSV nguồn, JSON giả định và mẫu CSV trống để thu dữ liệu thật.
- Bổ sung ngày 15/12 theo góp ý trong video 13/12: Introduction, Methods, Metrics (công thức thời gian/độ chính xác và cách đếm reuse theo `docs/METRICS.md`), Results, Conclusion, Limitations và Future work. Hiệu quả pilot người dùng vẫn ghi chưa đo; hướng cải tiến là đề xuất.
- Menu cố định có nút Demo/Slide mở khung xem tại chỗ; video dùng trình phát của file Drive đã nộp, đóng hoặc chuyển tab sẽ gỡ trình phát. Slide dùng 12 ảnh xuất native nguyên bản ngày 13/12, có trước/sau, phím mũi tên và phóng to khung; nguồn và hash ở `preview/slides/source.json`.
- Màn mở hồ sơ có hiệu ứng khoảng ba giây, nút bỏ qua và mở lại; chuyển động nhẹ khi cuộn tôn trọng `prefers-reduced-motion`.
- Luồng case năm bước trên trang là mô phỏng giới thiệu, không ghi API/database. Bộ slide/video gốc, quyền chia sẻ và các link đã nộp không thay đổi.

Xem riêng bằng static server: `python3 -m http.server 8094 --bind 127.0.0.1 --directory src/frontend`, rồi mở `http://127.0.0.1:8094/m14-preview.html`. Video cần kết nối tới Google Drive; phần giới thiệu và bộ slide hiển thị từ tài nguyên có trong repo.

## Bổ sung và gửi lại case — 13/12/2026

Chủ case ở trạng thái Cần bổ sung được sửa tiêu đề/câu hỏi/mô tả/link/tags, thêm ảnh có nguồn nếu cần, rồi bấm Lưu bổ sung và gửi lại. UI dùng quyền can_edit/can_resubmit từ server, giữ version sau từng bước lưu/upload, chống gửi trùng và không để phản hồi cũ thay route mới. Reviewer xem lại và duyệt qua form cũ. Bộ lọc case giữ kết quả của request mới nhất khi đổi nhanh.

## Ghi reuse cho lượt pilot

Mở case/quyết định hiện hành → Áp dụng quyết định → chọn **Lượt pilot có mã attempt** → nhập attempt_id do người điều phối cấp, task đích, scene_key đúng lượt và ghi chú → Ghi nhận Reuse. Lượt phải đã có trong DB, map participant của tài khoản hiện tại; backend kiểm project/phase/method/data_kind/scene, không suy quyền từ mã nhập. Lỗi giữ modal để sửa; không đổi sang chế độ thường để bỏ qua lỗi pilot. Chế độ thường/demo không gửi attempt và không được báo thành số liệu pilot. Form không cung cấp chức năng tạo/chấm attempt; xem [bàn giao pilot](../../docs/T28_TECHNICAL_REHEARSAL.md).

Phần việc của **Nguyễn Huy Thiên Hòa** (HTML/CSS/JavaScript thuần): **T08**, **T14**, **T19**.

## Cập nhật giao diện 10/12/2026

Minh cải tiến theo yêu cầu người dùng trên nhánh `minh`, PR giao diện riêng vào `product` sau PR #18: header responsive, bộ lọc có nhãn, typography/spacing/card thống nhất, focus bàn phím và modal ảnh Enter/Space/Tab/Escape. `css/workspace.css` chỉ được index.html tải; không sửa trang chủ, trang đăng nhập hoặc auth/review/export backend. Dashboard T21 của Vũ tiếp tục dùng API thật; phần so sánh pilot cuộn trong bảng khi màn hình hẹp.

Hướng dẫn thiết kế và bằng chứng kiểm cục bộ ở [UI_POLISH_REVIEW.md](../../docs/UI_POLISH_REVIEW.md). Bằng chứng preview trong tài liệu này thuộc bản trước khi Hòa nối API. PR #19 đã ghép với commit Hòa `d0ecf61`: các màn nghiệp vụ dùng API thật và auth cookie/CSRF chung; chưa thay nghiệm thu UI trên máy thành viên khác.

## Cấu trúc thư mục

```text
src/frontend/
├── index.html          # Khung SPA + điều hướng Kho Case / Tạo case / Guideline / Lịch sử
├── css/
│   └── styles.css      # Giao diện responsive, in PDF, trạng thái loading/empty/error
└── js/
    ├── api.js          # Lớp gọi API thật qua M14Auth, multipart và cookie/CSRF
    ├── search.js       # Bộ lọc kết hợp (q, project, tag, status, version) & Xóa lọc (T14)
    ├── cases.js        # Màn hình Danh sách, Tạo case, Chi tiết case (T08 + T14)
    ├── guidelines.js   # Xem snapshot từng phiên bản guideline & Xuất Markdown/PDF (T19)
    ├── history.js      # Lịch sử revision & bản thay thế (T19)
    └── app.js          # Hash router (#/cases, #/cases/new, #/cases/:id, #/guidelines, #/history)
```

## Cách chạy cục bộ

```bash
# Từ thư mục gốc repo, sau khi cấu hình DB/UPLOAD_DIR/APP_ORIGIN và migration:
.venv/bin/python -m uvicorn backend.app:app --app-dir src --host 127.0.0.1 --port 8000
```

Sau đó mở `http://127.0.0.1:8000/index.html#/cases` và đăng nhập bằng tài khoản đã tạo theo [AUTH_HANDOFF.md](../../docs/AUTH_HANDOFF.md). Xem [backend README](../backend/README.md) để cấu hình database, ảnh, migration và tài khoản. Static server chỉ phục vụ HTML/CSS/JS, không có API để dùng các màn nghiệp vụ.

## API thật sau ghép PR #19

- `js/api.js` giữ `USE_MOCK: false`; case/ảnh/review/guideline/history/export gọi cùng backend và auth cookie/CSRF.
- Bộ lọc dùng status `open/needs_info/resolved/rejected` và release ID; giữ label, responsive layout và hỗ trợ bàn phím của Minh.
- Lịch sử đọc `review`/`decision_revision`; guideline đọc `snapshot.case`/`snapshot.decision`, giữ đúng bản cũ khi có bản mới.
- Link CVAT chỉ mở khi helper T07 xác nhận URL hợp lệ; thiếu helper không tạo hyperlink.
- Dashboard dùng API metrics thật. Hành động ghi reuse trên UI chưa thuộc đợt sửa này.

Test hồi quy ghép UI và DTO thật: `tests/test_pr19_ui_integration.py`; CVAT: `tests/test_cvat_frontend_integration.py`; modal/route: `tests/test_pr19_review_regressions.py`. Kết quả tự kiểm không thay approval của Hòa/Minh/Tùng hoặc nghiệm thu nhóm.
