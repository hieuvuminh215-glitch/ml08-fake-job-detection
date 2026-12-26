import json
import hashlib
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor as DocxRGBColor
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches as PPTXInches
from pptx.util import Pt as PPTXPt


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "reports" / "m4_test_results.json"


def read_results():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def read_analysis():
    path = ROOT / "reports" / "m4_analysis_results.json"
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path.name}. Run src/analyze_final_errors.py first."
        )
    return json.loads(path.read_text(encoding="utf-8"))


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def fmt_number(value, digits=3):
    return f"{value:.{digits}f}".replace(".", ",")


def fmt_percent(value, digits=2):
    return f"{value * 100:.{digits}f}%".replace(".", ",")


def fmt_signed_number(value, digits=3):
    return f"{value:+.{digits}f}".replace(".", ",")


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = str(header)
        cell.vertical_alignment = 1
        shading = OxmlElement("w:shd")
        shading.set(qn("w:fill"), "17324D")
        cell._tc.get_or_add_tcPr().append(shading)
        for run in cell.paragraphs[0].runs:
            run.font.bold = True
            run.font.color.rgb = DocxRGBColor(255, 255, 255)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
            cells[i].vertical_alignment = 1
    return table


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instruction, end])


def build_report(results, analysis):
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(1.8)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(2)
    section.right_margin = Cm(2)
    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.12
    for style_name, size in [("Heading 1", 16), ("Heading 2", 12)]:
        style = doc.styles[style_name]
        style.font.name = "Arial"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = DocxRGBColor(23, 50, 77)
    header = section.header.paragraphs[0]
    header.text = "ML08  |  PHÁT HIỆN TIN TUYỂN DỤNG LỪA ĐẢO"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in header.runs:
        run.font.name = "Arial"
        run.font.size = Pt(8)
        run.font.color.rgb = DocxRGBColor(90, 108, 124)
    add_page_number(section.footer.paragraphs[0])

    title = doc.add_heading("BÁO CÁO ĐỒ ÁN ML08", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.runs[0].font.name = "Arial"
    title.runs[0].font.color.rgb = DocxRGBColor(23, 50, 77)
    subtitle = doc.add_paragraph(
        "Phát hiện tin tuyển dụng lừa đảo từ văn bản và siêu dữ liệu"
    )
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.runs[0].font.size = Pt(16)
    subtitle.runs[0].font.bold = True

    doc.add_paragraph("")
    doc.add_paragraph("BÁO CÁO CUỐI MÔN HỌC MÁY", style="Subtitle").alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph("")
    doc.add_paragraph("Nhóm: ML08", style="Title").alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph("Thành viên", style="Heading 2").alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph("1. Phạm Đức Trung Kiên")
    doc.add_paragraph("2. Vũ Minh Hiếu")
    for paragraph in doc.paragraphs[-2:]:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph("Lớp 66TTNT  |  Giảng viên: Vũ Thị Hạnh").alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph(
        f"Ngày tạo báo cáo: {date.today().strftime('%d/%m/%Y')}"
    ).alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()

    doc.add_heading("Tóm tắt", level=1)
    doc.add_paragraph(
        "Nhóm xây dựng bộ lọc hỗ trợ ưu tiên kiểm tra tin tuyển dụng có dấu hiệu "
        "lừa đảo. Trên tập test được giữ riêng, Linear SVM đạt PR-AUC "
        f"{fmt_number(results['test_pr_auc'])}, Precision "
        f"{fmt_percent(results['test_precision'])} và Recall "
        f"{fmt_percent(results['test_recall'])}. Mô hình vẫn bỏ sót "
        f"{results['confusion_matrix']['FN']} tin giả, vì vậy không được xem là "
        "công cụ kết luận hoặc chặn tự động không cần người giám sát."
    )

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
    data_path = ROOT / "data" / "fake_job_postings.csv"
    if data_path.exists():
        doc.add_paragraph(f"SHA-256 của CSV: {sha256_file(data_path)}")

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
    doc.add_paragraph(
        "PR-AUC tóm tắt khả năng xếp tin giả cao hơn tin thật qua nhiều ngưỡng; "
        "nó không phải phần trăm dự đoán đúng. Precision là tỷ lệ tin giả trong "
        "các tin bị gắn cờ; Recall là tỷ lệ tin giả được tìm thấy."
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
        f"Mô hình final đạt PR-AUC test {fmt_number(results['test_pr_auc'])}, "
        f"Precision {fmt_percent(results['test_precision'])}, và Recall "
        f"{fmt_percent(results['test_recall'])}."
    )
    doc.add_paragraph(
        "PR-AUC test cao hơn trung bình validation theo nhóm (0,637 ± 0,113). "
        "Đây là một tập test đơn lẻ với 173 tin giả; chênh lệch có thể do độ khó "
        "của cách chia cụ thể. Không diễn giải nó là bằng chứng mô hình đã ổn định "
        "hơn trên mọi nhóm tin mới."
    )
    cm = results["confusion_matrix"]
    add_table(
        doc,
        ["TN", "FP", "FN", "TP"],
        [[cm["TN"], cm["FP"], cm["FN"], cm["TP"]]],
    )
    chart_path = ROOT / "notebooks" / "figs" / "m3_pr_auc_hai_cach_chia.png"
    if chart_path.exists():
        doc.add_picture(str(chart_path), width=Inches(6.2))
        caption = doc.add_paragraph(
            "Hình 1. PR-AUC validation: chia ngẫu nhiên so với chia theo nhóm."
        )
        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ablation_path = ROOT / "notebooks" / "figs" / "m3_ablation.png"
    if ablation_path.exists():
        doc.add_picture(str(ablation_path), width=Inches(6.2))
        caption = doc.add_paragraph(
            "Hình 2. Ablation đặc trưng bằng Logistic Regression C=1."
        )
        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph(
        "Trong ablation, chỉ TF-IDF đạt PR-AUC 0,618; TF-IDF cùng đặc trưng "
        "thủ công và bảng đạt 0,552. Điều này chỉ mô tả cấu hình được thử, không "
        "chứng minh mọi đặc trưng bảng đều vô ích."
    )

    doc.add_heading("7. Hai ngưỡng và ba luồng xử lý", level=1)
    doc.add_paragraph(
        f"Ngưỡng duyệt tự động: {fmt_number(results['review_threshold'])}. "
        f"Ngưỡng chặn: {fmt_number(results['threshold'])}. Hai ngưỡng được chọn trên "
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

    doc.add_heading("8. Phân tích lỗi và độ bền", level=1)
    doc.add_paragraph(
        f"Trong test có {analysis['false_negative_count']} tin giả bị bỏ sót "
        f"(false negative) và {analysis['false_positive_count']} tin thật bị "
        "cảnh báo nhầm (false positive). Nhóm rà soát 20 tin giả bị bỏ sót gần "
        "ngưỡng nhất và toàn bộ tin thật bị cảnh báo nhầm."
    )
    doc.add_paragraph(
        f"Trong 20 tin giả bị bỏ sót được xem, {analysis['false_negative_without_logo']} "
        f"không có logo, {analysis['false_negative_without_questions']} không có "
        f"câu hỏi sàng lọc, và {analysis['false_negative_missing_company_profile']} "
        "thiếu hồ sơ công ty. Các cụm như 'wire transfer', 'processing fee' và "
        "'urgent' hiếm hoặc không xuất hiện trong mẫu này; nhiều tin giả không "
        "dùng dấu hiệu lộ liễu."
    )
    doc.add_paragraph(
        f"Trong {analysis['false_positive_count']} tin thật bị cảnh báo nhầm, "
        f"{analysis['false_positive_missing_salary']} thiếu khoảng lương, "
        f"{analysis['false_positive_missing_department']} thiếu phòng ban, và "
        f"{analysis['false_positive_missing_company_profile']} thiếu hồ sơ công ty. "
        f"{analysis['most_repeated_false_positive_profile_count']} tin cùng lặp "
        "một mẫu hồ sơ công ty. Đây là mối liên hệ cần điều tra, không khẳng định "
        "nguyên nhân; trường bị thiếu không tự chứng minh là lừa đảo."
    )
    doc.add_paragraph(
        "Thử nghiệm làm mờ dấu hiệu dùng 10 tin giả thuộc 10 nhóm khác nhau. "
        "Sau khi thay các cụm rõ ràng bằng từ ngữ trung tính, điểm trung bình đổi "
        f"từ {fmt_number(analysis['camouflage_mean_score_before'])} sang "
        f"{fmt_number(analysis['camouflage_mean_score_after'])} "
        f"(thay đổi {fmt_signed_number(analysis['camouflage_mean_score_change'])}); "
        f"{analysis['camouflage_still_blocked']}/10 vẫn vượt ngưỡng chặn. "
        "Đây là phép thử mô phỏng trên test sau khi khóa mô hình, không dùng để "
        "chọn lại mô hình hoặc ngưỡng."
    )
    doc.add_paragraph(
        "Chi tiết mẫu: reports/m4_false_negatives.csv, "
        "reports/m4_false_positives.csv và reports/m4_camouflage_stress_test.csv."
    )

    doc.add_heading("9. Demo", level=1)
    doc.add_paragraph(
        "Ứng dụng Streamlit cho phép nhập tiêu đề, mô tả, yêu cầu, quyền lợi và "
        "trường bảng; hiển thị điểm SVM, ngưỡng và các cụm TF-IDF làm tăng/giảm "
        "điểm. Có thể tải CSV để tạo hàng đợi kiểm duyệt. Cụm được tô sáng chỉ là "
        "đóng góp tuyến tính của mô hình, không phải lời giải thích nhân quả."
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
    doc.add_paragraph(
        "Đề cương học phần ML08, Học phần Học máy, giảng viên Vũ Thị Hạnh, 2026."
    )

    output = ROOT / "reports" / "ML08_final_report.docx"
    doc.save(output)
    return output


NAVY = RGBColor(23, 50, 77)
TEAL = RGBColor(19, 145, 139)
CORAL = RGBColor(219, 87, 76)
INK = RGBColor(42, 55, 69)
MUTED = RGBColor(95, 111, 126)
PALE = RGBColor(245, 248, 251)
WHITE = RGBColor(255, 255, 255)


def add_text(slide, text, x, y, width, height, size=18, color=INK, bold=False):
    shape = slide.shapes.add_textbox(
        PPTXInches(x), PPTXInches(y), PPTXInches(width), PPTXInches(height)
    )
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = PPTXInches(0.02)
    frame.margin_right = PPTXInches(0.02)
    frame.margin_top = PPTXInches(0.02)
    frame.margin_bottom = PPTXInches(0.02)
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    paragraph.font.name = "Aptos"
    paragraph.font.size = PPTXPt(size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = color
    return shape


def add_panel(slide, x, y, width, height, fill=WHITE, line=RGBColor(225, 232, 238)):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        PPTXInches(x),
        PPTXInches(y),
        PPTXInches(width),
        PPTXInches(height),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line
    return shape


def add_kpi(slide, x, y, width, value, label, color=TEAL):
    add_panel(slide, x, y, width, 1.55)
    add_text(slide, value, x + 0.18, y + 0.20, width - 0.36, 0.60, 27, color, True)
    add_text(slide, label, x + 0.18, y + 0.92, width - 0.36, 0.42, 12, MUTED)


def add_bullet(slide, text, x, y, width, size=17, color=INK):
    dot = slide.shapes.add_shape(
        MSO_SHAPE.OVAL,
        PPTXInches(x),
        PPTXInches(y + 0.13),
        PPTXInches(0.12),
        PPTXInches(0.12),
    )
    dot.fill.solid()
    dot.fill.fore_color.rgb = TEAL
    dot.line.fill.background()
    add_text(slide, text, x + 0.25, y, width - 0.25, 0.62, size, color)


def add_base_slide(prs, title, subtitle, page):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PALE
    band = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        0,
        0,
        prs.slide_width,
        PPTXInches(0.12),
    )
    band.fill.solid()
    band.fill.fore_color.rgb = TEAL
    band.line.fill.background()
    add_text(slide, title, 0.65, 0.35, 12.0, 0.48, 25, NAVY, True)
    if subtitle:
        add_text(slide, subtitle, 0.67, 0.91, 12.0, 0.40, 12, MUTED)
    add_text(slide, "ML08  |  Nhóm 2 thành viên", 0.65, 7.12, 6.0, 0.20, 9, MUTED)
    add_text(slide, f"{page:02d} / 10", 11.8, 7.12, 0.85, 0.20, 9, MUTED)
    return slide


def build_presentation(results, analysis):
    prs = Presentation()
    prs.slide_width = PPTXInches(13.333)
    prs.slide_height = PPTXInches(7.5)
    prs.slide_width = int(PPTXInches(13.333))

    cover = prs.slides.add_slide(prs.slide_layouts[6])
    cover.background.fill.solid()
    cover.background.fill.fore_color.rgb = NAVY
    accent = cover.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, PPTXInches(0.20), prs.slide_height
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = TEAL
    accent.line.fill.background()
    add_text(cover, "ĐỒ ÁN HỌC MÁY  |  ML08", 0.9, 1.0, 10.5, 0.45, 15, TEAL, True)
    add_text(
        cover,
        "Phát hiện tin tuyển dụng\nlừa đảo",
        0.9,
        1.8,
        11.2,
        1.65,
        36,
        WHITE,
        True,
    )
    add_text(
        cover,
        "Kết hợp nội dung văn bản và thông tin có cấu trúc",
        0.93,
        3.75,
        10.6,
        0.55,
        18,
        RGBColor(218, 229, 238),
    )
    add_text(
        cover,
        "Phạm Đức Trung Kiên  •  Vũ Minh Hiếu\nLớp 66TTNT  |  Giảng viên: Vũ Thị Hạnh",
        0.93,
        5.95,
        10.5,
        0.70,
        13,
        RGBColor(218, 229, 238),
    )

    slide = add_base_slide(prs, "Bài toán và dữ liệu", "Nhóm đang giúp người kiểm duyệt ưu tiên tin cần xem.", 2)
    add_kpi(slide, 0.75, 1.65, 3.4, "17.880", "tin tuyển dụng trong EMSCAD")
    add_kpi(slide, 4.95, 1.65, 3.4, "866", "tin fraudulent (tin giả)", CORAL)
    add_kpi(slide, 9.15, 1.65, 3.4, "4,84%", "tỷ lệ tin giả")
    add_panel(slide, 0.75, 3.55, 11.8, 2.70)
    add_text(slide, "Mục tiêu", 1.05, 3.82, 2.0, 0.35, 17, NAVY, True)
    add_bullet(slide, "Đọc nội dung tin và các trường như logo, địa điểm, ngành.", 1.05, 4.35, 10.8)
    add_bullet(slide, "Trả về điểm nghi ngờ để ưu tiên xem xét, không kết luận pháp lý.", 1.05, 5.05, 10.8)
    add_text(slide, "Dữ liệu chủ yếu là tiếng Anh, giai đoạn 2012–2014.", 1.05, 5.75, 10.8, 0.35, 12, MUTED)

    slide = add_base_slide(prs, "Vì sao cách chia dữ liệu quan trọng?", "Tin giống nhau không nên nằm đồng thời ở phần học và phần kiểm tra.", 3)
    add_panel(slide, 0.75, 1.60, 5.65, 3.25)
    add_text(slide, "CHIA NGẪU NHIÊN", 1.05, 1.88, 4.9, 0.40, 17, CORAL, True)
    add_text(slide, "22,25%", 1.05, 2.50, 4.9, 0.70, 34, CORAL, True)
    add_text(slide, "tin validation có mô tả trùng nguyên văn tin train", 1.05, 3.35, 4.8, 0.65, 15)
    add_text(slide, "Có thể làm điểm số cao giả tạo.", 1.05, 4.25, 4.8, 0.35, 12, MUTED)
    add_panel(slide, 6.85, 1.60, 5.65, 3.25)
    add_text(slide, "CHIA THEO NHÓM", 7.15, 1.88, 4.9, 0.40, 17, TEAL, True)
    add_text(slide, "0%", 7.15, 2.50, 4.9, 0.70, 34, TEAL, True)
    add_text(slide, "nhóm trùng bị chia cắt giữa train và validation", 7.15, 3.35, 4.8, 0.65, 15)
    add_text(slide, "Đây là cách nhóm chọn làm kết quả chính.", 7.15, 4.25, 4.8, 0.35, 12, MUTED)
    add_text(slide, "4.607 nhóm sau khi gom tin trùng", 0.95, 5.45, 5.4, 0.42, 15, NAVY, True)
    add_text(slide, "3.078 mô tả trùng nguyên văn được ghi nhận trong đề cương", 6.85, 5.45, 5.8, 0.55, 13, MUTED)

    slide = add_base_slide(prs, "Quy trình của nhóm", "Từ dữ liệu thô đến công cụ hỗ trợ kiểm duyệt.", 4)
    process = [
        ("01", "Hiểu dữ liệu", "EDA, nhãn, dữ liệu thiếu"),
        ("02", "Làm sạch", "HTML, URL, email, tin trùng"),
        ("03", "Biểu diễn", "TF-IDF + đặc trưng bảng"),
        ("04", "So sánh", "Baseline và 3 mô hình"),
        ("05", "Ứng dụng", "Điểm rủi ro và hàng đợi"),
    ]
    for i, (number, heading, detail) in enumerate(process):
        x = 0.65 + i * 2.55
        add_panel(slide, x, 2.05, 2.25, 2.15)
        add_text(slide, number, x + 0.17, 2.25, 1.8, 0.48, 23, TEAL, True)
        add_text(slide, heading, x + 0.17, 2.88, 1.9, 0.35, 15, NAVY, True)
        add_text(slide, detail, x + 0.17, 3.35, 1.9, 0.60, 11, MUTED)
    add_panel(slide, 0.85, 4.75, 11.65, 1.35, fill=RGBColor(231, 242, 244))
    add_text(
        slide,
        "Baseline: luật thủ công, Complement Naive Bayes     |     "
        "Mô hình: Logistic Regression, Linear SVM, Gradient Boosting",
        1.15,
        5.12,
        11.05,
        0.56,
        14,
        NAVY,
        True,
    )

    slide = add_base_slide(prs, "Validation: điểm ngẫu nhiên cao hơn nhiều", "PR-AUC trung bình qua 5 folds; chia theo nhóm là kết quả đáng tin hơn.", 5)
    chart = ROOT / "notebooks" / "figs" / "m3_pr_auc_hai_cach_chia.png"
    if chart.exists():
        slide.shapes.add_picture(
            str(chart), PPTXInches(0.65), PPTXInches(1.45), width=PPTXInches(12.0)
        )
    add_text(
        slide,
        "SVM: 0,937 ngẫu nhiên so với 0,637 theo nhóm. Không diễn giải 0,937 là hiệu quả trên tin mới.",
        0.95,
        6.45,
        11.4,
        0.42,
        13,
        CORAL,
        True,
    )

    slide = add_base_slide(prs, "Thử bỏ/thêm nhóm đặc trưng", "Ablation dùng Logistic Regression C=1 trên validation theo nhóm.", 6)
    chart = ROOT / "notebooks" / "figs" / "m3_ablation.png"
    if chart.exists():
        slide.shapes.add_picture(
            str(chart), PPTXInches(0.65), PPTXInches(1.45), width=PPTXInches(9.2)
        )
    add_panel(slide, 10.05, 2.05, 2.55, 3.25)
    add_text(slide, "0,618", 10.35, 2.42, 2.0, 0.58, 27, TEAL, True)
    add_text(slide, "chỉ dùng văn bản", 10.35, 3.12, 2.0, 0.42, 12, MUTED)
    add_text(slide, "0,552", 10.35, 3.86, 2.0, 0.58, 27, CORAL, True)
    add_text(slide, "văn bản + thủ công + bảng", 10.35, 4.55, 2.05, 0.62, 12, MUTED)
    add_text(
        slide,
        "Trong cấu hình này, thêm đặc trưng chưa giúp LR tốt hơn; không kết luận chúng vô ích trong mọi mô hình.",
        0.95,
        6.45,
        11.4,
        0.42,
        12,
        MUTED,
    )

    slide = add_base_slide(prs, "Đánh giá cuối trên tập test", "Tập test gồm 3.576 tin; có 173 tin giả. Mô hình final: Linear SVM C=3.", 7)
    add_kpi(slide, 0.75, 1.60, 3.55, fmt_number(results["test_pr_auc"]), "PR-AUC — khả năng xếp tin giả cao")
    add_kpi(slide, 4.90, 1.60, 3.55, fmt_percent(results["test_precision"]), "Precision — tin cảnh báo nào là giả", CORAL)
    add_kpi(slide, 9.05, 1.60, 3.55, fmt_percent(results["test_recall"]), "Recall — số tin giả tìm thấy")
    cm = results["confusion_matrix"]
    for i, (value, label, color) in enumerate(
        [
            (cm["TP"], "Tin giả tìm đúng", TEAL),
            (cm["FN"], "Tin giả bỏ sót", CORAL),
            (cm["FP"], "Tin thật báo nhầm", CORAL),
            (cm["TN"], "Tin thật đoán đúng", TEAL),
        ]
    ):
        x = 0.75 + i * 3.15
        add_panel(slide, x, 3.75, 2.75, 1.35)
        add_text(slide, f"{value:,}", x + 0.18, 3.96, 2.4, 0.44, 23, color, True)
        add_text(slide, label, x + 0.18, 4.50, 2.4, 0.34, 11, MUTED)
    add_text(slide, "PR-AUC không phải phần trăm dự đoán đúng.", 0.95, 5.75, 10.8, 0.42, 14, NAVY, True)
    add_text(slide, "Test là một lần chia độc lập; kết quả cao hơn validation cần được diễn giải thận trọng.", 0.95, 6.28, 11.4, 0.42, 12, MUTED)

    tiers = results["tier_counts_test"]
    slide = add_base_slide(prs, "Ba luồng vận hành", "Hai ngưỡng được chọn từ validation, không chọn dựa trên test.", 8)
    cards = [
        ("DUYỆT TỰ ĐỘNG", tiers["duyet_tu_dong"], TEAL, "điểm thấp"),
        ("KIỂM TRA TAY", tiers["kiem_tra_thu_cong"], RGBColor(221, 160, 48), "điểm trung gian"),
        ("CHẶN", tiers["chan"], CORAL, "điểm cao"),
    ]
    for i, (label, count, color, detail) in enumerate(cards):
        x = 0.85 + i * 4.15
        add_panel(slide, x, 2.00, 3.55, 2.35)
        add_text(slide, label, x + 0.25, 2.27, 3.0, 0.40, 16, color, True)
        add_text(slide, f"{count:,}", x + 0.25, 2.92, 3.0, 0.65, 31, NAVY, True)
        add_text(slide, detail, x + 0.25, 3.76, 3.0, 0.35, 13, MUTED)
    add_text(
        slide,
        f"Ngưỡng kiểm tra: {fmt_number(results['review_threshold'])}     |     "
        f"Ngưỡng chặn: {fmt_number(results['threshold'])}",
        1.10,
        5.10,
        10.9,
        0.52,
        17,
        NAVY,
        True,
    )
    add_text(slide, "Duyệt tự động không đồng nghĩa với đảm bảo an toàn; cần quy trình giám sát.", 1.10, 5.85, 10.9, 0.42, 13, MUTED)

    slide = add_base_slide(prs, "Mô hình sai ở đâu? Thử nghiệm độ bền", "Phân tích sau khi đã khóa mô hình và ngưỡng.", 9)
    add_kpi(slide, 0.75, 1.62, 3.45, str(analysis["false_negative_count"]), "tin giả bị bỏ sót", CORAL)
    add_kpi(slide, 4.95, 1.62, 3.45, str(analysis["false_positive_count"]), "tin thật bị cảnh báo nhầm", CORAL)
    add_kpi(slide, 9.15, 1.62, 3.45, fmt_signed_number(analysis["camouflage_mean_score_change"]), "điểm TB sau khi làm mờ cụm từ")
    add_panel(slide, 0.85, 3.75, 11.65, 1.65)
    add_text(
        slide,
        f"10 tin giả thuộc 10 nhóm riêng: {analysis['camouflage_still_blocked']}/10 vẫn vượt ngưỡng sau khi thay cụm lộ liễu.",
        1.15,
        4.12,
        11.0,
        0.72,
        18,
        NAVY,
        True,
    )
    add_text(
        slide,
        "Đây là phép thử mô phỏng; không dùng để chọn lại mô hình. Tin thiếu logo/lương không tự động là giả.",
        1.00,
        5.85,
        11.3,
        0.52,
        13,
        MUTED,
    )

    slide = add_base_slide(prs, "Demo, giới hạn và kết luận", "Công cụ hỗ trợ người duyệt — không thay thế quyết định của con người.", 10)
    add_panel(slide, 0.75, 1.65, 5.75, 3.95)
    add_text(slide, "DEMO STREAMLIT", 1.05, 1.95, 4.8, 0.38, 17, TEAL, True)
    add_bullet(slide, "Nhập một tin hoặc tải CSV.", 1.05, 2.55, 4.95, 14)
    add_bullet(slide, "Xem điểm, cụm từ đóng góp và trường trống.", 1.05, 3.35, 4.95, 14)
    add_bullet(slide, "Tải hàng đợi kiểm duyệt đã sắp theo điểm.", 1.05, 4.15, 4.95, 14)
    add_text(slide, "README có lệnh chạy demo trong VS Code.", 1.05, 5.05, 4.95, 0.35, 12, MUTED)
    add_panel(slide, 6.85, 1.65, 5.75, 3.95)
    add_text(slide, "GIỚI HẠN", 7.15, 1.95, 4.8, 0.38, 17, CORAL, True)
    add_bullet(slide, "Dữ liệu tiếng Anh cũ; chưa chứng minh dùng tốt cho tiếng Việt.", 7.15, 2.55, 4.95, 14)
    add_bullet(slide, "Có thể học tên công ty, ngành, địa danh hoặc mẫu đăng lặp.", 7.15, 3.45, 4.95, 14)
    add_bullet(slide, "Cần con người kiểm tra, dữ liệu mới và đánh giá công bằng.", 7.15, 4.35, 4.95, 14)
    add_text(slide, "Kết luận: dùng để hỗ trợ ưu tiên kiểm tra, không tự kết luận lừa đảo.", 1.00, 6.15, 11.3, 0.48, 16, NAVY, True)

    output = ROOT / "reports" / "ML08_final_presentation.pptx"
    prs.save(output)
    return output


def main():
    results = read_results()
    analysis = read_analysis()
    report = build_report(results, analysis)
    presentation = build_presentation(results, analysis)
    print("Created:", report)
    print("Created:", presentation)


if __name__ == "__main__":
    main()
