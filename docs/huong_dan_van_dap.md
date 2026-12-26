# Cẩm nang vấn đáp ML08 — hướng dẫn từng bước

Tài liệu này dành cho thành viên lần đầu trình bày đồ án. Không cần đọc code liên tục; hãy dùng slide để kể câu chuyện, rồi mở VS Code, GitHub hoặc demo khi giảng viên yêu cầu xem minh chứng.

## 1. Những gì cần mở trên laptop

Trước buổi vấn đáp, mở sẵn:

1. `reports/ML08_final_presentation.pptx`
2. Thư mục repo `ml08-fake-job-detection` trong VS Code
3. README ở mục **Chạy demo trong buổi vấn đáp**
4. Nếu muốn chạy demo: mở terminal trong thư mục gốc repo

Demo dùng mô hình đã lưu trong repo, không cần tải CSV và không cần chạy lại huấn luyện. Hãy thử mở demo ở nhà trước, rồi đóng bằng `Ctrl+C`.

## 2. Buổi vấn đáp trông như thế nào?

### Khi ngồi xuống

Nói:

> “Thưa cô, nhóm em xin trình bày đề tài ML08: phát hiện tin tuyển dụng có dấu hiệu lừa đảo. Nhóm em có hai thành viên. Em xin trình bày bài toán, dữ liệu, cách đánh giá, kết quả và minh họa ứng dụng.”

Sau đó mở PowerPoint, bấm **Slide Show → From Beginning** hoặc nhấn `F5`.

### Slide 1 — tên đề tài

Chỉ vào tên đề tài rồi nói:

> “Mục tiêu là hỗ trợ người kiểm duyệt tìm những tin cần xem trước. Ứng dụng đưa ra điểm nghi ngờ, không tự kết luận một công ty phạm lừa đảo.”

### Slide 2 — dữ liệu

Chỉ lần lượt ba ô số:

> “Nhóm dùng 17.880 tin. Có 866 tin gắn nhãn fraudulent, khoảng 4,84%. Vì tin giả ít hơn nhiều, chỉ đếm phần trăm đoán đúng có thể gây hiểu nhầm.”

### Slide 3 — tin trùng và cách chia

Chỉ vào hai ô:

> “Chia ngẫu nhiên có thể để bản tin A ở phần học và bản sao ở phần kiểm tra. Khi đó máy đã gặp nội dung gần giống. Chia theo nhóm giữ các bản trùng cùng phía; nhóm dùng cách này làm kết quả chính.”

Nếu cô hỏi `22,25%`:

> “Trong cách chia ngẫu nhiên, 22,25% tin ở phần validation có mô tả trùng nguyên văn với tin ở phần train. Với chia theo nhóm, số nhóm trùng bị chia cắt giữa hai phía là 0%.”

### Slide 4 — quy trình

Chỉ từ trái sang phải:

> “Đầu tiên nhóm khảo sát dữ liệu; sau đó làm sạch; biến chữ thành con số; so sánh baseline và mô hình; cuối cùng làm ứng dụng để hỗ trợ kiểm duyệt.”

### Slide 5 — kết quả validation

Chỉ vào cột SVM:

> “Validation chia theo nhóm cho SVM PR-AUC 0,637. Chia ngẫu nhiên cho 0,937 nhưng có nguy cơ rò rỉ từ tin trùng, nên nhóm không lấy đó làm kết quả chính.”

### Slide 6 — thử các loại đặc trưng

Nói:

> “Nhóm thử chỉ dùng văn bản và thêm đặc trưng thủ công, thông tin bảng. Trong phép thử Logistic Regression C=1 này, văn bản đơn lẻ đạt 0,618 còn tổ hợp đạt 0,552. Vì vậy tổ hợp này chưa cải thiện kết quả; không có nghĩa thông tin bảng vô ích với mọi mô hình.”

### Slide 7 — kết quả test cuối

Đọc ba ô trên cùng:

> “Sau khi chốt mô hình và ngưỡng bằng validation, nhóm đánh giá tập test một lần. PR-AUC là 0,814; Precision là 88,55%; Recall là 67,05%.”

Đọc bốn ô dưới:

> “Mô hình tìm đúng 116 tin giả, bỏ sót 57 tin giả, báo nhầm 15 tin thật và đoán đúng 3.388 tin thật.”

Không nói PR-AUC 0,814 là “đúng 81,4%”.

### Slide 8 — ba luồng

Nói:

> “Điểm thấp được duyệt tự động, điểm trung gian chuyển người xem, điểm cao bị đưa vào luồng chặn. Các ngưỡng được chọn trên validation, không dùng test để điều chỉnh. Trong thực tế, quyết định chặn vẫn cần quy trình giám sát.”

