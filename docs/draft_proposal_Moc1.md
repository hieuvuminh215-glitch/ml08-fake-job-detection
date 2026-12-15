# ĐỀ XUẤT DỰ ÁN MỐC 1

## ML08 - Phát hiện tin tuyển dụng lừa đảo từ văn bản và siêu dữ liệu

**Học phần:** Học máy  
**Thành viên:** Phạm Đức Trung Kiên (MSSV: 2451267214); Vũ Minh Hiếu (MSSV: 2451267571)  
**Lớp:** 66TTNT  
**Giảng viên:** Vũ Thị Hạnh  
**Ngày:** 16/12/2026

### Tóm tắt

Đề tài xây dựng quy trình học máy để nhận diện tin tuyển dụng có khả năng lừa đảo bằng cách kết hợp nội dung văn bản với các trường thông tin có cấu trúc. Nhóm sử dụng Employment Scam Aegean Dataset (EMSCAD), khảo sát vấn đề mất cân bằng nhãn và nguy cơ tin trùng làm rò rỉ dữ liệu. Trong phạm vi học phần, nhóm sẽ so sánh mô hình văn bản, mô hình siêu dữ liệu và mô hình kết hợp; kết quả được đánh giá theo cách chia ngẫu nhiên và cách chia có kiểm soát nhóm tin trùng.

### 1. Bài toán và mục tiêu

Tin tuyển dụng lừa đảo có thể khiến người tìm việc mất tiền, lộ thông tin cá nhân hoặc ứng tuyển vào công việc không tồn tại. Dấu hiệu rủi ro có thể nằm trong nội dung mô tả, yêu cầu và quyền lợi, đồng thời xuất hiện ở siêu dữ liệu như thông tin công ty bị thiếu, không có logo hoặc cách đăng tuyển bất thường. Vì vậy, bộ lọc dựa trên một vài từ khóa đơn lẻ có thể bỏ sót những tin được viết khác nhau nhưng cùng mang mục đích lừa đảo.

Bài toán được xác định là phân loại nhị phân một tin tuyển dụng thành tin thật hoặc tin bị gắn nhãn lừa đảo. Đầu ra của hệ thống là điểm rủi ro nhằm hỗ trợ người kiểm duyệt ưu tiên các tin cần xem xét; mô hình không thay thế quá trình xác minh hoặc kết luận pháp lý.

Mục tiêu cụ thể gồm: (1) xây dựng baseline có thể tái lập; (2) trích xuất đặc trưng TF-IDF từ văn bản và đặc trưng từ siêu dữ liệu; (3) so sánh hiệu quả của từng nhóm đặc trưng và mô hình kết hợp; (4) đo ảnh hưởng của các tin trùng hoặc gần trùng tới kết quả đánh giá.

### 2. Dữ liệu

Nhóm sử dụng **Real / Fake Job Posting Prediction (EMSCAD)**. Dữ liệu gốc được xây dựng từ tin tuyển dụng thực tế tại Đại học Aegean; bản CSV hiện dùng được đăng trên [Kaggle bởi Shivam Bansal](https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction). File đã kiểm tra có **17.880 tin và 18 cột**: 17.014 tin thật (95,16%) và 866 tin fraudulent (4,84%). Mã SHA-256 của tệp được lưu trong notebook kiểm tra dữ liệu để nhận diện chính xác phiên bản dataset.

Hai trường thiếu dữ liệu nhiều nhất là `salary_range` (15.012 tin; 83,96%) và `department` (11.547 tin; 64,58%). Tập dữ liệu mất cân bằng và có các tin đăng lặp; các yếu tố này cần được tính đến khi chia tập và đánh giá mô hình. Phạm vi dữ liệu chủ yếu là tin tiếng Anh giai đoạn 2012-2014, do đó kết quả không đại diện trực tiếp cho thị trường tuyển dụng tiếng Việt hiện nay.

### 3. Từ điển dữ liệu

