# Cải tiến giao diện M14 · 10/12/2026

Minh/Codex thực hiện theo yêu cầu người dùng, trên `minh`, mở PR giao diện riêng vào `product`. PR #18 được phía repo merge khi đợt UI đang thực hiện, nên các thay đổi UI này không thuộc PR #18 đã merge; Codex không thực hiện merge. Hòa/Văn cần review phần UI mới. Kết quả tự kiểm không thay approval của thành viên hoặc nghiệm thu T30/T32.

## Phát hiện và thay đổi

Giao diện cũ có đủ màn case/tạo/guideline/lịch sử/dashboard. Ở 390px, header cao cố định làm điều hướng bị cắt, trang cuộn ngang; các bộ lọc không có nhãn nhìn thấy và khó đọc. Nội dung banner còn nói backend T09 chưa hoàn thành dù backend đã có.

- Thêm `workspace.css` chỉ cho index.html: app shell navy/xanh dương, thang chữ/khoảng cách/card/badge nhất quán, focus rõ và vùng bấm tối thiểu 44px cho điều hướng/nút.
- Header tự tăng chiều cao; điều hướng mobile chia ba cột, không bị che hoặc tràn ngang. Bộ lọc có label thật, chia hàng phù hợp; input mobile 16px, grid dùng minmax(0,1fr).
- Banner ghi đúng dữ liệu mẫu của các màn nghiệp vụ và dashboard cần API thật. Không dùng giao diện mới để ngụ ý đã nối database.
- Điều hướng có `aria-current`; thêm nút bỏ qua điều hướng, không thay hash route. Ảnh chi tiết hỗ trợ Enter/Space, modal nhận focus, giữ Tab trong modal và trả focus khi đóng/Escape.
- Bảng pilot có vùng cuộn riêng; hỗ trợ reduced motion và ảnh danh sách lazy-load có kích thước. Không thêm dependency runtime hoặc font bên ngoài.

Không sửa `api.js`, luồng auth, đăng nhập/trang chủ, backend review/export, dữ liệu 30 case hoặc database. Export/mock adapter hiện có được giữ nguyên.

## Cơ sở thiết kế

Áp dụng [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), nguồn `95b29e8302d486bb41278b3e0d3602637d7e059a`. Skill được cài cục bộ trong Codex; repo M14 không cần cài skill để chạy.

Kết quả truy vấn đã đối chiếu: Knowledge Base/Documentation, Minimalism & Swiss Style, app shell/filter/detail panel, nền sáng và link xanh dương. Dùng hướng dẫn accessibility, visible labels/focus, responsive/no page overflow, touch và reduced motion. Stack giữ HTML/CSS/JS thuần.

## Kiểm trình duyệt cục bộ

Chrome, static server loopback 5518, dữ liệu mock riêng trong trình duyệt:

| Kiểm | Kết quả |
|---|---|
| Kho case 375/768/1024/1440px | scrollWidth lần lượt 360/753/1009/1425, nhỏ hơn viewport; năm label lọc hiện; nav cao 44px ở mobile |
| Tạo case, guideline, lịch sử, chi tiết, dashboard ở 375px | Không tràn ngang toàn trang; có đúng màn và trạng thái |
| Tìm chuỗi không tồn tại → xóa lọc | 0 kết quả với hành động xóa; quay lại 5 case mẫu |
| Chọn guideline v1.0 | Hiển thị snapshot lưu trữ |
| Ảnh: Enter → Tab → Escape | Modal mở, focus ở nút đóng, Tab giữ trong modal; đóng trả focus về ảnh |
| Bỏ qua điều hướng | Focus vào main, giữ nguyên hash #/cases |
| Dashboard ở static preview | Báo HTTP 404 do không có API tại static server; không bịa số liệu |

Override kích thước trình duyệt đã được reset sau kiểm. Không xác minh dark mode (chỉ có theme sáng), không chạy pilot hoặc dùng dữ liệu người tham gia thật. Đợt này không thay bằng chứng UI/API tích hợp trên máy thành viên khác.

Các cặp chữ chính: #526278/#f3f5f9 đạt 5,70:1; #475569/#ffffff đạt 7,58:1; chữ trắng/nút #2457d6 đạt 6,16:1; nav #cbd5e1/#14213a đạt 10,81:1. Đây là đo các token chính, không phải chứng nhận toàn bộ WCAG. Toàn suite sau thay đổi UI: **291 passed, 71 subtests passed**, một cảnh báo dependency TestClient/httpx; Node syntax của app/search/cases/dashboard và diff check qua. Không thay file backend trong đợt UI này.

## Phần còn phải ghép

Tự review PR #19: sửa modal ảnh còn mở sau khi hash route đổi (ví dụ browser Back). Router đóng modal và bỏ khóa focus trước khi render màn mới. Test Node chạy app.js thật trong DOM fixture kiểm mở ảnh → đổi route → modal đóng/ảnh được xóa. Lần review này không mở lại được trình duyệt vì công cụ báo local browser access unavailable; không ghi nhận visual retest mới, các kết quả Chrome phía trên thuộc đợt kiểm UI ban đầu.

Hòa đối chiếu UI adapter với API thật: multipart/DTO, trạng thái, auth/CSRF và quyền, release ID, history và export từ snapshot backend. Vũ/Hòa ghép hành động áp dụng reuse lên UI; backend reuse và dashboard không tự chứng minh nút reuse đã có. Văn/Tùng tổ chức kiểm luồng thật và evidence nhóm theo phân công. Không đánh dấu toàn app hoặc T20/T21 Done chỉ từ bản preview này.
