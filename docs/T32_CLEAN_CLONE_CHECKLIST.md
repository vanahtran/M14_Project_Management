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

## Chưa được tự ghi đạt

- [ ] Một thành viên khác clone và chạy GUI theo hướng dẫn, có người/ngày/môi trường thật.
- [ ] Video demo thực mở được và link đã giao.
- [ ] T30 đủ các TC bắt buộc, gồm TC12 theo tiêu chí hiện hành.

Agent clone/CI không thay tên người hoặc video chưa tồn tại. T32 chưa đóng toàn bộ; không tự chuyển owner sang Văn.
