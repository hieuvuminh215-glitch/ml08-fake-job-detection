import html
import re

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import LinearSVC


TEXT_COLS = ["title", "company_profile", "description", "requirements", "benefits"]
MISS_FIELDS = [
    "location",
    "department",
    "salary_range",
    "company_profile",
    "description",
    "requirements",
    "benefits",
    "employment_type",
    "required_experience",
    "required_education",
    "industry",
    "function",
]
CAT_COLS = [
    "country",
    "employment_type",
    "required_experience",
    "required_education",
    "industry",
    "function",
]
TEXT_DEFAULTS = {
    "title": "",
    "company_profile": "",
    "description": "",
    "requirements": "",
    "benefits": "",
    "location": "",
    "department": "",
    "salary_range": "",
    "employment_type": "",
    "required_experience": "",
    "required_education": "",
    "industry": "",
    "function": "",
}
BINARY_DEFAULTS = {
    "telecommuting": 0,
    "has_company_logo": 0,
    "has_questions": 0,
}

_TAG = re.compile(r"<[^>]+>")
_SPACE = re.compile(r"\s+")


def clean_text(value):
    if not isinstance(value, str):
        return ""
    value = html.unescape(_TAG.sub(" ", value))
    value = re.sub(r"#URL_\w+#|https?://\S+|www\.\S+", " urltoken ", value)
    value = re.sub(
        r"#EMAIL_\w+#|\b[\w.+-]+@[\w-]+\.[\w.-]+\b",
        " emailtoken ",
        value,
    )
    value = re.sub(r"#PHONE_\w+#", " phonetoken ", value)
    return _SPACE.sub(" ", value).strip().lower()


def normalize_postings(df):
    normalized = df.copy()
    for column, default in TEXT_DEFAULTS.items():
        if column not in normalized:
            normalized[column] = default
        normalized[column] = normalized[column].fillna(default).astype(str)
    for column, default in BINARY_DEFAULTS.items():
        if column not in normalized:
            normalized[column] = default
        normalized[column] = pd.to_numeric(normalized[column], errors="coerce").fillna(default).astype(int)
    return normalized


def combined_text(df):
    normalized = normalize_postings(df)
    return normalized[TEXT_COLS].agg(" ".join, axis=1).map(clean_text)


def manual_features(df):
    raw = normalize_postings(df)[TEXT_COLS]

    def strip_text(value):
        value = html.unescape(_TAG.sub(" ", value))
        value = re.sub(r"#URL_\w+#|https?://\S+", " urltoken ", value)
        value = re.sub(r"#EMAIL_\w+#|\b[\w.+-]+@[\w-]+\.[\w.-]+\b", " emailtoken ", value)
        value = re.sub(r"#PHONE_\w+#", " phonetoken ", value)
        return _SPACE.sub(" ", value).strip()

    stripped = raw.apply(lambda column: column.map(strip_text))
    all_text = stripped.agg(" ".join, axis=1)
    features = pd.DataFrame(index=df.index)

    def ratio_upper(value):
        letters = sum(character.isalpha() for character in value)
        return sum(character.isupper() for character in value) / letters if letters else 0.0

    features["upper_ratio_desc"] = stripped["description"].map(ratio_upper)
    features["upper_ratio_title"] = stripped["title"].map(ratio_upper)
    features["n_exclaim"] = all_text.str.count("!")
    features["n_money_amount"] = all_text.str.count(r"\$\s?\d")
    features["kw_work_from_home"] = all_text.str.contains(
        r"(?i)work from home|home[- ]based|from home|work at home", regex=True
    ).astype(int)
    features["kw_urgent"] = all_text.str.contains(
        r"(?i)\burgent|immediately|asap|apply now|limited (?:positions|spots)",
        regex=True,
    ).astype(int)
    features["kw_easy_money"] = all_text.str.contains(
        r"(?i)no experience|no skills|earn up to|per (?:day|week)|daily|weekly pay|get paid|easy",
        regex=True,
    ).astype(int)
    features["kw_payment_transfer"] = all_text.str.contains(
        r"(?i)western union|wire transfer|money order|bank account|processing fee|registration fee|deposit",
        regex=True,
    ).astype(int)
    features["n_emailtoken"] = raw.agg(" ".join, axis=1).str.count(r"#EMAIL_\w+#")
    features["n_phonetoken"] = raw.agg(" ".join, axis=1).str.count(r"#PHONE_\w+#")
    features["n_urltoken"] = raw.agg(" ".join, axis=1).str.count(r"#URL_\w+#")
    features["contact_in_desc"] = raw["description"].str.contains(
        r"#EMAIL_\w+#|#PHONE_\w+#", regex=True
    ).astype(int)
    for column in TEXT_COLS:
        features[f"len_{column}"] = np.log1p(stripped[column].str.split().str.len())
    return features


def empty_series(series):
    return (series.isna() | (series.astype(str).str.strip() == "")).astype(int)


