import json
import hashlib
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, precision_recall_curve

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.ml08_pipeline import predict_scores, train_svm


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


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

    expected_hash = sha256_file(data_path)
    validation_path = ROOT / "reports" / "m4_validation_oof.npz"
    if not validation_path.exists():
        raise FileNotFoundError(
            f"Missing {validation_path.name}. Run notebooks/02_models.ipynb, "
            "then src/export_validation_oof.py before training the final model."
        )
    with np.load(validation_path) as validation:
        if str(validation["data_sha256"]) != expected_hash:
            raise ValueError("Validation scores were created from a different dataset file.")
        if not np.array_equal(validation["trainval_idx"], trainval_idx):
            raise ValueError("Validation scores do not match the frozen trainval split.")
        trainval_oof_scores = validation["scores"].astype(np.float64)
    if len(trainval_oof_scores) != len(trainval_idx):
        raise ValueError("Validation score count does not match the frozen trainval split.")
    if len(df) != len(groups):
        raise ValueError("Frozen split indices do not match the dataset row count.")

    trainval_oof_labels = df.iloc[trainval_idx]["fraudulent"].values
    precision, recall, thresholds = precision_recall_curve(
        trainval_oof_labels, trainval_oof_scores
    )
    eligible = np.flatnonzero(precision[:-1] >= 0.80)
    if eligible.size:
        selected = eligible[np.argmax(recall[:-1][eligible])]
        block_threshold = float(thresholds[selected])
    else:
        block_threshold = float(thresholds.max())

    eligible_review = np.flatnonzero(precision[:-1] >= 0.50)
    if eligible_review.size:
        selected_review = eligible_review[np.argmax(recall[:-1][eligible_review])]
        review_threshold = float(thresholds[selected_review])
    else:
        review_threshold = block_threshold
    review_threshold = min(review_threshold, block_threshold)
    block_threshold = max(review_threshold, block_threshold)

    test_df = df.iloc[test_idx]
    if set(groups[trainval_idx]) & set(groups[test_idx]):
        raise ValueError("A duplicate group appears in both trainval and test.")

    artifact = train_svm(df, trainval_idx)
    artifact["data_sha256"] = expected_hash
    test_scores = predict_scores(test_df, artifact)
    test_labels = test_df["fraudulent"].values
    threshold = block_threshold
    artifact["threshold"] = threshold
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
        "data_sha256": expected_hash,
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
