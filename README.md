# ML08 — Fake Job Posting Detection

Đồ án học máy xây dựng bộ lọc hỗ trợ ưu tiên kiểm tra tin tuyển dụng có dấu hiệu lừa đảo. Dự án sử dụng bộ dữ liệu EMSCAD, kết hợp nội dung văn bản và thông tin có cấu trúc. Kết quả mô hình chỉ hỗ trợ rà soát, không thay thế việc xác minh của con người.

## Tổng quan

- Bài toán: phân loại tin tuyển dụng thật và tin được gắn nhãn fraudulent.
- Mô hình cuối: Linear SVM với TF-IDF và các đặc trưng bổ sung.
- Đánh giá: validation 5-fold theo nhóm và một tập test được giữ riêng.
- Ứng dụng: giao diện Streamlit để chấm điểm một tin hoặc một tệp CSV.

## Dữ liệu

Tải `fake_job_postings.csv` theo hướng dẫn tại [data/README.md](data/README.md) và đặt trong thư mục `data/`. Dữ liệu gốc không được lưu trong Git. Notebook [01_data_overview.ipynb](notebooks/01_data_overview.ipynb) kiểm tra dữ liệu, tính SHA-256 và tạo bảng từ điển.

## Cài đặt

Yêu cầu Python 3.10 trở lên. Trên Windows, chạy trong thư mục gốc của repository:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Chạy ứng dụng cục bộ

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Mở địa chỉ local do Streamlit in ra trong terminal. Ứng dụng cần mô hình đã lưu tại `reports/models/ml08_linear_svm.joblib`, nhưng không cần đọc CSV dữ liệu gốc. Điểm SVM không phải xác suất; các luồng xử lý là gợi ý cần được giám sát.

## Sản phẩm

- Báo cáo: `reports/ML08_final_report.docx`
- Slide: `reports/ML08_final_presentation.pptx`
- Mô hình: `reports/models/ml08_linear_svm.joblib`
- Notebook EDA: `notebooks/01_data_overview.ipynb`
- Notebook thí nghiệm: `notebooks/02_models.ipynb`
- Demo: `app.py`
- Phân tích lỗi: `reports/m4_error_analysis.md`
- Kết quả thử nghiệm làm mờ dấu hiệu: `reports/m4_camouflage_stress_test.csv`

## Kiểm tra

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Tái lập mô hình và báo cáo

Cần có dữ liệu ở `data/fake_job_postings.csv` và split cố định tại `reports/moc3_split.npz`. Tệp `reports/m4_validation_oof.npz` chứa điểm validation out-of-fold cùng SHA-256 dữ liệu để chọn ngưỡng mà không phụ thuộc cache notebook.

```powershell
.\.venv\Scripts\python.exe src/train_final.py
.\.venv\Scripts\python.exe src/analyze_final_errors.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe src/build_final_assets.py
```

Nếu cần tạo lại `m4_validation_oof.npz`, chạy notebook `02_models.ipynb` đến hết để tạo cache cục bộ, sau đó chạy:

```powershell
.\.venv\Scripts\python.exe src/export_validation_oof.py
```

Các kết quả chính được lưu trong `reports/m4_test_results.json`, `reports/m4_analysis_results.json` và các tệp phân tích liên quan. Không dùng tập test để chọn mô hình hoặc điều chỉnh ngưỡng.

## Tài liệu tham khảo

- [Đề xuất Mốc 1](docs/draft_proposal_Moc1.md)
- [Bài báo gốc EMSCAD](docs/EMSCAD_original_paper.pdf)
