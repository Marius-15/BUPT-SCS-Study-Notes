from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import normalize

from src.config import NUM_CLASSES, PROJECT_ROOT


FEATURES = {
    "b32": ("artifacts/features/clip_vitb32_basic_clean_only.npz", "artifacts/features/clip_vitb32_pred_data.npz"),
    "b16": ("artifacts/features/vitb16_openai_basic_clean_only.npz", "artifacts/features/vitb16_openai_pred_data.npz"),
    "l14": ("artifacts/features/vitl14_openai_basic_clean_only.npz", "artifacts/features/vitl14_openai_pred_data.npz"),
}


def resolve(path: str | Path) -> Path:
    path = Path(path)
    return path if path.is_absolute() else PROJECT_ROOT / path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="CLIP feature kNN vote for pred_data arbitration.")
    parser.add_argument("--folds-csv", default="artifacts/splits_clean/full_basic_folds.csv")
    parser.add_argument("--pred-csv", default="pred_result.csv")
    parser.add_argument("--ks", nargs="+", type=int, default=[3, 7, 15, 31])
    parser.add_argument("--output", default="artifacts/predictions/pred_data_clip_feature_knn_vote.csv")
    return parser.parse_args()


def read_current_predictions(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path).sort_values("pic_num").reset_index(drop=True)
    if "predict_label" in frame.columns:
        pred = frame["predict_label"].astype(int)
    elif "pred_id" in frame.columns:
        pred = frame["pred_id"].astype(int)
    else:
        raise ValueError(f"{path} must contain either predict_label or pred_id")
    return pd.DataFrame({"pic_num": frame["pic_num"].astype(int), "current_pred": pred})


def main() -> None:
    args = parse_args()
    folds_df = pd.read_csv(resolve(args.folds_csv)).sort_values("path").reset_index(drop=True)
    y = folds_df["label_id"].to_numpy(dtype=np.int64)
    current = read_current_predictions(resolve(args.pred_csv))

    votes = np.zeros((len(current), NUM_CLASSES), dtype=np.int64)
    prob_sum = np.zeros((len(current), NUM_CLASSES), dtype=np.float64)
    total_models = 0
    per_model_cols: dict[str, np.ndarray] = {}

    for model_name, (train_feature_path, pred_feature_path) in FEATURES.items():
        train_payload = np.load(resolve(train_feature_path), allow_pickle=False)
        pred_payload = np.load(resolve(pred_feature_path), allow_pickle=False)
        x_train = normalize(train_payload["features"])
        x_pred = normalize(pred_payload["features"])
        for k in args.ks:
            clf = KNeighborsClassifier(n_neighbors=k, weights="distance", metric="cosine")
            clf.fit(x_train, y)
            probs = clf.predict_proba(x_pred)
            pred = probs.argmax(axis=1)
            per_model_cols[f"{model_name}_k{k}_pred"] = pred
            for row_idx, label_id in enumerate(pred):
                votes[row_idx, int(label_id)] += 1
            prob_sum += probs
            total_models += 1

    mean_probs = prob_sum / total_models
    detail = current.copy()
    for name, pred in per_model_cols.items():
        detail[name] = pred.astype(int)
    for label_id in range(NUM_CLASSES):
        detail[f"knn_vote_{label_id}"] = votes[:, label_id]
        detail[f"knn_prob_{label_id}"] = mean_probs[:, label_id]
    detail["knn_pred"] = votes.argmax(axis=1).astype(int)
    detail["knn_votes_for_pred"] = votes.max(axis=1).astype(int)
    detail["knn_votes_for_current"] = votes[np.arange(len(current)), current["current_pred"].to_numpy(dtype=np.int64)]

    output = resolve(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    detail.to_csv(output, index=False, encoding="utf-8")
    print(f"Saved kNN vote detail to {output}")
    print(detail[detail["knn_pred"] != detail["current_pred"]].to_string(index=False))


if __name__ == "__main__":
    main()
