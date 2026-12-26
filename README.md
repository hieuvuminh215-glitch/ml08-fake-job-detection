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

Mở thư mục repo trong VS Code, chọn **Terminal → New Terminal**, rồi chạy:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Khi terminal hiện `Local URL`, mở địa chỉ đó (thường là `http://localhost:8501`) trong trình duyệt. Để dừng demo, quay lại terminal và nhấn `Ctrl+C`.

Demo cần file mô hình `reports/models/ml08_linear_svm.joblib`, nhưng không cần CSV dữ liệu. Trước buổi vấn đáp, hãy mở thử demo một lần và để sẵn repo trong VS Code.

### Cài đặt lần đầu trên máy Windows

Chạy từ thư mục gốc của repo:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Sản phẩm Mốc 5

- Báo cáo Word: `reports/ML08_final_report.docx`
- Slide thuyết trình: `reports/ML08_final_presentation.pptx`
- Mô hình: `reports/models/ml08_linear_svm.joblib`
- Demo: `app.py`
- Notebook thí nghiệm: `notebooks/02_models.ipynb`
- Notebook EDA: `notebooks/01_data_overview.ipynb`

## Huấn luyện lại và tái lập kết quả

Chỉ cần các lệnh sau nếu muốn tạo lại mô hình và kết quả test. Việc này cần file `data/fake_job_postings.csv` theo hướng dẫn tại [data/README.md](data/README.md), và có thể mất thời gian. Không chạy bước này trong lúc vấn đáp; demo dùng mô hình đã lưu.

```powershell
.\.venv\Scripts\python.exe src/train_final.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe src/build_final_assets.py
```

Kết quả test và danh sách lỗi được lưu trong `reports/`:

- `reports/m4_test_results.json`
- `reports/m4_false_negatives.csv`
- `reports/m4_false_positives.csv`
- `reports/models/ml08_linear_svm.joblib`
