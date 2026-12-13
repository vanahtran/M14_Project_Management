# Tích hợp nhóm và việc còn lại — 13/12/2026

Codex thực hiện theo yêu cầu Văn: ghép toàn bộ nhánh thành viên vào `product`, tự xử lý xung đột và rà việc cần phân công. Đây là kiểm kỹ thuật, không ghi approval hoặc nghiệm thu thay thành viên.

## Nhánh được đối chiếu

| Nhánh | Head remote lúc nhận | Kết quả rà |
|---|---|---|
| `product` | `bf7f4ff` | Đã có PR #24, bản sửa T28 và form attempt |
| `van` | `4841248` | Đã nằm trong product qua PR #23 |
| `hoa` | `cbcf0d6` | Đã nằm trong product, gồm nút reuse |
| `tung` | `2c0a8e9` | Đã nằm trong product, review/export đã đăng ký với auth chung |
| `minh` | `2581e80` | Ghép thêm bốn file cập nhật bàn giao/evidence sau PR #24 |
| `vu` | `42f45aa` | Ghép tài liệu bàn giao kỹ thuật và kết quả agent QA; PR #25 |

Ghép trên nhánh `van`, đưa vào `product` qua PR; không push trực tiếp vào product/main. Không có xung đột nội dung. Chuẩn hóa dòng trắng cuối ba tài liệu Minh để `git diff --check` đạt. Không sửa code ứng dụng, schema hoặc dataset trong đợt này.

## Kiểm chứng đợt này

Toàn suite: **355 passed, 71 subtests passed** trong 33,06 giây; một cảnh báo deprecation Starlette/httpx. Seed dry-run: **30 case/30 ảnh, 0 lỗi, 30 cảnh báo CVAT pending**. `pip check` không có dependency hỏng; `git diff --check` đạt sau chuẩn hóa dòng trắng. Test dùng fixture/DB tạm, không migrate hoặc restore DB đang dùng. Không chạy lại browser trong đợt tích hợp tài liệu; evidence browser trước đó giữ nguyên ngày/SHA trong [bàn giao Minh](MINH_FINAL_HANDOFF.md).

## Đề xuất giao việc tiếp, giữ owner hiện hành

Đây là danh sách để Văn chốt với nhóm, chưa đặt hạn hoặc cam kết giờ thay thành viên và chưa cập nhật Sheets.

| Người | Việc cần nhận/chốt | Đầu ra để kiểm |
|---|---|---|
| Tùng | T07: cung cấp và kiểm ba link CVAT thật; chủ trì T30 sau khi chốt SHA/môi trường; T32 clone sạch trên máy thành viên khác và quay video | Job/frame/ảnh đối chiếu; TC01–TC12 có actual/evidence/ngày/người; hướng dẫn đã chạy và link video |
| Hòa | Kiểm chéo export Markdown/PDF của Tùng, đồng bộ UI_FLOW với API hiện tại; nhận lỗi UI T27 từ rehearsal/pilot | File xuất đúng ảnh/tiếng Việt/snapshot; mapping status/field/role; issue và retest nếu có lỗi |
| Minh | Chạy/xác nhận TC05 review đồng thời và TC11 restore trên SHA nghiệm thu theo checklist đã bàn giao; kiểm T15/T22; tiếp tục T28 khi phát sinh lỗi dữ liệu/quyền | Evidence trên môi trường nhóm; nguồn xác nhận review; regression/retest hoặc biên bản không phát sinh lỗi |
| Vũ | Bàn giao link raw CSV/JSON/báo cáo agent ngoài Git; đối chiếu các điểm VAN-R01–R03/R05 trước công bố kết quả; cùng Văn chốt phạm vi T26/T29 | Mapping đề/guideline/gold và mẫu số kiểm được; phân biệt đo agent và người, thời gian theo vòng và theo câu; nguồn xác nhận T24 |
| Văn | Chốt SHA/DB ảnh QA/origin/tài khoản và nơi evidence; thu xác nhận/review còn thiếu; tổng hợp T25/T31/T33, chạy thử demo cùng Tùng | Bảng việc/nghiệm thu có nguồn; báo cáo/slide riêng; release checklist cập nhật sau T30/T32 |

Ưu tiên: chốt môi trường và CVAT → nghiệm thu T30/kiểm chéo → sửa lỗi nếu có → clone sạch/video, demo và bàn giao. Nếu nhóm giữ mục tiêu pilot có người tham gia theo [runbook](PILOT_RUNBOOK.md), Vũ tổ chức cohort riêng và tổng hợp T26/T29 trước khi công bố hiệu quả cho người dùng. [Bàn giao Vũ](VU_BUILD_HANDOFF.md) ghi agent QA đã hoàn tất nhưng số liệu người tham gia chưa đo; không dùng số agent thay số người.

T29 hiện vẫn nhận thời gian 0/Infinity và tính điểm/thời gian ở dòng thiếu participant/question; chưa khử trùng ID lượt cho các mẫu số này (`scripts/analyze_pilot.py`). Vũ cần bổ sung kiểm đầu vào hoặc bàn giao biên bản kiểm độc lập trước công bố. VAN-R01–R03 là các yêu cầu rà nội dung từ [review 11/12](VAN_CLOSEOUT_REVIEW.md), chưa có bằng chứng đóng từng mục trong các cập nhật vừa nhận; cần đối chiếu với Vũ, không suy ra tác giả chưa xử lý ngoài repo.

API tạo/publish guideline đã có; UI tương ứng còn là mục chưa phân công trong [release checklist](RELEASE_CHECKLIST.md). Nếu demo giữ cách gọi API reviewer hiện hành thì không tự thêm scope UI. Chưa tag/release hoặc chuyển task/TC sang Done trong đợt tích hợp này. Checklist 11/12 là mốc lịch sử; danh sách trên đã tính cả cập nhật Minh/Vũ ngày 12/12.
