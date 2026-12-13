# Ma trận QA của Văn — hiện hành 13/12/2026

Lượt kiểm hiện hành ở [T30_TEST_MATRIX](T30_TEST_MATRIX.md) và [VAN_FINAL_CLOSEOUT](VAN_FINAL_CLOSEOUT_20261213.md). Codex thực hiện theo ủy quyền Văn; TC01–TC11 có actual QA, TC12 thiếu dữ liệu người dùng. Evidence/log/hash/JUnit nằm ngoài Git trong M14_Project_Reports/final-closeout-20261213.

Hai bug UI mới đã sửa: #30 owner bổ sung/resubmit sau request_info, #31 response search cũ ghi đè kết quả mới. Regression FAIL trước/PASS sau và browser retest đều có ghi nhận. Full suite 376 test/71 subtest qua. CVAT dùng online task 2833105; Docker/CVAT local tắt.

Biên bản beta 10/12 giữ nguyên tại [T22_BROWSER_QA](T22_BROWSER_QA.md); các kết quả 330/332/335 test thuộc mốc đó, không dùng thay kết quả hiện tại. [Review 11/12](VAN_CLOSEOUT_REVIEW.md) và [bàn giao Minh/Vũ](VAN_VU_REVIEW_20261213.md) giữ dấu vết lịch sử.

Chỉ công bố điều đã thực chạy; không gọi QA fixture/agent là pilot người dùng, không ghi các thành viên đã chạy khi chỉ có Codex, không tag release khi TC12/T32 còn thiếu.

Bản chốt tải ảnh giữ metadata khi API trả delta; regression backend/auth DTO thật FAIL trước/PASS sau. Browser evidence trước đó giữ riêng theo SHA, xem biên bản phần Văn.
