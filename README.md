# ML08 - Phát hiện tin tuyển dụng lừa đảo

Đồ án môn Học máy của nhóm 2 thành viên. Dự án sử dụng dữ liệu EMSCAD để phân loại tin tuyển dụng thật và tin có dấu hiệu lừa đảo từ văn bản và siêu dữ liệu.

## Bắt đầu

1. Cài Python 3.10 trở lên.
2. Cài thư viện: `pip install -r requirements.txt`.
3. Tải `fake_job_postings.csv` theo hướng dẫn tại [data/README.md](data/README.md).
4. Chạy notebook [01_data_overview.ipynb](notebooks/01_data_overview.ipynb).

Notebook kiểm tra dữ liệu, tính SHA-256 và tạo bảng từ điển tại `reports/data_dictionary.csv`. File dữ liệu gốc không được đưa lên Git.

## Tài liệu

- [Đề xuất Mốc 1](docs/draft_proposal_Moc1.md)
- [Bài báo gốc EMSCAD](docs/EMSCAD_original_paper.pdf)

## Chạy demo trong buổi vấn đáp

Hướng dẫn từng bước nằm trong [Cẩm nang vấn đáp](docs/huong_dan_van_dap.md). Để chạy demo:

1. Mở thư mục repo trong VS Code.
2. Chọn **Terminal → New Terminal**.
3. Chạy:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

4. Khi terminal hiện `Local URL`, mở địa chỉ đó (thường là `http://localhost:8501`) trong trình duyệt.
5. Để dừng demo, quay lại terminal và nhấn `Ctrl+C`.

Demo cần file mô hình `reports/models/ml08_linear_svm.joblib`, nhưng không cần CSV dữ liệu. Có hai tab: chấm một tin và tải CSV để tạo hàng đợi kiểm duyệt. Cụm từ tô sáng là đóng góp của đặc trưng TF-IDF, không phải bằng chứng nhân quả. Trước buổi vấn đáp, hãy mở thử demo một lần và để sẵn repo trong VS Code.

### Cài đặt lần đầu trên máy Windows

Chạy từ thư mục gốc của repo:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Sản phẩm Mốc 5

- Báo cáo Word: `reports/ML08_final_report.docx`
- Slide thuyết trình: `reports/ML08_final_presentation.pptx`
- Cẩm nang vấn đáp: `docs/huong_dan_van_dap.md`
- Mô hình: `reports/models/ml08_linear_svm.joblib`
- Demo: `app.py`
- Notebook thí nghiệm: `notebooks/02_models.ipynb`
- Notebook EDA: `notebooks/01_data_overview.ipynb`
- Phân tích lỗi: `reports/m4_error_analysis.md`
- Thử nghiệm làm mờ dấu hiệu: `reports/m4_camouflage_stress_test.csv`

## Huấn luyện lại và tái lập kết quả

Tạo lại mô hình và kết quả test cần file `data/fake_job_postings.csv` theo hướng dẫn tại [data/README.md](data/README.md). Mô hình đã lưu có thể chạy demo mà không cần dữ liệu. Không huấn luyện lại trong lúc vấn đáp.

```powershell
.\.venv\Scripts\python.exe src/train_final.py
.\.venv\Scripts\python.exe src/analyze_final_errors.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe src/build_final_assets.py
```

Tệp `reports/m4_validation_oof.npz` lưu điểm validation out-of-fold đã dùng chọn ngưỡng và có kèm SHA-256 dataset. Nếu cần tạo lại tệp này từ đầu, chạy notebook `02_models.ipynb` đến hết để tạo cache cục bộ, sau đó:

```powershell
.\.venv\Scripts\python.exe src/export_validation_oof.py
```

Kết quả test và danh sách lỗi được lưu trong `reports/`:

- `reports/m4_test_results.json`
- `reports/m4_analysis_results.json`
- `reports/m4_false_negatives.csv`
- `reports/m4_false_positives.csv`
- `reports/m4_camouflage_stress_test.csv`
- `reports/models/ml08_linear_svm.joblib`
