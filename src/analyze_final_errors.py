import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
TEXT_COLS = ["title", "company_profile", "description", "requirements", "benefits"]
CAMOUFLAGE_REPLACEMENTS = [
    (r"\bwork from home\b", "remote work option"),
    (r"\bwork at home\b", "remote work option"),
    (r"\bhome[- ]based\b", "remote work option"),
    (r"\bno experience(?: required)?\b", "relevant experience"),
    (r"\bearn up to\b", "compensation up to"),
    (r"\bwire transfer\b", "payment method"),
    (r"\bwestern union\b", "payment method"),
    (r"\bmoney order\b", "payment method"),
    (r"\bprocessing fee\b", "administrative process"),
    (r"\bregistration fee\b", "administrative process"),
    (r"\bapply now\b", "submit an application"),
    (r"\burgent\b|\bimmediately\b|\basap\b", "soon"),
]


def mask_obvious_phrases(text):
    import re

    altered = str(text)
    changed = []
    for pattern, replacement in CAMOUFLAGE_REPLACEMENTS:
        altered, count = re.subn(pattern, replacement, altered, flags=re.IGNORECASE)
        if count:
            changed.append(pattern)
    return altered, changed


def main():
    data_path = ROOT / "data" / "fake_job_postings.csv"
    split_path = ROOT / "reports" / "moc3_split.npz"
    model_path = ROOT / "reports" / "models" / "ml08_linear_svm.joblib"
    results_path = ROOT / "reports" / "m4_test_results.json"
    if not data_path.exists():
        raise FileNotFoundError(f"Missing dataset: {data_path}")
    for path in [split_path, model_path, results_path]:
        if not path.exists():
            raise FileNotFoundError(f"Missing required final artifact: {path}")

    from src.ml08_pipeline import predict_scores

    df = pd.read_csv(data_path)
    split = np.load(split_path)
    test = df.iloc[split["test_idx"]].copy()
    labels = test["fraudulent"].to_numpy()
    artifact = joblib.load(model_path)
    scores = predict_scores(test, artifact)
    threshold = float(artifact["block_threshold"])
    predictions = scores >= threshold

    false_negatives = test.loc[(labels == 1) & ~predictions].copy()
    false_positives = test.loc[(labels == 0) & predictions].copy()
    false_negatives["risk_score"] = scores[(labels == 1) & ~predictions]
    false_positives["risk_score"] = scores[(labels == 0) & predictions]
    false_negatives = false_negatives.sort_values("risk_score", ascending=False).head(20)
    false_positives = false_positives.sort_values("risk_score", ascending=True).head(20)
    false_negatives.to_csv(ROOT / "reports" / "m4_false_negatives.csv", index=False)
    false_positives.to_csv(ROOT / "reports" / "m4_false_positives.csv", index=False)

    fn_text = false_negatives[TEXT_COLS].fillna("").agg(" ".join, axis=1).str.lower()
    fp_text = false_positives[TEXT_COLS].fillna("").agg(" ".join, axis=1).str.lower()
    cues = ["work from home", "no experience", "earn up to", "wire transfer", "processing fee", "urgent"]
    fn_no_logo = int((false_negatives["has_company_logo"] == 0).sum())
    fn_no_questions = int((false_negatives["has_questions"] == 0).sum())
    fn_missing_profile = int(false_negatives["company_profile"].fillna("").str.strip().eq("").sum())
    fp_missing_salary = int(false_positives["salary_range"].fillna("").str.strip().eq("").sum())
    fp_missing_department = int(false_positives["department"].fillna("").str.strip().eq("").sum())
    fp_missing_profile = int(false_positives["company_profile"].fillna("").str.strip().eq("").sum())
    fp_profile_top = int(
        false_positives["company_profile"].fillna("").replace("", np.nan).value_counts().head(1).max()
    ) if false_positives["company_profile"].fillna("").str.strip().ne("").any() else 0

    fraud = test.loc[labels == 1].copy()
    fraud_text = fraud[TEXT_COLS].fillna("").agg(" ".join, axis=1).str.lower()
    cue_counts = sum(fraud_text.str.contains(cue, regex=False).astype(int) for cue in cues)
    candidates = fraud.loc[cue_counts.to_numpy() > 0].copy()
    candidate_cues = cue_counts.loc[cue_counts > 0]
    candidates["cue_count"] = candidate_cues.values
    candidates["original_score"] = predict_scores(candidates, artifact)
    group_ids = split["groups"][candidates.index.to_numpy()]
    candidates["group_id"] = group_ids
    candidates = candidates.sort_values(
        ["cue_count", "original_score"], ascending=[False, False]
    ).drop_duplicates("group_id").head(10)
    if len(candidates) < 10:
        raise RuntimeError(
            f"Only {len(candidates)} distinct test fraud groups contain removable cues; "
            "the ten-post stress test cannot be completed."
        )

    altered_posts = candidates.copy()
    changed_counts = []
    changed_names = []
    for idx in altered_posts.index:
        all_changed = []
        count = 0
        for column in TEXT_COLS:
            altered_posts.loc[idx, column], changed = mask_obvious_phrases(
                altered_posts.loc[idx, column]
            )
            all_changed.extend(changed)
            count += len(changed)
        changed_counts.append(count)
        changed_names.append("; ".join(sorted(set(all_changed))))

    altered_scores = predict_scores(altered_posts, artifact)
    original_scores = candidates["original_score"].to_numpy()
    counterfactual = pd.DataFrame(
        {
            "job_id": candidates["job_id"].to_numpy(),
            "title": candidates["title"].to_numpy(),
            "group_id": candidates["group_id"].to_numpy(),
            "cue_count": candidates["cue_count"].to_numpy(),
            "changed_patterns": changed_names,
            "changed_pattern_count": changed_counts,
            "score_before": original_scores,
            "score_after": altered_scores,
            "score_change": altered_scores - original_scores,
            "decision_before": [
                "chặn" if value >= threshold else "không chặn"
                for value in original_scores
            ],
            "decision_after": [
                "chặn" if value >= threshold else "không chặn"
                for value in altered_scores
            ],
        }
    )
    counterfactual.to_csv(
        ROOT / "reports" / "m4_camouflage_stress_test.csv", index=False
    )

    results = json.loads(results_path.read_text(encoding="utf-8"))
    actual_cm = {
        "TP": int(((labels == 1) & predictions).sum()),
        "FP": int(((labels == 0) & predictions).sum()),
        "TN": int(((labels == 0) & ~predictions).sum()),
        "FN": int(((labels == 1) & ~predictions).sum()),
    }
    if actual_cm != results["confusion_matrix"]:
        raise ValueError(
            "Saved model predictions do not match m4_test_results.json. "
            "Re-run src/train_final.py before generating error analysis."
        )
    if not np.isclose(threshold, results["threshold"]):
        raise ValueError("Saved model threshold does not match final test results.")
    analysis_summary = {
        "false_negative_count": int(((labels == 1) & ~predictions).sum()),
        "false_positive_count": int(((labels == 0) & predictions).sum()),
        "reviewed_false_negative_count": int(len(false_negatives)),
        "reviewed_false_positive_count": int(len(false_positives)),
        "false_negative_without_logo": fn_no_logo,
        "false_negative_without_questions": fn_no_questions,
        "false_negative_missing_company_profile": fn_missing_profile,
        "false_positive_missing_salary": fp_missing_salary,
        "false_positive_missing_department": fp_missing_department,
        "false_positive_missing_company_profile": fp_missing_profile,
        "most_repeated_false_positive_profile_count": fp_profile_top,
        "camouflage_unique_groups": int(counterfactual["group_id"].nunique()),
        "camouflage_mean_score_before": float(counterfactual["score_before"].mean()),
        "camouflage_mean_score_after": float(counterfactual["score_after"].mean()),
        "camouflage_mean_score_change": float(counterfactual["score_change"].mean()),
        "camouflage_still_blocked": int(
            (counterfactual["score_after"] >= threshold).sum()
        ),
        "camouflage_sample_count": int(len(counterfactual)),
    }
    (ROOT / "reports" / "m4_analysis_results.json").write_text(
        json.dumps(analysis_summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    report = [
        "# Phân tích lỗi và kiểm tra độ bền",
        "",
        "## Tin giả bị bỏ sót",
        "",
        f"- Có {len(test.loc[(labels == 1) & ~predictions])} false negative trong tập test; file CSV lưu tối đa 20 mẫu gần ngưỡng nhất.",
        f"- Trong 20 mẫu được xem, {fn_no_logo} không có logo, {fn_no_questions} không có câu hỏi sàng lọc và {fn_missing_profile} thiếu hồ sơ công ty.",
        "- Các cụm lộ liễu trong 20 mẫu:",
        "",
    ]
    report.extend(
        f"  - `{cue}`: {int(fn_text.str.contains(cue, regex=False).sum())}/20 mẫu"
        for cue in cues
    )
    report.extend(
        [
            "",
            "Diễn giải: phần lớn mẫu bị bỏ sót không chứa các cụm lộ liễu đã kiểm tra. Điều này cho thấy chỉ dựa vào danh sách từ khóa đơn giản không đủ để bắt mọi tin giả.",
            "",
            "## Tin thật bị cảnh báo nhầm",
            "",
            f"- Có {len(test.loc[(labels == 0) & predictions])} false positive; tất cả được lưu vì số lượng ít hơn 20.",
            f"- Trong các mẫu được xem, {fp_missing_salary} thiếu khoảng lương, {fp_missing_department} thiếu phòng ban và {fp_missing_profile} thiếu hồ sơ công ty.",
            f"- Số mẫu có cùng hồ sơ công ty lặp lại nhiều nhất: {fp_profile_top}. Đây là dấu hiệu cần xem xét khả năng mô hình bám theo mẫu công ty/campaign, không phải bằng chứng nhân quả.",
            "",
            "Diễn giải: trường bị thiếu xuất hiện ở cả tin thật và tin giả. Không nên dùng việc thiếu logo, lương hoặc hồ sơ làm căn cứ đơn lẻ để chặn tin.",
            "",
            "## Thử làm mờ dấu hiệu ở 10 tin giả",
            "",
            "Chọn 10 tin giả thuộc 10 nhóm tin trùng khác nhau trong test, có các cụm gợi ý lộ liễu; thay các cụm như work from home, earn up to, processing fee hoặc urgent bằng cách diễn đạt trung tính. Nhãn không bị đổi và điểm trước/sau được ghi tại `reports/m4_camouflage_stress_test.csv`.",
            f"- Điểm trung bình trước: {counterfactual['score_before'].mean():.3f}.",
            f"- Điểm trung bình sau: {counterfactual['score_after'].mean():.3f}.",
            f"- Thay đổi trung bình: {counterfactual['score_change'].mean():+.3f}.",
            f"- Số tin vẫn vượt ngưỡng chặn sau khi sửa câu chữ: {(counterfactual['score_after'] >= threshold).sum()}/10.",
            "",
            "Đây là thử nghiệm đối kháng có kiểm soát trên các tin giả test sau khi mô hình/threshold đã khóa; không dùng nó để chọn lại mô hình hay ngưỡng. Việc thay cụm từ là mô phỏng, không phải tin tuyển dụng mới được xác minh.",
            "",
            "## Luồng xử lý",
            "",
            f"- Duyệt tự động: {results['tier_counts_test']['duyet_tu_dong']:,} tin.",
            f"- Kiểm tra thủ công: {results['tier_counts_test']['kiem_tra_thu_cong']:,} tin.",
            f"- Chặn: {results['tier_counts_test']['chan']:,} tin.",
            "",
            "Các ngưỡng được chọn bằng validation. Trong ứng dụng thực tế, luồng tự động/chặn cần có người chịu trách nhiệm, giám sát và cơ chế khiếu nại.",
        ]
    )
    (ROOT / "reports" / "m4_error_analysis.md").write_text(
        "\n".join(report) + "\n", encoding="utf-8"
    )
    print(
        "Created error analysis and ten-post camouflage test. "
        f"Mean score change: {counterfactual['score_change'].mean():+.3f}"
    )


if __name__ == "__main__":
    main()
