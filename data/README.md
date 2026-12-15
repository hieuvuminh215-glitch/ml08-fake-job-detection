# Hướng dẫn dữ liệu EMSCAD

Dữ liệu gốc Employment Scam Aegean Dataset (EMSCAD) được xây dựng tại Đại học Aegean. Bản **Real / Fake Job Posting Prediction** do Shivam Bansal đăng trên Kaggle.

- Trang tải: [Real / Fake Job Posting Prediction trên Kaggle](https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction)
- Tệp cần tải: `fake_job_postings.csv`.
- Trang Kaggle hiện ghi giấy phép **CC0** cho bản dataset. Bài báo giới thiệu dataset có giấy phép CC BY 4.0; đây là hai tài nguyên và giấy phép riêng.

## Cách tải và đặt tệp

1. Đăng nhập Kaggle và mở trang dataset ở trên.
2. Chọn **Download**; giải nén gói tải về nếu cần.
3. Đặt `fake_job_postings.csv` trực tiếp trong thư mục `data/` này.
4. Không đưa CSV hoặc ZIP dữ liệu lên Git. `.gitignore` đã chặn các định dạng này.

Notebook sẽ kiểm tra SHA-256 và thống kê lại đúng phiên bản dữ liệu mà nhóm tải. Theo kiểm tra hiện tại, tệp có 17.880 tin tuyển dụng; trong đó 17.014 tin thật và 866 tin fraudulent.