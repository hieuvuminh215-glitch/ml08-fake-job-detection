# ML08 - Báo cáo Mốc 4

## Bài toán

Đồ án phát hiện tin tuyển dụng giả bằng EMSCAD, kết hợp TF-IDF văn bản, đặc trưng thủ công và đặc trưng bảng. Dữ liệu có 17.880 tin, gồm 866 tin giả (4,84%).

## Cách đánh giá

- Tập test được đóng băng với 3.576 tin.
- Tập trainval có 14.304 tin.
- Nhóm tin trùng không xuất hiện đồng thời ở trainval và test.
- Validation cuối cùng được thực hiện theo chia nhóm 5-fold.
- Ngưỡng Precision ≥ 0,80 được chọn bằng validation trainval, không được điều chỉnh trên test.
- Test được đánh giá một lần với mô hình Linear SVM C=3.

## Kết quả test

- PR-AUC: **0,813736**
- Precision: **88,55%**
- Recall: **67,05%**
- True Positive: 116
- False Positive: 15
- True Negative: 3.388
- False Negative: 57
- Ngưỡng: **0,110194**
- Ngưỡng duyệt thủ công: **-0,229911**
- Duyệt tự động: **3.395 tin**
- Kiểm tra thủ công: **50 tin**
- Chặn: **131 tin**

Precision tại ngưỡng này nghĩa là trong các tin mô hình cảnh báo, khoảng 88,55% là tin giả; Recall nghĩa là mô hình phát hiện khoảng 67,05% tổng số 173 tin giả trong test.

## Phân tích lỗi

Danh sách mẫu đã được lưu:

- [Tin giả bị bỏ sót](/C:/ml08-fake-job-detection/reports/m4_false_negatives.csv): 57 tin, file lưu tối đa 20 mẫu đầu.
- [Tin thật bị cảnh báo nhầm](/C:/ml08-fake-job-detection/reports/m4_false_positives.csv): 15 tin, file lưu tối đa 20 mẫu đầu.

Các lỗi cần xem xét theo dạng văn bản, trường thông tin bị thiếu, nhóm công ty, ngành và địa điểm. Danh sách này không được dùng để chỉnh mô hình sau khi đã đánh giá test.

## Giới hạn

- Dữ liệu chủ yếu là tin tiếng Anh từ giai đoạn 2012-2014.
- Một số nhãn có thể bỏ sót tin giả.
- Mô hình có thể dựa vào tên công ty, địa danh hoặc ngành cụ thể trong dữ liệu.
- Không áp dụng kết quả tự động cho thị trường Việt Nam chưa có dữ liệu đánh giá tương ứng.
- Demo chỉ hỗ trợ kiểm tra ban đầu, không thay thế xác minh pháp lý hoặc kiểm tra của người vận hành.

## Tái lập

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe src/train_final.py
.venv\Scripts\python.exe -m streamlit run app.py
```

Mô hình đã huấn luyện: [ml08_linear_svm.joblib](/C:/ml08-fake-job-detection/reports/models/ml08_linear_svm.joblib)

Kết quả test: [m4_test_results.json](/C:/ml08-fake-job-detection/reports/m4_test_results.json)
