# T32 — Clone sạch và video, cập nhật 13/12/2026

Owner giữ Tùng; Văn review cuối. Codex đã thực hiện kiểm clone sạch kỹ thuật theo ủy quyền Văn; chưa ghi Tùng/Hòa đã thao tác trên máy riêng. Không dùng các lệnh unittest/uvicorn thiếu app-dir của bản pre-work cũ.

## Quy trình đúng

1. Clone repo mới, chọn product/SHA đã bàn giao. Không copy venv/node_modules/DB/uploads/credential từ máy tác giả.
2. Làm theo [quickstart backend](../src/backend/README.md): Python 3.11, requirements-dev, DB/ảnh mới, APP_ORIGIN đúng port, Alembic head, hai tài khoản nhập mật khẩu kín, import seed mới và chạy Uvicorn với --app-dir src.
3. Dùng Node 24 để chạy các regression JS. `python -m pytest -q`, `python -m pip check`.
4. UI hai role: tạo → request_info → owner bổ sung/gửi lại → approve → tìm/CVAT → version/export → reuse/dashboard. Tạo/publish guideline bằng API reviewer thật.
5. Backup/verify/check-only/restore sang đích mới theo T22; kiểm case/release/ảnh và export lại.
6. Ghi SHA/tree, OS/Python/Node, người chạy và actual/evidence. Video lưu ngoài repo, không chứa mật khẩu/cookie/gold.

## Evidence đã có

- Clone từ GitHub vào thư mục tạm mới, venv mới cài requirements-dev, không copy dependency hoặc DB; suite nền 369 test/71 subtest qua. Sau sửa UI: clone cập nhật tới d0543fa, full 375 test/71 subtest qua; quickstart migrate/tạo hai role/import30/rerun0trùng/HTTP đã kiểm, có 3 link CVAT thật và 27 pending.
- Minh có hai lần GitHub Actions Ubuntu kiểm product 2ed4af4/da33936, xem [MINH_QA_20261213](MINH_QA_20261213.md).
- CUA trên máy Văn đã kiểm app QA/restore và CVAT online thật; [biên bản](VAN_FINAL_CLOSEOUT_20261213.md).
- Lượt 13/12 trên commit code `75e7277` (PR #33; sau đó chỉ thêm commit tài liệu, nền `product` `12c69cb`): clone mới từ GitHub, venv Python 3.11.15 mới cài `requirements-dev`, Node 24.14.1; `pip check` sạch. Toàn suite **375 passed, 1 skipped, 71 subtests passed** trong 203,89 giây (skip symlink Windows). DB/upload mới, Alembic `0003_t20`, hai tài khoản tạo qua CLI, import seed **30 case/30 ảnh**, 27 CVAT pending. Health trả đủ capability; E2E HTTP thật: anon 401, login hai role, ảnh seed khớp SHA-256 `e3a65368…`, tạo case → request_info → owner bổ sung/resubmit → approve r1, history 2 mục không lộ gold, publish v1, export Markdown 1.619 byte và PDF 26.546 byte (3 trang, có ảnh nhúng), metrics 200. Đây là kiểm kỹ thuật trên máy hiện hành; chưa thay bước thành viên khác clone/GUI và video.
- [Evidence JSON chi tiết](evidence/t32-clean-clone-75e7277.json): số liệu suite/seed/E2E, hash export và phần chưa kiểm; không chứa mật khẩu, DB hay ảnh.

## Chưa được tự ghi đạt

- [ ] Một thành viên khác clone và chạy GUI theo hướng dẫn, có người/ngày/môi trường thật.
- [ ] Video demo thực mở được và link đã giao.
- [ ] T30 đủ các TC bắt buộc, gồm TC12 theo tiêu chí hiện hành.

Agent clone/CI không thay tên người hoặc video chưa tồn tại. T32 chưa đóng toàn bộ; không tự chuyển owner sang Văn.

## Mẫu biên bản cho người chạy T32

Chỉ điền khi đã thực sự chạy trên máy khác; không điền thay hoặc suy đoán. Giữ biên bản/video ngoài repo nếu có thông tin máy hoặc tài khoản.

| Trường | Giá trị |
|---|---|
| Người chạy / ngày | |
| Máy, OS | |
| Python / Node | |
| Commit (`git rev-parse HEAD`) | |
| Thư mục clone mới | |
| Kết quả `pytest -q` | |
| Kết quả `pip check` | |
| Alembic / seed | |
| Health capabilities | |
| GUI: tạo → request_info → resubmit → approve | |
| GUI: version/export Markdown/PDF | |
| GUI: tìm/CVAT/reuse/metrics | |
| Link video (ngoài repo) | |
| Ghi chú/lỗi còn lại | |

Video tối thiểu: terminal `git rev-parse HEAD` và `git status`; phiên bản Python/Node; chạy suite; health; login hai role; tạo case kèm ảnh/link CVAT; request_info; owner bổ sung/resubmit; approve; publish; mở Markdown/PDF; tìm/lịch sử/reuse/metrics. Không quay mật khẩu, cookie, gold, DB hoặc dữ liệu người tham gia.