| Trường | Kiểu thực tế | Ý nghĩa |
|---|---|---|
| `job_id` | Số nguyên | Mã định danh tin đăng. |
| `title` | Văn bản | Chức danh công việc. |
| `location` | Văn bản | Địa điểm tuyển dụng. |
| `department` | Văn bản | Phòng ban tuyển dụng; thường bị thiếu. |
| `salary_range` | Văn bản | Khoảng lương được đăng. |
| `company_profile` | Văn bản | Giới thiệu công ty. |
| `description` | Văn bản | Mô tả công việc. |
| `requirements` | Văn bản | Yêu cầu ứng viên. |
| `benefits` | Văn bản | Quyền lợi công việc. |
| `telecommuting` | Số nguyên 0/1 | Có đề cập làm việc từ xa hay không. |
| `has_company_logo` | Số nguyên 0/1 | Có logo công ty hay không. |
| `has_questions` | Số nguyên 0/1 | Có câu hỏi sàng lọc hay không. |
| `employment_type` | Văn bản | Hình thức làm việc. |
| `required_experience` | Văn bản | Mức kinh nghiệm yêu cầu. |
| `required_education` | Văn bản | Trình độ học vấn yêu cầu. |
| `industry` | Văn bản | Ngành nghề. |
| `function` | Văn bản | Nhóm chức năng công việc. |
| `fraudulent` | Số nguyên 0/1 | Nhãn mục tiêu: 1 là fraudulent, 0 là tin thật. |

Thống kê kiểu dữ liệu, giá trị thiếu, tỷ lệ thiếu và số giá trị phân biệt được lưu trong [bảng từ điển dữ liệu](../reports/data_dictionary.csv).

### 4. Phương pháp và đánh giá dự kiến

Nhóm sẽ chuẩn hóa HTML và các chuỗi URL, email, số điện thoại; khảo sát tin trùng dựa trên nội dung mô tả và hồ sơ công ty; đồng thời giữ lại cờ thể hiện trường bị thiếu. Đặc trưng văn bản dự kiến dùng TF-IDF từ và ký tự. Đặc trưng bảng gồm các trường danh mục, chỉ báo thiếu và một số thống kê đơn giản.

Baseline dự kiến gồm luật thủ công và Naive Bayes. Các mô hình so sánh gồm Logistic Regression và Linear SVM trên đặc trưng TF-IDF; mô hình kết hợp sử dụng văn bản và siêu dữ liệu. Nhóm sẽ so sánh `StratifiedKFold` với `StratifiedGroupKFold` hoặc phương án chia nhóm tương đương để các tin trùng không xuất hiện đồng thời ở train và test.

Chỉ số chính là PR-AUC và Recall tại Precision tối thiểu 0,80; kết quả được tổng hợp qua 5 fold. Do lớp fraudulent chiếm 4,84%, accuracy không được dùng riêng lẻ để kết luận mô hình tốt. Việc phân tích sai số sẽ xem xét cả tin giả bị bỏ sót và tin thật bị gắn cờ nhầm.

### 5. Phân công thực hiện

| Thành viên | Nhiệm vụ chính |
|---|---|
| Phạm Đức Trung Kiên | Kiểm tra dữ liệu, EDA, làm sạch văn bản, phát hiện/gom nhóm tin trùng, xây dựng đặc trưng thủ công và phân tích lỗi. |
| Vũ Minh Hiếu | Xây dựng baseline và mô hình văn bản/kết hợp, đánh giá hai cách chia dữ liệu, tổng hợp kết quả và phát triển demo trong phạm vi thời gian. |
| Cả nhóm | Thống nhất thiết kế thí nghiệm; cùng rà soát rò rỉ, giải thích kết quả, hoàn thiện báo cáo, mã nguồn và slide. |

### 6. Khai báo sử dụng AI

Nhóm sử dụng trợ lý AI để hỗ trợ khởi tạo cấu trúc dự án, mã kiểm tra dữ liệu và biên tập bản thảo. Các số liệu trong đề xuất được đối chiếu với CSV bằng mã chạy trong notebook. Nhóm chịu trách nhiệm kiểm tra, hiểu và giải thích toàn bộ mã nguồn cũng như nội dung nộp.

### Tài liệu tham khảo

1. Vidros, S., Kolias, C., Kambourakis, G., & Akoglu, L. (2017). “Automatic Detection of Online Recruitment Frauds: Characteristics, Methods, and a Public Dataset.” *Future Internet*, 9(1), 6. [https://doi.org/10.3390/fi9010006](https://doi.org/10.3390/fi9010006). Bài báo được phát hành theo CC BY 4.0.
2. Bansal, S. (2017). *Real / Fake Job Posting Prediction (EMSCAD)*. Kaggle. [https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction](https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction). Trang dataset ghi giấy phép CC0.