### Slide 9 — lỗi và độ bền

Nói:

> “Nhóm xem 20 tin giả bị bỏ sót gần ngưỡng và các tin thật bị báo nhầm. Nhóm cũng làm mờ các cụm từ dễ nhận ra trên 10 tin giả thuộc 10 nhóm khác nhau. Điểm trung bình giảm 0,358; 9 trong 10 tin vẫn vượt ngưỡng chặn. Đây là phép thử mô phỏng, không phải dữ liệu mới.”

### Slide 10 — demo và giới hạn

Nói:

> “Demo nhận một tin hoặc CSV, hiển thị điểm, cụm từ ảnh hưởng và hàng đợi kiểm tra. Dataset là tiếng Anh cũ nên chưa thể kết luận mô hình dùng tốt cho tin Việt Nam. Nhóm chỉ đề xuất dùng nó để hỗ trợ, không thay người xác minh.”

Kết thúc:

> “Nhóm em xin cảm ơn cô. Nhóm sẵn sàng trả lời câu hỏi và mở notebook hoặc demo nếu cô muốn kiểm tra.”

## 3. Khi giảng viên muốn xem demo

### Mở demo trong VS Code

1. Trong VS Code, mở thư mục gốc `ml08-fake-job-detection`.
2. Bấm **Terminal → New Terminal**.
3. Kiểm tra terminal đang ở thư mục repo. Nếu cần, gõ:

   ```powershell
   cd C:\ml08-fake-job-detection
   ```

4. Chép lệnh từ README hoặc gõ:

   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```

5. Chờ dòng `Local URL`, rồi nhấn `Ctrl` và bấm vào địa chỉ, hoặc mở `http://localhost:8501` trong trình duyệt.
6. Chọn **Kiểm tra một tin**, nhập ví dụ, bấm **Đánh giá tin**.
7. Chỉ cho cô xem điểm SVM, luồng xử lý, cụm từ tô sáng và các trường còn trống.
8. Nếu cô muốn xem danh sách, chọn **Kiểm tra danh sách CSV**, tải CSV mẫu, bấm chấm điểm và tải hàng đợi.
9. Kết thúc thì quay lại terminal, nhấn `Ctrl+C`.

Ví dụ tin minh họa:

```text
Title: Work from Home Assistant
Description: Earn up to $500 per week. No experience required.
Requirements: Pay a processing fee to start.
```

Đây chỉ là dữ liệu minh họa. Điểm của máy không chứng minh tin thật sự lừa đảo.

### Nếu demo báo lỗi

- Nếu báo thiếu file mô hình: kiểm tra `reports/models/ml08_linear_svm.joblib` có trong repo.
- Nếu báo thiếu thư viện: chỉ cài trước buổi vấn đáp bằng lệnh cài đặt ở README; không nên xử lý cài đặt dài dòng trước mặt cô.
- Nếu mạng không có: demo vẫn chạy local sau khi đã cài thư viện và có file mô hình.
- Nếu demo không mở kịp: tiếp tục bằng slide và mở ảnh chụp màn hình/kết quả đã lưu; nói rõ demo đang gặp lỗi môi trường, không bịa là đã chạy thành công.

## 4. Khi giảng viên muốn xem VS Code hoặc code

Không bấm **Run All** notebook trong vấn đáp. Notebook lớn và có thể chạy lâu.

### Chỉ luồng tạo mô hình

1. Trong Explorer bên trái, mở `src/train_final.py`.
2. Chỉ phần đọc CSV và tập chia `moc3_split.npz`.
3. Chỉ phần chọn ngưỡng từ validation OOF.
4. Chỉ phần huấn luyện Linear SVM, dự đoán test và lưu kết quả.

Nói:

> “Train là phần máy học; validation dùng chọn mô hình và ngưỡng; test được giữ riêng để đánh giá cuối.”

### Chỉ luồng xử lý văn bản

1. Mở `src/ml08_pipeline.py`.
2. Nhấn `Ctrl+F`, gõ `clean_text`.
3. Chỉ đoạn bỏ HTML và chuẩn hóa URL/email/số điện thoại.
4. Nhấn `Ctrl+F`, tìm `TfidfVectorizer` hoặc `fit_feature_artifact`.

Nói:

> “TF-IDF đổi văn bản thành con số. Nó chỉ được fit trên phần train; sau đó mới áp dụng lên validation/test.”

### Chỉ kết quả đã lưu

Trong Explorer, mở `reports/m4_test_results.json`. Chỉ:

- `test_pr_auc`
- `test_precision`
- `test_recall`
- `confusion_matrix`
- `threshold`

Không mở CSV dài trừ khi cô hỏi mẫu lỗi.

