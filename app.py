import html
import re
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.ml08_pipeline import (
    TEXT_COLS,
    explain_text_contributions,
    normalize_postings,
    predict_scores,
)


@st.cache_resource
def load_artifact():
    import joblib

    model_path = ROOT / "reports" / "models" / "ml08_linear_svm.joblib"
    if not model_path.exists():
        raise FileNotFoundError(
            f"Không tìm thấy mô hình đã huấn luyện: {model_path}"
        )
    return joblib.load(model_path)


def decision_for_score(score, review_threshold, block_threshold):
    if score >= block_threshold:
        return "Chặn"
    if score >= review_threshold:
        return "Kiểm tra thủ công"
    return "Duyệt tự động"


def highlight_text(text, terms):
    escaped_text = html.escape(str(text))
    escaped_terms = [html.escape(term) for term in terms if term]
    if not escaped_terms:
        return escaped_text
    pattern = re.compile(
        "|".join(re.escape(term) for term in sorted(escaped_terms, key=len, reverse=True)),
        flags=re.IGNORECASE,
    )
    return pattern.sub(lambda match: f"<mark>{match.group(0)}</mark>", escaped_text)


def score_frame(frame, artifact):
    postings = normalize_postings(frame)
    scores = predict_scores(postings, artifact)
    review_threshold = float(artifact["review_threshold"])
    block_threshold = float(artifact["block_threshold"])
    result = frame.copy()
    result["diem_rui_ro"] = scores
    result["luong_xu_ly"] = [
        decision_for_score(score, review_threshold, block_threshold)
        for score in scores
    ]
    return result


st.set_page_config(page_title="ML08 | Kiểm tra tin tuyển dụng", layout="wide")
st.title("Công cụ hỗ trợ kiểm duyệt tin tuyển dụng")
st.caption(
    "Mô hình Linear SVM xếp hạng mức độ đáng ngờ. Kết quả hỗ trợ kiểm tra, "
    "không thay thế xác minh của con người."
)

artifact = load_artifact()
review_threshold = float(artifact["review_threshold"])
block_threshold = float(artifact["block_threshold"])
st.info(
    f"Ngưỡng kiểm tra thủ công: {review_threshold:.3f} · "
    f"Ngưỡng chặn: {block_threshold:.3f}"
)

single_tab, queue_tab = st.tabs(["Kiểm tra một tin", "Kiểm tra danh sách CSV"])

