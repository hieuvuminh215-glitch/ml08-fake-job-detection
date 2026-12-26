import json
import pickle
import re
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, precision_recall_curve

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.ml08_pipeline import predict_scores, train_svm


def main():
    data_path = ROOT / "data" / "fake_job_postings.csv"
    if not data_path.exists():
        raise FileNotFoundError(
            "Missing data/fake_job_postings.csv. Download it from Kaggle and place it in data/."
        )

    df = pd.read_csv(data_path)
    split = np.load(ROOT / "reports" / "moc3_split.npz")
    trainval_idx = split["trainval_idx"]
    test_idx = split["test_idx"]
    groups = split["groups"]

    trainval_df = df.iloc[trainval_idx]
    test_df = df.iloc[test_idx]
    assert not set(groups[trainval_idx]) & set(groups[test_idx])

    artifact = train_svm(df, trainval_idx)
    test_scores = predict_scores(test_df, artifact)
    test_labels = test_df["fraudulent"].values

    # Recover the grouped validation OOF scores and choose the threshold only from trainval.
    notebook = json.loads(
        (ROOT / "notebooks" / "02_models.ipynb").read_text(encoding="utf-8")
    )
    split_source = "".join(notebook["cells"][4]["source"])

    def decode_fold(name):
        match = re.search(rf'{name}\s*=\s*"([0-9]+)"', split_source)
        if not match:
            raise RuntimeError(f"Could not recover {name} from notebook 02_models.ipynb.")
        return np.frombuffer(match.group(1).encode(), dtype=np.uint8).astype(int) - 48

    outer = decode_fold("OUTER")
    cv_group = decode_fold("CV_GROUP")
    oof_scores = np.full(len(df), np.nan)
    cache_dir = ROOT / "notebooks" / "cache"
    for fold in range(5):
        cache_file = cache_dir / f"group_{fold}.pkl"
        if not cache_file.exists():
            raise RuntimeError(
                f"Missing validation cache {cache_file.name}. Run notebook 02_models.ipynb fully first."
            )
        with open(cache_file, "rb") as handle:
            fold_result = pickle.load(handle)
        validation_idx = np.where((outer == 0) & (cv_group == fold))[0]
        oof_scores[validation_idx] = fold_result["SVM_C3"]

    trainval_oof_idx = trainval_idx[np.isfinite(oof_scores[trainval_idx])]
    trainval_oof_scores = oof_scores[trainval_oof_idx]
    trainval_oof_labels = df.iloc[trainval_oof_idx]["fraudulent"].values
    precision, recall, thresholds = precision_recall_curve(
        trainval_oof_labels, trainval_oof_scores
    )
    eligible = np.flatnonzero(precision[:-1] >= 0.80)
    if eligible.size:
        selected = eligible[np.argmax(recall[:-1][eligible])]
        threshold = float(thresholds[selected])
    else:
        threshold = float(thresholds.max())
    artifact["threshold"] = threshold

    # A lower validation threshold creates a review stream, while the higher
    # threshold requires precision of at least 80 percent for automatic blocking.
    eligible_review = np.flatnonzero(precision[:-1] >= 0.50)
    if eligible_review.size:
        selected_review = eligible_review[np.argmax(recall[:-1][eligible_review])]
        review_threshold = float(thresholds[selected_review])
    else:
        review_threshold = threshold
    review_threshold = min(float(review_threshold), float(threshold))
    threshold = max(float(review_threshold), float(threshold))
    artifact["review_threshold"] = review_threshold
    artifact["block_threshold"] = threshold

    test_predictions = (test_scores >= threshold).astype(int)
    test_pr_auc = average_precision_score(test_labels, test_scores)

    models_dir = ROOT / "reports" / "models"
    models_dir.mkdir(parents=True, exist_ok=True)
    model_path = models_dir / "ml08_linear_svm.joblib"
    joblib.dump(artifact, model_path)

    false_negatives = test_df.loc[
        (test_labels == 1) & (test_predictions == 0)
    ].copy()
    false_positives = test_df.loc[
        (test_labels == 0) & (test_predictions == 1)
    ].copy()
    false_negatives["risk_score"] = test_scores[
        (test_labels == 1) & (test_predictions == 0)
    ]
    false_positives["risk_score"] = test_scores[
        (test_labels == 0) & (test_predictions == 1)
    ]

    tier_review = (test_scores >= review_threshold) & (test_scores < threshold)
    tier_block = test_scores >= threshold
    tier_auto = test_scores < review_threshold
    tier_counts = {
        "duyet_tu_dong": int(tier_auto.sum()),
        "kiem_tra_thu_cong": int(tier_review.sum()),
        "chan": int(tier_block.sum()),
    }

    reports_dir = ROOT / "reports"
    false_negatives.head(20).to_csv(reports_dir / "m4_false_negatives.csv", index=False)
    false_positives.head(20).to_csv(reports_dir / "m4_false_positives.csv", index=False)

    tp = int(((test_labels == 1) & (test_predictions == 1)).sum())
    fp = int(((test_labels == 0) & (test_predictions == 1)).sum())
    tn = int(((test_labels == 0) & (test_predictions == 0)).sum())
    fn = int(((test_labels == 1) & (test_predictions == 0)).sum())
    precision_value = tp / (tp + fp) if tp + fp else 0.0
    recall_value = tp / (tp + fn) if tp + fn else 0.0

    summary = {
        "model": "LinearSVM_C3",
        "features": "TF-IDF 1-2gram + manual 17 features + table features",
        "trainval_rows": int(len(trainval_idx)),
        "test_rows": int(len(test_idx)),
        "test_fraudulent_rows": int(test_labels.sum()),
        "threshold": threshold,
        "review_threshold": review_threshold,
        "tier_counts_test": tier_counts,
        "test_pr_auc": float(test_pr_auc),
        "test_precision": float(precision_value),
        "test_recall": float(recall_value),
        "confusion_matrix": {"TP": tp, "FP": fp, "TN": tn, "FN": fn},
        "model_path": str(model_path),
    }
    (reports_dir / "m4_test_results.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