### Nếu cô muốn chạy kiểm tra tự động

Trong terminal, từ thư mục gốc:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Kết quả hiện `4 passed` nghĩa là bốn kiểm tra nhỏ cho bộ tiền xử lý/đặc trưng đã chạy thành công. Nó không thay thế đánh giá test của mô hình.

## 5. Khi giảng viên muốn xem Git/GitHub

Mở repo:

`https://github.com/hieuvuminh215-glitch/ml08-fake-job-detection`

Hoặc trong VS Code, mở README. Chỉ các thư mục:

- `notebooks`: notebook EDA và thí nghiệm
- `src`: pipeline và lệnh huấn luyện
- `reports`: kết quả, mô hình, slide, báo cáo
- `app.py`: demo

Nói:

> “Repo lưu code, notebook, kết quả và hướng dẫn để thành viên khác chạy lại. CSV dữ liệu gốc không lưu trên Git vì file lớn; README hướng dẫn tải.”

## 6. Các con số — giải nghĩa từng số

| Con số | Nghĩa là gì? | Câu nói dễ nhớ |
|---|---|---|
| 17.880 | Tổng số tin trong CSV | “Quy mô dữ liệu là 17.880 tin.” |
| 18 cột | 17 thông tin đầu vào và 1 nhãn | “Máy dùng 17 trường để đoán nhãn.” |
| 17.014 | Số tin nhãn thật | “Phần lớn tin trong dataset là tin thật.” |
| 866 | Số tin nhãn fraudulent | “Có 866 tin được gắn nhãn giả.” |
| 4,84% | Tỷ lệ 866 trên 17.880 | “Cứ 100 tin có gần 5 tin giả.” |
| 83,96% | Tỷ lệ thiếu salary_range | “Khoảng lương thường bị bỏ trống.” |
| 64,58% | Tỷ lệ thiếu department | “Phòng ban cũng thường bị bỏ trống.” |
| 4.607 | Số nhóm sau gom các tin giống nhau | “Đây là số nhóm, không phải số tin.” |
| 22,25% | Tỷ lệ mô tả test trùng nguyên văn train trong chia ngẫu nhiên | “Chia ngẫu nhiên có nguy cơ máy gặp bản sao.” |
| 0% | Tỷ lệ nhóm trùng bị tách giữa train/validation ở cách chia nhóm | “Chia theo nhóm giữ bản trùng cùng phía.” |
| 5 folds | Năm lượt validation | “Mỗi lượt giữ một phần làm bài kiểm tra.” |
| 14.304 | Số tin trainval | “Dùng để học và chọn mô hình/ngưỡng.” |
| 3.576 | Số tin test | “Giữ riêng cho đánh giá cuối.” |
| 0,637 | PR-AUC SVM theo nhóm trên validation | “Điểm xếp hạng, không phải 63,7% chính xác.” |
| 0,937 | PR-AUC SVM chia ngẫu nhiên | “Cao nhưng có thể bị làm đẹp bởi bản tin trùng.” |
| 0,814 | PR-AUC SVM trên test | “Kết quả trên một tập test; không phải tỷ lệ đoán đúng.” |
| 88,55% | Precision trên test | “Trong tin bị gắn cờ, gần 89% là giả.” |
| 67,05% | Recall trên test | “Mô hình tìm được khoảng 67 trong 100 tin giả.” |
| 116 | Tin giả tìm đúng | “Máy đánh dấu đúng 116 tin giả.” |
| 57 | Tin giả bị bỏ sót | “Đây là false negative.” |
| 15 | Tin thật bị cảnh báo nhầm | “Đây là false positive.” |
| 3.388 | Tin thật được đoán đúng | “Đây là true negative.” |
| 3.395 / 50 / 131 | Số tin ở ba luồng trên test | “Lần lượt duyệt tự động, xem thủ công, chặn.” |
| -0,358 | Mức thay đổi trung bình điểm trong phép thử làm mờ cụm từ | “Điểm giảm trung bình; đây là mô phỏng độ bền.” |
| 9/10 | Tin vẫn vượt ngưỡng sau khi làm mờ cụm từ | “Một số dấu hiệu khác ngoài cụm từ vẫn giữ điểm cao.” |

## 7. Các từ viết tắt

