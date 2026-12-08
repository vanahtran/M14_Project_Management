# T15 — Auth của Văn dựa trên code Tùng

Ngày 08/12/2026. Văn hoàn thiện auth theo yêu cầu mới nhất trong chat; giữ nguyên module review/export của Tùng. Trang này ghi trạng thái triển khai auth, không đổi các task hoặc xác nhận giờ/reviewer thay nhóm.

## Phạm vi

- Dùng lại `services/auth_service.py`, `services/auth_workflow.py` và factory `routes/auth.py` của Tùng.
- Văn thêm `backend/auth.py`: adapter SQLAlchemy cho user/session, lưu hash token, đọc lại user hiện tại, thu hồi session và nối `configure_auth` của T09/T17.
- Login/me/logout được đăng ký dưới `/api/auth`. Origin/CSRF được kiểm cho thao tác ghi; role lấy từ DB, không nhận role/actor client tự khai.
- Không có tài khoản mặc định. Tạo tài khoản bằng `backend.manage_users`, mật khẩu nhập kín; account trùng bị từ chối, không ghi đè.
- Trang đăng nhập riêng `/login.html` và `js/auth.js` do Văn bổ sung; không đổi UI nghiệp vụ của Hòa.
- Không đổi schema/migration. Không sửa hoặc đăng ký route review/export, không bật capability reviews/exports. Không thay giao diện nghiệp vụ mock của Hòa.

## Chạy trên macOS/Linux

Từ gốc repo, dùng Python 3.11 và database/ảnh riêng ngoài repo. Ví dụ local:

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r src/backend/requirements-dev.txt
export DATABASE_URL="sqlite:////tmp/m14-auth-local/m14.db"
export UPLOAD_DIR="/tmp/m14-auth-local/uploads"
export APP_ORIGIN="http://127.0.0.1:8000"
.venv/bin/python -m alembic upgrade head
PYTHONPATH=src .venv/bin/python -m backend.manage_users --username van --display-name "Văn" --role annotator
PYTHONPATH=src .venv/bin/python -m backend.manage_users --username reviewer --display-name "Reviewer" --role reviewer
.venv/bin/python -m uvicorn backend.app:app --app-dir src --host 127.0.0.1 --port 8000
```

Hai lệnh tạo tài khoản hỏi và xác nhận mật khẩu (12–1024 ký tự); không truyền mật khẩu qua command line hoặc commit vào repo. Database đã có tài khoản thì không chạy lại lệnh create cho cùng username. Windows dùng `.venv\Scripts\python.exe` và đặt các biến tương ứng trong PowerShell; auth chưa được kiểm trên Windows trong đợt này.

App không tự đọc `.env`. Phải đặt `APP_ORIGIN` đúng origin trình duyệt, không có dấu `/` cuối. Ví dụ `http://localhost:8000` khác `http://127.0.0.1:8000`. Nếu không đặt, auth tiếp tục đóng mặc định; không có shortcut bằng `X-Role`/`X-User`. HTTPS tự dùng cookie Secure; cookie luôn HttpOnly/SameSite=Lax, thời hạn 8 giờ.

## Bàn giao frontend

| API | Cách dùng |
|---|---|
| `POST /api/auth/login` | JSON `{username, password}`, cùng origin; nhận cookie HttpOnly và DTO user/`csrf_token`/`expires_at` |
| `GET /api/auth/me` | Đọc lại user và CSRF sau reload; không cache vào localStorage |
| `POST /api/auth/logout` | Gửi `X-CSRF-Token`; trả 204, thu hồi session trong DB và xóa cookie |
| API tạo/sửa case, release | Dùng cùng cookie, gửi `X-CSRF-Token` cho POST/PATCH; với multipart không tự đặt Content-Type |

Giữ CSRF trong bộ nhớ trang; role hiển thị lấy từ DTO server. Không lưu password/session token trong JS hoặc localStorage. Thông tin đăng nhập sai/không tồn tại/tài khoản khóa trả lỗi chung. Lỗi auth có cùng envelope `error.code/message/fields/request_id`; response auth dùng `Cache-Control: no-store`.

Giao diện nghiệp vụ Hòa vẫn mock. Trang `/login.html` riêng đã có; Hòa có thể nạp `js/auth.js` và dùng `M14Auth.me()`/`M14Auth.request(path, options)` để lấy session hoặc gửi cookie/CSRF khi ghép nghiệp vụ. Helper không đổi DTO, không tự chuyển UI mock sang API thật. Không đăng ký lại auth qua router tổng của Tùng.

## Bàn giao Tùng — giữ nguyên review/export

Không đăng ký lại `create_tung_router` nguyên khối trong app hiện tại vì nó bao gồm cả auth. Auth đã đăng ký riêng, dùng chung DB/session.

Khi Tùng nối repository review/export, có thể dùng `backend.auth.auth_repository` với `create_auth_dependencies(..., app_origin=settings.app_origin)` của Tùng, rồi đăng ký riêng các factory review/export. Factory đó dùng cùng `m14_session`, CSRF và DB user; test tích hợp của Văn đã kiểm điểm nối này với cookie thật. Hoặc dùng dependency T09 hiện có theo hợp đồng module tương ứng. Chưa có adapter nghiệp vụ review/export trong phần việc này.

## Kiểm tra

```bash
.venv/bin/python -m pytest -q tests/test_auth_integration.py
.venv/bin/python -m pytest -q
.venv/bin/python -m pip check
```

13 test tích hợp auth dùng database SQLite đã migration và mật khẩu Argon2 thật, không dùng header identity test: session qua restart, tạo case và release theo quyền, thiếu/sai CSRF/Origin, session giả/hết hạn/thu hồi, khóa user, đổi role trong DB, cookie HTTPS, logout/replay và nhiều session độc lập. Có probe riêng kiểm compatibility dependency Tùng; không dùng route probe trong app triển khai.

Toàn bộ suite sau bổ sung QA restore DB app: 223 test và 71 subtest qua trên macOS; còn cảnh báo deprecation của Starlette/httpx và model review cũ. Đây không thay evidence nghiệm thu review/export/UI hoặc review độc lập của nhóm. Phân công task còn lại chờ Văn chốt riêng.

HTTP smoke trên Uvicorn với DB/user tạm đã migration: health báo auth=true, reviews/exports=false; login/me/cases trả 200, logout 204, phát lại cookie đã thu hồi trả 401. Đã dừng server và xóa dữ liệu tạm sau kiểm.

## Bàn giao mốc trước trưa thứ Năm

Trang login đã kiểm bằng Chromium desktop/mobile: sai/đúng mật khẩu, reload giữ session, logout và storage không giữ token. Kiểm backup–restore DB app có case/ảnh/auth/schema tại `tests/test_beta_restore_integration.py` đã qua. Ma trận và đầu vào còn chờ ở [THURSDAY_HANDOFF.md](THURSDAY_HANDOFF.md) và [TEST_MATRIX.md](TEST_MATRIX.md). Chưa nghiệm thu luồng UI nghiệp vụ/review/export của nhóm.
