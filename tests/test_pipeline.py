import pandas as pd

from src.ml08_pipeline import (
    clean_text,
    manual_features,
    normalize_postings,
    table_features,
)


def test_clean_text_removes_html_and_normalizes_spaces():
    value = "<p>Apply <b>NOW</b>   for work</p>"
    assert clean_text(value) == "apply now for work"


def test_manual_features_return_all_expected_columns():
    row = pd.DataFrame([{
        "title": "Work from home",
        "company_profile": "",
        "description": "$500 per week",
        "requirements": "",
        "benefits": "",
    }])
    features = manual_features(row)
    assert features.loc[0, "kw_work_from_home"] == 1
    assert features.loc[0, "n_money_amount"] == 1
    assert features.loc[0, "len_company_profile"] == 0


def test_table_features_keep_missing_flags():
    row = pd.DataFrame([{
        "location": "US, NY",
        "department": "",
        "salary_range": "500-1000",
        "company_profile": "",
        "description": "",
        "requirements": "",
        "benefits": "",
        "employment_type": "Full-time",
        "required_experience": "Entry level",
        "required_education": "High School",
        "industry": "Retail",
        "function": "Sales",
        "telecommuting": 1,
        "has_company_logo": 0,
        "has_questions": 1,
    }])
    numeric, categorical = table_features(row)
    assert numeric.loc[0, "miss_department"] == 1
    assert numeric.loc[0, "salary_valid"] == 1
    assert categorical.loc[0, "country"] == "US"


def test_normalize_postings_fills_columns_missing_from_user_csv():
    normalized = normalize_postings(pd.DataFrame([{"title": "Assistant"}]))
    assert normalized.loc[0, "title"] == "Assistant"
    assert normalized.loc[0, "company_profile"] == ""
    assert normalized.loc[0, "has_company_logo"] == 0
    _, categorical = table_features(pd.DataFrame([{"title": "Assistant"}]))
    assert categorical.loc[0, "employment_type"] == "(trống)"
