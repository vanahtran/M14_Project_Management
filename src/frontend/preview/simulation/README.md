# Dữ liệu mô phỏng để minh họa công thức

Toàn bộ số giây, đáp án đúng/sai, profile SIM và lượt reuse trong thư mục này được tự đặt ngày 15/12/2026. Không có người tham gia thật, không phải raw log thực nghiệm, không phải agent QA và không được nhập vào dữ liệu pilot hoặc dùng để nghiệm thu.

Căn cứ chỉ là **cấu trúc** 3–5 người, 5 câu mỗi điều kiện trong protocol dự án và công thức tại docs/METRICS.md. Cỡ hiệu ứng không có căn cứ thực nghiệm: 13,04% chỉ là kết quả phép tính trên dữ liệu giả định, không phải dự báo hay mục tiêu được xác nhận. Các bộ đề QA hiện tại chưa được xác minh tương đương.

synthetic-attempts.csv chứa 40 dòng giả định, summary.json ghi tổng hợp và giả định. Mọi lượt giả định đều hoàn thành/hợp lệ/đã chấm; reuse đếm khóa người + task + revision khác nhau. Các revision/task SIM không tồn tại trong database.
