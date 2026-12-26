import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.ml08_pipeline import predict_scores


@st.cache_resource
def load_artifact():
    import joblib

    return joblib.load(ROOT / "reports" / "models" / "ml08_linear_svm.joblib")


st.set_page_config(page_title="ML08 - Cảnh báo tin tuyển dụng", layout="wide")
st.title("Công cụ phát hiện tin tuyển dụng đáng ngờ")
st.caption("Mô hình hỗ trợ người kiểm duyệt. Không thay thế việc xác minh.")

artifact = load_artifact()

left, right = st.columns([2, 1])
with left:
    title = st.text_input("Chức danh")
    company_profile = st.text_area("Hồ sơ công ty")
    description = st.text_area("Mô tả công việc")
    requirements = st.text_area("Yêu cầu")
    benefits = st.text_area("Quyền lợi")

with right:
    location = st.text_input("Địa điểm")
    department = st.text_input("Phòng ban")
    salary_range = st.text_input("Khoảng lương", placeholder="Ví dụ: 500-1000")
    employment_type = st.selectbox(
        "Loại việc làm",
        ["(trống)", "Full-time", "Part-time", "Contract", "Temporary", "Other"],
    )
    required_experience = st.selectbox(
        "Kinh nghiệm",
        ["(trống)", "Entry level", "Mid-Senior level", "Associate", "Director", "Executive", "Internship", "Not Applicable"],
    )
    required_education = st.selectbox(
        "Trình độ",
        ["(trống)", "High School or equivalent", "Bachelor's Degree", "Master's Degree", "Some College Coursework Completed", "Unspecified", "Certification", "Vocational"],
    )
    industry = st.text_input("Ngành")
    function = st.text_input("Chức năng")
    has_company_logo = st.selectbox("Có logo công ty?", [1, 0])
    has_questions = st.selectbox("Có câu hỏi sàng lọc?", [1, 0])
    telecommuting = st.selectbox("Cho làm việc từ xa?", [0, 1])

if st.button("Chấm mức rủi ro", type="primary"):
    posting = pd.DataFrame(
        [{
            "title": title,
            "company_profile": company_profile,
            "description": description,
            "requirements": requirements,
            "benefits": benefits,
            "location": location,
            "department": department,
            "salary_range": salary_range,
            "employment_type": employment_type if employment_type != "(trống)" else "",
            "required_experience": required_experience if required_experience != "(trống)" else "",
            "required_education": required_education if required_education != "(trống)" else "",
            "industry": industry,
            "function": function,
            "telecommuting": telecommuting,
            "has_company_logo": has_company_logo,
            "has_questions": has_questions,
        }]
    )
    score = float(predict_scores(posting, artifact)[0])
    review_threshold = float(artifact.get("review_threshold", artifact.get("threshold", 0.0)))
    block_threshold = float(artifact.get("block_threshold", artifact.get("threshold", 0.0)))
    st.metric("Điểm SVM (càng cao càng đáng ngờ)", f"{score:.3f}")
    st.caption(
        f"Ngưỡng duyệt: {review_threshold:.3f} | Ngưỡng chặn: {block_threshold:.3f}"
    )
    if score >= block_threshold:
        st.error("Luồng 3 - Chặn: tin đạt ngưỡng rủi ro cao.")
    elif score >= review_threshold:
        st.warning("Luồng 2 - Kiểm tra thủ công: tin cần người kiểm duyệt xem.")
    else:
        st.success("Luồng 1 - Duyệt tự động: mô hình chưa đánh dấu rủi ro cao.")

    evidence = []
    all_text = " ".join([title, company_profile, description, requirements, benefits]).lower()
    if has_company_logo == 0:
        evidence.append("Không có logo công ty")
    if not company_profile.strip():
        evidence.append("Thiếu hồ sơ công ty")
    if has_questions == 0:
        evidence.append("Không có câu hỏi sàng lọc")
    for phrase in ["work from home", "earn", "money", "wire transfer", "processing fee", "urgent"]:
        if phrase in all_text:
            evidence.append(f"Từ/cụm xuất hiện: {phrase}")

    st.subheader("Dấu hiệu quan sát được")
    if evidence:
        for item in evidence:
            st.write(f"- {item}")
    else:
        st.write("Không thấy dấu hiệu thủ công nổi bật.")