def table_features(df):
    df = normalize_postings(df)
    numeric = pd.DataFrame(index=df.index)
    for column in MISS_FIELDS:
        numeric[f"miss_{column}"] = empty_series(df[column])
    numeric["n_empty"] = numeric[[f"miss_{column}" for column in MISS_FIELDS]].sum(axis=1)
    salary = df["salary_range"].astype(str).str.extract(r"^(\d+)-(\d+)$").astype(float)
    numeric["salary_valid"] = salary[0].notna().astype(int)
    numeric["salary_min_log"] = np.log1p(salary[0].fillna(0))
    numeric["salary_max_log"] = np.log1p(salary[1].fillna(0))
    for column in ["telecommuting", "has_company_logo", "has_questions"]:
        numeric[column] = df[column].fillna(0).astype(int)

    categorical = pd.DataFrame(index=df.index)
    categorical["country"] = df["location"].fillna("").str.split(",").str[0].str.strip()
    categorical["country"] = categorical["country"].replace("", "(trống)").fillna("(trống)")
    for column in ["employment_type", "required_experience", "required_education", "industry", "function"]:
        categorical[column] = (
            df[column].replace("", np.nan).fillna("(trống)").astype(str)
        )
    return numeric, categorical


def fit_feature_artifact(df, train_idx):
    df = normalize_postings(df)
    text = combined_text(df)

    tfidf = TfidfVectorizer(
        ngram_range=(1, 2),
        min_df=3,
        max_features=60000,
        sublinear_tf=True,
        stop_words="english",
        dtype=np.float32,
    )
    tfidf.fit(text.iloc[train_idx])

    manual = manual_features(df)
    manual_scaler = StandardScaler().fit(manual.iloc[train_idx])

    numeric, categorical = table_features(df)
    numeric_scaler = StandardScaler().fit(numeric.iloc[train_idx])
    encoders = {}
    for column in CAT_COLS:
        encoder = OneHotEncoder(
            min_frequency=30,
            handle_unknown="infrequent_if_exist",
            sparse_output=True,
        )
        encoder.fit(categorical.iloc[train_idx][[column]])
        encoders[column] = encoder

    return {
        "tfidf": tfidf,
        "manual_scaler": manual_scaler,
        "manual_columns": manual.columns.tolist(),
        "numeric_scaler": numeric_scaler,
        "numeric_columns": numeric.columns.tolist(),
        "encoders": encoders,
        "text": text,
        "manual": manual,
        "numeric": numeric,
        "categorical": categorical,
    }


def transform_features(df, artifact):
    df = normalize_postings(df)
    text_matrix = artifact["tfidf"].transform(combined_text(df))

    manual_matrix = artifact["manual_scaler"].transform(manual_features(df))
    manual_matrix = csr_matrix(manual_matrix.astype(np.float32))

    numeric, categorical = table_features(df)
    numeric_matrix = artifact["numeric_scaler"].transform(numeric)
    numeric_matrix = csr_matrix(numeric_matrix.astype(np.float32))

    categorical_matrices = [
        artifact["encoders"][column].transform(categorical[[column]])
        for column in CAT_COLS
    ]
    table_matrix = hstack([numeric_matrix] + categorical_matrices).tocsr()
    return hstack([text_matrix, manual_matrix, table_matrix]).tocsr()


def train_svm(df, train_idx):
    artifact = fit_feature_artifact(df, train_idx)
    features = transform_features(df.iloc[train_idx], artifact)
    model = LinearSVC(
        C=3.0,
        class_weight="balanced",
        random_state=42,
        max_iter=100000,
        tol=1e-3,
    )
    model.fit(features, df.iloc[train_idx]["fraudulent"].values)
    artifact["model"] = model
    artifact["model_name"] = "LinearSVM_C3"
    return artifact


def predict_scores(df, artifact):
    features = transform_features(df, artifact)
    return artifact["model"].decision_function(features)


def explain_text_contributions(df, artifact, top_n=8):
    normalized = normalize_postings(df)
    vectorizer = artifact["tfidf"]
    text_matrix = vectorizer.transform(combined_text(normalized))
    coefficients = artifact["model"].coef_[0][: text_matrix.shape[1]]
    feature_names = vectorizer.get_feature_names_out()
    explanations = []

    for row_index in range(text_matrix.shape[0]):
        contribution = text_matrix[row_index].multiply(coefficients).tocoo()
        positive_order = np.argsort(contribution.data)[::-1]
        negative_order = np.argsort(contribution.data)
        positive = [
            (str(feature_names[contribution.col[index]]), float(contribution.data[index]))
            for index in positive_order[:top_n]
            if contribution.data[index] > 0
        ]
        negative = [
            (str(feature_names[contribution.col[index]]), float(contribution.data[index]))
            for index in negative_order[:top_n]
            if contribution.data[index] < 0
        ]
        explanations.append({"positive": positive, "negative": negative})

    return explanations
