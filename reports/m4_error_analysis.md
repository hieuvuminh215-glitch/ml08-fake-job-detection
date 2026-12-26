# Phân tích lỗi và kiểm tra độ bền

## Tin giả bị bỏ sót

- Có 57 false negative trong tập test; file CSV lưu tối đa 20 mẫu gần ngưỡng nhất.
- Trong 20 mẫu được xem, 15 không có logo, 16 không có câu hỏi sàng lọc và 12 thiếu hồ sơ công ty.
- Các cụm lộ liễu trong 20 mẫu:

  - `work from home`: 1/20 mẫu
  - `no experience`: 1/20 mẫu
  - `earn up to`: 0/20 mẫu
  - `wire transfer`: 0/20 mẫu
  - `processing fee`: 0/20 mẫu
  - `urgent`: 0/20 mẫu

Diễn giải: phần lớn mẫu bị bỏ sót không chứa các cụm lộ liễu đã kiểm tra. Điều này cho thấy chỉ dựa vào danh sách từ khóa đơn giản không đủ để bắt mọi tin giả.

## Tin thật bị cảnh báo nhầm

- Có 15 false positive; tất cả được lưu vì số lượng ít hơn 20.
- Trong các mẫu được xem, 12 thiếu khoảng lương, 8 thiếu phòng ban và 6 thiếu hồ sơ công ty.
- Số mẫu có cùng hồ sơ công ty lặp lại nhiều nhất: 8. Đây là dấu hiệu cần xem xét khả năng mô hình bám theo mẫu công ty/campaign, không phải bằng chứng nhân quả.

Diễn giải: trường bị thiếu xuất hiện ở cả tin thật và tin giả. Không nên dùng việc thiếu logo, lương hoặc hồ sơ làm căn cứ đơn lẻ để chặn tin.

## Thử làm mờ dấu hiệu ở 10 tin giả

Chọn 10 tin giả thuộc 10 nhóm tin trùng khác nhau trong test, có các cụm gợi ý lộ liễu; thay các cụm như work from home, earn up to, processing fee hoặc urgent bằng cách diễn đạt trung tính. Nhãn không bị đổi và điểm trước/sau được ghi tại `reports/m4_camouflage_stress_test.csv`.
- Điểm trung bình trước: 0.701.
- Điểm trung bình sau: 0.342.
- Thay đổi trung bình: -0.358.
- Số tin vẫn vượt ngưỡng chặn sau khi sửa câu chữ: 8/10.

Đây là thử nghiệm đối kháng có kiểm soát trên các tin giả test sau khi mô hình/threshold đã khóa; không dùng nó để chọn lại mô hình hay ngưỡng. Việc thay cụm từ là mô phỏng, không phải tin tuyển dụng mới được xác minh.

## Luồng xử lý

- Duyệt tự động: 3,395 tin.
- Kiểm tra thủ công: 50 tin.
- Chặn: 131 tin.

Các ngưỡng được chọn bằng validation. Trong ứng dụng thực tế, luồng tự động/chặn cần có người chịu trách nhiệm, giám sát và cơ chế khiếu nại.