with single_tab:
    text_column, metadata_column = st.columns([1.6, 1])
    with text_column:
        title = st.text_input("Chức danh")
        company_profile = st.text_area("Hồ sơ công ty")
        description = st.text_area("Mô tả công việc")
        requirements = st.text_area("Yêu cầu ứng viên")
        benefits = st.text_area("Quyền lợi")

    with metadata_column:
        location = st.text_input("Địa điểm")
        department = st.text_input("Phòng ban")
        salary_range = st.text_input("Khoảng lương", placeholder="Ví dụ: 500-1000")
        employment_type = st.selectbox(
            "Loại việc làm",
            ["", "Full-time", "Part-time", "Contract", "Temporary", "Other"],
        )
        required_experience = st.selectbox(
            "Kinh nghiệm",
            [
                "",
                "Entry level",
                "Mid-Senior level",
                "Associate",
                "Director",
                "Executive",
                "Internship",
                "Not Applicable",
            ],
        )
        required_education = st.selectbox(
            "Trình độ",
            [
                "",
                "High School or equivalent",
                "Bachelor's Degree",
                "Master's Degree",
                "Some College Coursework Completed",
                "Unspecified",
                "Certification",
                "Vocational",
            ],
        )
        industry = st.text_input("Ngành")
        function = st.text_input("Chức năng công việc")
        has_company_logo = st.selectbox("Có logo công ty?", [1, 0], format_func=lambda value: "Có" if value else "Không")
        has_questions = st.selectbox("Có câu hỏi sàng lọc?", [1, 0], format_func=lambda value: "Có" if value else "Không")
        telecommuting = st.selectbox("Cho làm việc từ xa?", [0, 1], format_func=lambda value: "Có" if value else "Không")

    if st.button("Đánh giá tin", type="primary"):
        posting = pd.DataFrame(
            [
                {
                    "title": title,
                    "company_profile": company_profile,
                    "description": description,
                    "requirements": requirements,
                    "benefits": benefits,
                    "location": location,
                    "department": department,
                    "salary_range": salary_range,
                    "employment_type": employment_type,
                    "required_experience": required_experience,
                    "required_education": required_education,
                    "industry": industry,
                    "function": function,
                    "telecommuting": telecommuting,
                    "has_company_logo": has_company_logo,
                    "has_questions": has_questions,
                }
            ]
        )
        score = float(predict_scores(posting, artifact)[0])
        decision = decision_for_score(score, review_threshold, block_threshold)
        st.metric("Điểm SVM (không phải xác suất)", f"{score:.3f}")
        if decision == "Chặn":
            st.error("Luồng 3 — Chặn theo ngưỡng rủi ro cao; cần người có thẩm quyền xác minh.")
        elif decision == "Kiểm tra thủ công":
            st.warning("Luồng 2 — Chuyển người kiểm duyệt xem xét.")
        else:
            st.success("Luồng 1 — Điểm dưới ngưỡng; vẫn không bảo đảm tin là an toàn.")

        explanation = explain_text_contributions(posting, artifact, top_n=8)[0]
        positive_terms = [term for term, _ in explanation["positive"]]
        negative_terms = [term for term, _ in explanation["negative"]]
        st.subheader("Các cụm từ tác động đến điểm văn bản")
        st.caption(
            "Đây là đóng góp tuyến tính của đặc trưng TF-IDF, không phải bằng chứng "
            "tự nó xác nhận lừa đảo."
        )
        contribution_column, counter_column = st.columns(2)
        with contribution_column:
            st.write("Làm điểm tăng trong tin này")
            st.write(", ".join(positive_terms) if positive_terms else "Không có cụm nổi bật.")
        with counter_column:
            st.write("Làm điểm giảm trong tin này")
            st.write(", ".join(negative_terms) if negative_terms else "Không có cụm nổi bật.")

        if positive_terms:
            st.subheader("Văn bản có tô sáng cụm làm tăng điểm")
            for column in TEXT_COLS:
                value = posting.iloc[0][column]
                if value:
                    st.markdown(
                        f"**{column}**  \n{highlight_text(value, positive_terms)}",
                        unsafe_allow_html=True,
                    )

        missing_fields = [
            column
            for column in [
                "company_profile",
                "department",
                "salary_range",
                "industry",
                "function",
            ]
            if not str(posting.iloc[0][column]).strip()
        ]
        st.subheader("Trường đang để trống")
        if missing_fields:
            st.write(", ".join(missing_fields))
            st.caption("Trường trống là thông tin cần xem xét, không tự chứng minh tin giả.")
        else:
            st.write("Không có trường nào trong danh sách kiểm tra đang để trống.")

with queue_tab:
    st.write(
        "Tải CSV có các cột của dataset EMSCAD. Cột chưa có sẽ được xem là trống; "
        "các cột cờ nhị phân mặc định bằng 0."
    )
    uploaded_file = st.file_uploader("Chọn tệp CSV", type=["csv"])
    if uploaded_file is not None:
        try:
            uploaded = pd.read_csv(uploaded_file)
        except (UnicodeDecodeError, pd.errors.ParserError) as error:
            st.error(f"Không đọc được CSV: {error}")
        else:
            st.write(f"Đã tải {len(uploaded):,} dòng.")
            missing_columns = [
                column
                for column in TEXT_COLS
                + [
                    "location",
                    "department",
                    "salary_range",
                    "employment_type",
                    "required_experience",
                    "required_education",
                    "industry",
                    "function",
                    "telecommuting",
                    "has_company_logo",
                    "has_questions",
                ]
                if column not in uploaded.columns
            ]
            if missing_columns:
                st.warning(
                    "Các cột thiếu sẽ được điền mặc định: "
                    + ", ".join(missing_columns)
                )
            if st.button("Chấm điểm danh sách"):
                scored = score_frame(uploaded, artifact).sort_values(
                    "diem_rui_ro", ascending=False
                )
                show_columns = [
                    column
                    for column in [
                        "job_id",
                        "title",
                        "location",
                        "diem_rui_ro",
                        "luong_xu_ly",
                    ]
                    if column in scored.columns
                ]
                st.dataframe(scored[show_columns], use_container_width=True)
                st.download_button(
                    "Tải danh sách đã chấm điểm",
                    data=scored.to_csv(index=False).encode("utf-8-sig"),
                    file_name="ml08_job_review_queue.csv",
                    mime="text/csv",
                )
