import hashlib
import json
import pickle
import re
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]


def decode_fold_masks(notebook_path, row_count):
    notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
    source = "\n".join(
        "".join(cell.get("source", []))
        for cell in notebook["cells"]
        if cell.get("cell_type") == "code"
    )
    masks = {}
    for name in ["OUTER", "CV_GROUP"]:
        match = re.search(rf'{name}\s*=\s*"([0-9]+)"', source)
        if not match:
            raise RuntimeError(f"Could not find {name} in {notebook_path.name}.")
        mask = np.frombuffer(match.group(1).encode("ascii"), dtype=np.uint8) - ord("0")
        if len(mask) != row_count:
            raise ValueError(
                f"{name} contains {len(mask)} rows, but the dataset has {row_count}."
            )
        masks[name] = mask
    return masks["OUTER"], masks["CV_GROUP"]


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    data_path = ROOT / "data" / "fake_job_postings.csv"
    notebook_path = ROOT / "notebooks" / "02_models.ipynb"
    cache_dir = ROOT / "notebooks" / "cache"
    split_path = ROOT / "reports" / "moc3_split.npz"
    output_path = ROOT / "reports" / "m4_validation_oof.npz"

    if not data_path.exists():
        raise FileNotFoundError(f"Missing dataset: {data_path}")
    df = pd.read_csv(data_path)
    outer, cv_group = decode_fold_masks(notebook_path, len(df))
    split = np.load(split_path)
    trainval_idx = split["trainval_idx"]
    if not np.array_equal(np.flatnonzero(outer == 0), trainval_idx):
        raise ValueError("Notebook trainval split does not match reports/moc3_split.npz.")

    scores = np.full(len(df), np.nan, dtype=np.float64)
    fold_ids = np.full(len(df), -1, dtype=np.int8)
    for fold in range(5):
        cache_path = cache_dir / f"group_{fold}.pkl"
        if not cache_path.exists():
            raise FileNotFoundError(
                f"Missing {cache_path}. Run notebooks/02_models.ipynb to completion first."
            )
        with cache_path.open("rb") as stream:
            fold_result = pickle.load(stream)
        validation_idx = np.flatnonzero((outer == 0) & (cv_group == fold))
        fold_scores = np.asarray(fold_result["SVM_C3"], dtype=np.float64)
        if len(fold_scores) != len(validation_idx):
            raise ValueError(
                f"Fold {fold} has {len(fold_scores)} scores for "
                f"{len(validation_idx)} validation rows."
            )
        scores[validation_idx] = fold_scores
        fold_ids[validation_idx] = fold

    if not np.isfinite(scores[trainval_idx]).all():
        raise ValueError("Some trainval rows are missing out-of-fold validation scores.")

    np.savez_compressed(
        output_path,
        trainval_idx=trainval_idx,
        scores=scores[trainval_idx],
        fold_ids=fold_ids[trainval_idx],
        data_sha256=sha256_file(data_path),
    )
    print(f"Saved grouped out-of-fold scores: {output_path}")
    print(f"Rows: {len(trainval_idx)} | SHA-256: {sha256_file(data_path)}")


if __name__ == "__main__":
    main()