- **EDA**: xem và hiểu dữ liệu trước khi huấn luyện.
- **ML**: Machine Learning, học máy.
- **TF-IDF**: cách đổi từ/cụm từ thành các con số.
- **SVM**: mô hình tìm ranh giới để phân biệt hai nhóm.
- **C=3**: giá trị điều chỉnh SVM được chọn bằng validation.
- **CV / 5-fold**: kiểm tra chéo; chia trainval thành 5 lượt.
- **PR-AUC**: điểm tổng hợp khả năng xếp tin giả lên trước tin thật ở nhiều ngưỡng.
- **Precision**: trong tin bị cảnh báo, bao nhiêu phần trăm là giả.
- **Recall**: trong tất cả tin giả, tìm ra bao nhiêu phần trăm.
- **Baseline**: mốc đơn giản để so sánh mô hình.
- **False positive**: tin thật nhưng máy báo giả.
- **False negative**: tin giả nhưng máy bỏ qua.
- **Ablation**: phép thử bỏ/thêm nhóm đặc trưng để xem kết quả đổi thế nào.
- **Threshold/ngưỡng**: điểm cắt để quyết định luồng xử lý; điểm SVM không phải xác suất.

## 8. Câu hỏi vấn đáp có thể gặp

**Cô: Vì sao không dùng Accuracy làm chỉ số chính?**

> “Vì tin giả chỉ chiếm 4,84%. Nếu máy đoán mọi tin đều là thật, accuracy vẫn gần 95% nhưng không tìm được tin giả nào.”

**Cô: Vì sao PR-AUC test cao hơn validation?**

> “Validation là trung bình 5 fold; test là một lần chia riêng có 173 tin giả. Độ khó của từng lần chia có thể khác nhau. Nhóm báo cáo cả hai, không coi một test split là bằng chứng ổn định tuyệt đối.”

**Cô: Vì sao SVM chia ngẫu nhiên được 0,937?**

> “Trong chia ngẫu nhiên, 22,25% mô tả validation trùng nguyên văn train. Có thể mô hình nhận lại nội dung đã thấy; vì vậy nhóm dùng chia theo nhóm làm kết quả chính.”

**Cô: PR-AUC 0,814 có nghĩa đúng 81,4% không?**

> “Không. Đó là điểm tổng hợp Precision-Recall, không phải tỷ lệ dự đoán đúng.”

**Cô: Vì sao đặt Precision tối thiểu 0,80?**

> “Nếu chặn nhầm quá nhiều tin thật sẽ làm ảnh hưởng nhà tuyển dụng và người tìm việc. Nhóm ưu tiên giữ Precision tối thiểu 0,80 khi chọn ngưỡng chặn, rồi quan sát Recall.”

**Cô: SVM có xác suất 0,9 nghĩa là 90% tin giả không?**

> “Không. Điểm SVM là điểm quyết định, không phải xác suất đã hiệu chỉnh.”

**Cô: Nếu thiếu logo thì có phải tin giả không?**

> “Không. Công ty nhỏ cũng có thể không có logo. Đây chỉ là một dấu hiệu cần người kiểm duyệt xem cùng các thông tin khác.”

**Cô: Nếu bỏ company_profile thì kết quả đổi ra sao?**

> “Nhóm cần chạy phép ablation giữ nguyên cách chia và chỉ bỏ trường đó. Nếu chưa chạy phép đó, em sẽ nói rõ chưa có con số để kết luận, không đoán.”

**Cô: Có dùng được cho tin tuyển dụng Việt Nam không?**

> “Chưa thể kết luận. Dataset là tin tiếng Anh giai đoạn 2012–2014. Cần dữ liệu tiếng Việt mới và đánh giá lại.”

**Cô: AI đã làm phần nào?**

> “AI hỗ trợ khởi tạo và rà soát một phần code/tài liệu. Nhóm kiểm tra kết quả và chịu trách nhiệm hiểu, giải thích, chạy lại toàn bộ quy trình.”

## 9. Chia phần cho hai người

Theo đề xuất hiện có:

- **Phạm Đức Trung Kiên**: EDA, làm sạch, gom nhóm trùng, đặc trưng thủ công/bảng và phân tích lỗi.
- **Vũ Minh Hiếu**: baseline, mô hình, đánh giá hai cách chia, demo.
- **Cả hai**: thống nhất thí nghiệm, báo cáo, slide và hiểu toàn quy trình.

Hãy thống nhất lại với bạn cùng nhóm để lời trình bày phản ánh đúng việc mỗi người thực sự làm. Giảng viên có thể hỏi bạn về phần của bạn kia.

## 10. Nếu chưa biết câu trả lời

Đừng đoán. Có thể nói:

> “Em chưa nhớ chính xác con số/đoạn code đó. Em xin mở notebook hoặc kết quả đã lưu để kiểm tra và giải thích.”

Hoặc:

> “Nhóm chưa chạy riêng phép thử đó nên em không muốn kết luận khi chưa có số liệu.”

Trung thực, bình tĩnh và biết tìm đúng minh chứng tốt hơn là trả lời một con số sai.
