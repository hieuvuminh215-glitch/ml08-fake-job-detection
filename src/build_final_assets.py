import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Inches, Pt
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches as PPTXInches
from pptx.util import Pt as PPTXPt


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "reports" / "m4_test_results.json"


def read_results():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for i, header in enumerate(headers):
        table.rows[0].cells[i].text = str(header)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
    return table


def build_report(results):
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(1.8)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(2)
    section.right_margin = Cm(2)

    title = doc.add_heading("BÁO CÁO ĐỒ ÁN ML08", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle = doc.add_paragraph(
        "Phát hiện tin tuyển dụng lừa đảo từ văn bản và siêu dữ liệu"
    )
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph("Nhóm: ML08")
    doc.add_paragraph("Thành viên:")
    doc.add_paragraph("1. Phạm Đức Trung Kiên")
    doc.add_paragraph("2. Vũ Minh Hiếu")
    doc.add_paragraph("Lớp: 66TTNT")
    doc.add_paragraph("Giảng viên: Vũ Thị Hạnh")
    doc.add_page_break()

    doc.add_heading("1. Mục tiêu và bài toán", level=1)
    doc.add_paragraph(
        "Dự án xây dựng bộ lọc nhận diện tin tuyển dụng giả bằng cách phân loại "
        "nhị phân: tin thật được gắn nhãn 0 và tin fraudulent được gắn nhãn 1."
    )
    doc.add_paragraph(
        "Đầu ra là điểm rủi ro để hỗ trợ người kiểm duyệt ưu tiên tin cần xem xét. "
        "Mô hình không thay thế việc xác minh hoặc đưa ra kết luận pháp lý."
    )

    doc.add_heading("2. Dữ liệu", level=1)
    doc.add_paragraph(
        "Nhóm dùng EMSCAD/Real or Fake Job Posting Prediction. File có 17.880 tin "
        "và 18 cột. Có 866 tin giả (4,84%) và 17.014 tin thật (95,16%)."
    )
    doc.add_paragraph(
        "Các trường văn bản chính gồm title, company_profile, description, "
        "requirements và benefits. Các trường bảng gồm location, salary_range, "
        "employment_type, industry, function, logo và câu hỏi sàng lọc."
    )
    doc.add_paragraph(
        "Hai trường thiếu nhiều nhất là salary_range (83,96%) và department "
        "(64,58%). Dữ liệu chủ yếu là tiếng Anh từ giai đoạn 2012-2014."
    )

    doc.add_heading("3. Tiền xử lý và đặc trưng", level=1)
    doc.add_paragraph(
        "HTML được bỏ; URL, email và số điện thoại được chuẩn hóa thành token. "
        "Các tin có mô tả hoặc hồ sơ công ty trùng nhau được gom vào nhóm để "
        "không xuất hiện ở cả train và validation/test."
    )
    doc.add_paragraph(
        "Văn bản dùng TF-IDF từ 1-2 gram. Đặc trưng thủ công gồm độ dài trường, "
        "tỷ lệ chữ hoa, số từ khóa, số tiền, email, điện thoại và URL. Đặc trưng "
        "bảng gồm cờ thiếu, số trường thiếu, thông tin lương, quốc gia và danh mục."
    )
    add_table(
        doc,
        ["Nhóm đặc trưng", "Ví dụ", "Cách dùng"],
        [
            ["Văn bản", "TF-IDF 1-2 gram", "TF-IDF chỉ fit trên train của fold"],
            ["Thủ công", "Từ khóa, độ dài, ký tự", "Chuẩn hóa trên train"],
            ["Bảng", "Logo, thiếu trường, ngành", "Chuẩn hóa và one-hot trên train"],
        ],
    )

    doc.add_heading("4. Mô hình và baseline", level=1)
    doc.add_paragraph(
        "Nhóm dùng luật thủ công và Complement Naive Bayes làm baseline. Ba mô hình "
        "so sánh gồm Logistic Regression, Linear SVM và Gradient Boosting."
    )
    doc.add_paragraph(
        "Linear SVM là mô hình cuối. Không gian đặc trưng là ma trận TF-IDF kết hợp "
        "đặc trưng thủ công và bảng. Tinh chỉnh C trên lưới {0,1; 0,3; 1; 3; 10} "
        "bằng validation theo nhóm."
    )

    doc.add_heading("5. Cách đánh giá", level=1)
    doc.add_paragraph(
        "Nhóm dùng validation 5-fold. Cách chia theo nhóm là cách chính vì các tin "
        "trùng không được để ở cả train và validation. Cách chia ngẫu nhiên được "
        "giữ để đối chiếu rò rỉ."
    )
    doc.add_paragraph(
        "Do chỉ 4,84% tin là giả, accuracy không được dùng làm chỉ số quyết định "
        "chính. Nhóm dùng PR-AUC và Recall ở mức Precision tối thiểu 0,80."
    )

    doc.add_heading("6. Kết quả validation và test", level=1)
    add_table(
        doc,
        ["Mô hình", "PR-AUC nhóm", "Recall nhóm", "PR-AUC ngẫu nhiên"],
        [
            ["Luật thủ công", "0,229", "0,082", "0,215"],
            ["Complement Naive Bayes", "0,465", "0,104", "0,707"],
            ["Logistic Regression C=10", "0,615", "0,460", "0,923"],
            ["Linear SVM C=3", "0,637", "0,511", "0,937"],
            ["Gradient Boosting", "0,543", "0,323", "0,856"],
            ["Kết hợp", "0,625", "0,499", "0,923"],
        ],
    )
    doc.add_paragraph(
        f"Tập test có {results['test_rows']} tin, trong đó "
        f"{results['test_fraudulent_rows']} tin giả."
    )
    doc.add_paragraph(
        f"Mô hình final đạt PR-AUC test {results['test_pr_auc']:.3f}, "
        f"Precision {results['test_precision']:.3%}, và Recall "
        f"{results['test_recall']:.3%}."
    )
    cm = results["confusion_matrix"]
    add_table(
        doc,
        ["TN", "FP", "FN", "TP"],
        [[cm["TN"], cm["FP"], cm["FN"], cm["TP"]]],
    )

    doc.add_heading("7. Hai ngưỡng và ba luồng xử lý", level=1)
    doc.add_paragraph(
        f"Ngưỡng duyệt tự động: {results['review_threshold']:.3f}. "
        f"Ngưỡng chặn: {results['threshold']:.3f}. Hai ngưỡng được chọn trên "
        "validation trainval, không điều chỉnh bằng test."
    )
    tiers = results["tier_counts_test"]
    add_table(
        doc,
        ["Luồng", "Điểm", "Số tin test"],
        [
            ["Duyệt tự động", "Dưới ngưỡng duyệt", tiers["duyet_tu_dong"]],
            ["Kiểm tra thủ công", "Giữa hai ngưỡng", tiers["kiem_tra_thu_cong"]],
            ["Chặn", "Từ ngưỡng chặn trở lên", tiers["chan"]],
        ],
    )

    doc.add_heading("8. Phân tích lỗi", level=1)
    doc.add_paragraph(
        f"Test có {cm['FN']} tin giả bị bỏ sót và {cm['FP']} tin thật bị cảnh báo "
        "nhầm. Danh sách 20 mẫu sai đầu tiên được lưu trong báo cáo tệp CSV."
    )
    doc.add_paragraph(
        "Khi phân tích, cần phân biệt dấu hiệu chung với tên công ty, địa danh và "
        "ngành đặc thù của dữ liệu. Mô hình có thể học sai cụm chiến dịch hoặc phạt "
        "doanh nghiệp nhỏ không có logo."
    )

    doc.add_heading("9. Demo", level=1)
    doc.add_paragraph(
        "Ứng dụng Streamlit cho phép nhập tiêu đề, mô tả, yêu cầu, quyền lợi và "
        "trường bảng. Ứng dụng trả về luồng duyệt tự động, kiểm tra thủ công hoặc "
        "chặn và liệt kê dấu hiệu thủ công quan sát được."
    )

    doc.add_heading("10. Giới hạn và hướng phát triển", level=1)
    for item in [
        "Dữ liệu chủ yếu là tin tiếng Anh 2012-2014; chưa có bằng chứng hoạt động tốt trên tin tiếng Việt.",
        "Dataset có thể chứa nhãn chưa phát hiện được.",
        "Mô hình có thể bám tên công ty, địa danh hoặc ngành.",
        "Mô hình chỉ hỗ trợ kiểm duyệt, không thay thế xác minh.",
        "Cần thu thập dữ liệu tiếng Việt và đánh giá công bằng theo ngành, quốc gia và quy mô công ty.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_heading("11. Phân công và khai báo AI", level=1)
    add_table(
        doc,
        ["Thành viên", "Phần phụ trách chính"],
        [
            ["Phạm Đức Trung Kiên", "EDA, làm sạch, gom nhóm trùng, đặc trưng thủ công/bảng, phân tích lỗi"],
            ["Vũ Minh Hiếu", "Mô hình, đánh giá hai cách chia, demo, tổng hợp kết quả"],
            ["Cả nhóm", "Thiết kế thí nghiệm, báo cáo, slide, review và giải thích mã"],
        ],
    )
    doc.add_paragraph(
        "Nhóm khai báo đã dùng AI hỗ trợ khởi tạo mã, biên tập báo cáo và kiểm tra "
        "kết quả. Nhóm chịu trách nhiệm hiểu và giải thích toàn bộ code, số liệu "
        "và lựa chọn thí nghiệm."
    )

    doc.add_heading("Tài liệu tham khảo", level=1)
    doc.add_paragraph(
        "Vidros, Kolias, Kambourakis và Akoglu (2017), Automatic Detection of Online "
        "Recruitment Frauds: Characteristics, Methods, and a Public Dataset."
    )
    doc.add_paragraph(
        "Bansal, S. (2017), Real / Fake Job Posting Prediction (EMSCAD), Kaggle."
    )

    output = ROOT / "reports" / "ML08_final_report.docx"
    doc.save(output)
    return output


def add_slide(prs, title, bullets):
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(248, 250, 252)
    title_shape = slide.shapes.title
    title_shape.text = title
    title_shape.text_frame.paragraphs[0].font.size = PPTXPt(24)
    title_shape.text_frame.paragraphs[0].font.bold = True
    body = slide.shapes.add_textbox(PPTXInches(0.7), PPTXInches(1.3), PPTXInches(8.6), PPTXInches(5.2))
    tf = body.text_frame
    tf.clear()
    for i, bullet in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = bullet
        p.level = 0
        p.font.size = PPTXPt(20)
        p.space_after = PPTXPt(12)
    return slide


def build_presentation(results):
    prs = Presentation()
    prs.slide_width = PPTXInches(13.333)
    prs.slide_height = PPTXInches(7.5)

    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(248, 250, 252)
    slide.shapes.title.text = "ML08 - Phát hiện tin tuyển dụng lừa đảo"
    slide.placeholders[1].text = "Báo cáo đồ án cuối môn\nNhóm 2 thành viên"

    add_slide(
        prs,
        "Bài toán và dữ liệu",
        [
            "Phân loại nhị phân: tin thật hoặc fraudulent.",
            "17.880 tin; 866 tin giả, chiếm 4,84%.",
            "Kết hợp văn bản và dữ liệu bảng.",
            "Tập tin chủ yếu bằng tiếng Anh giai đoạn 2012-2014.",
        ],
    )
    add_slide(
        prs,
        "Dữ liệu và rò rỉ",
        [
            "salary_range thiếu 83,96%; department thiếu 64,58%.",
            "Tin trùng mô tả và hồ sơ công ty được gom nhóm.",
            "Chia ngẫu nhiên để đối chiếu.",
            "Chia theo nhóm là cách chính để tránh rò rỉ.",
        ],
    )
    add_slide(
        prs,
        "Phương pháp",
        [
            "Làm sạch HTML, URL, email, số điện thoại.",
            "TF-IDF 1-2 gram, đặc trưng thủ công và bảng.",
            "Baseline: luật thủ công và Complement Naive Bayes.",
            "Logistic Regression, Linear SVM, Gradient Boosting.",
        ],
    )
    add_slide(
        prs,
        "Cách đánh giá",
        [
            "Validation 5-fold.",
            "PR-AUC là chỉ số chính.",
            "Recall được báo cáo tại Precision tối thiểu 0,80.",
            "Không dùng accuracy làm căn cứ vì dữ liệu lệch lớp.",
        ],
    )
    add_slide(
        prs,
        "Kết quả validation",
        [
            "SVM theo nhóm: PR-AUC 0,637; Recall 0,511.",
            "SVM chia ngẫu nhiên: PR-AUC 0,937.",
            "Sự chênh lệch cho thấy tin trùng làm điểm ngẫu nhiên đẹp giả.",
            "Mô hình cuối: Linear SVM C=3.",
        ],
    )
    add_slide(
        prs,
        "Kết quả test cuối",
        [
            f"Test: {results['test_rows']} tin; {results['test_fraudulent_rows']} tin giả.",
            f"PR-AUC: {results['test_pr_auc']:.3f}.",
            f"Precision: {results['test_precision']:.3%}; Recall: {results['test_recall']:.3%}.",
            f"TP={results['confusion_matrix']['TP']}, FP={results['confusion_matrix']['FP']}, "
            f"TN={results['confusion_matrix']['TN']}, FN={results['confusion_matrix']['FN']}.",
        ],
    )
    tiers = results["tier_counts_test"]
    add_slide(
        prs,
        "Ba luồng xử lý",
        [
            f"Duyệt tự động: {tiers['duyet_tu_dong']} tin.",
            f"Kiểm tra thủ công: {tiers['kiem_tra_thu_cong']} tin.",
            f"Chặn: {tiers['chan']} tin.",
            "Hai ngưỡng được chọn bằng validation trainval, không tune trên test.",
        ],
    )
    add_slide(
        prs,
        "Lỗi, giới hạn và công bằng",
        [
            "Mô hình vẫn bỏ sót 57 tin giả và cảnh báo nhầm 15 tin thật.",
            "Có thể bám tên công ty, địa danh hoặc ngành.",
            "Danh sách 20 tin giả/20 tin thật cần phân tích thủ công.",
            "Không thể thay thế xác minh; cần dữ liệu Việt Nam để kiểm tra.",
        ],
    )
    add_slide(
        prs,
        "Demo và kết luận",
        [
            "Demo nhập tin và trả ba luồng xử lý.",
            "Ứng dụng liệt kê dấu hiệu thủ công quan sát được.",
            "Mô hình final, code, notebook, demo và báo cáo đã được đóng gói.",
            "Hướng phát triển: dữ liệu Việt Nam, n-gram ký tự, stacking và đánh giá công bằng.",
        ],
    )

    output = ROOT / "reports" / "ML08_final_presentation.pptx"
    prs.save(output)
    return output


def main():
    results = read_results()
    report = build_report(results)
    presentation = build_presentation(results)
    print("Created:", report)
    print("Created:", presentation)


if __name__ == "__main__":
    main()
