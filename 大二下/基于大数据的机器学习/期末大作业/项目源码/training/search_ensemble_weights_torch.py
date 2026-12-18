from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score

from src.config import CLASS_NAMES, MODELS_DIR, NUM_CLASSES


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Search model-level ensemble weights from fold val_predictions.csv files.")
    parser.add_argument("--models-dir", default=str(MODELS_DIR / "torch"))
    parser.add_argument("--model-names", nargs="+", required=True)
    parser.add_argument("--step", type=float, default=0.05, help="Grid step for simplex weights.")
    parser.add_argument("--output", default=str(Path("artifacts") / "predictions" / "ensemble_weight_search.json"))
    return parser.parse_args()


def load_model_predictions(models_dir: Path, model_names: list[str]) -> tuple[pd.DataFrame, dict[str, np.ndarray]]:
    base: pd.DataFrame | None = None
    predictions: dict[str, np.ndarray] = {}

    for model_name in model_names:
        files = sorted((models_dir / model_name).glob("fold_*/val_predictions.csv"))
        if not files:
            raise FileNotFoundError(f"No val_predictions.csv files found for {model_name} under {models_dir}")

        frames = [pd.read_csv(path) for path in files]
        df = pd.concat(frames, ignore_index=True)
        df = df.sort_values("path").reset_index(drop=True)
        prob_cols = [f"prob_{idx}" for idx in range(NUM_CLASSES)]
        missing_cols = [col for col in ["path", "label_id", *prob_cols] if col not in df.columns]
        if missing_cols:
            raise ValueError(f"{model_name} predictions missing columns: {missing_cols}")

        if base is None:
            base = df[["path", "label", "label_id"]].copy()
        else:
            if not base["path"].equals(df["path"]) or not base["label_id"].equals(df["label_id"]):
                raise ValueError(f"Validation rows for {model_name} do not align with previous models.")

        predictions[model_name] = df[prob_cols].to_numpy(dtype=np.float64)

    if base is None:
        raise RuntimeError("No predictions loaded.")
    return base, predictions


def simplex_grid(num_models: int, step: float) -> list[tuple[float, ...]]:
    if num_models == 1:
        return [(1.0,)]
    units = int(round(1.0 / step))
    if not np.isclose(units * step, 1.0):
        raise ValueError("--step must divide 1.0, e.g. 0.1, 0.05, 0.02")

    grids = []
    for values in itertools.product(range(units + 1), repeat=num_models - 1):
        last = units - sum(values)
        if last < 0:
            continue
        grids.append(tuple([*(value * step for value in values), last * step]))
    return grids


def main() -> None:
    args = parse_args()
    model_names = args.model_names
    base, predictions = load_model_predictions(Path(args.models_dir), model_names)
    true_ids = base["label_id"].to_numpy()

    best_acc = -1.0
    best_weights: tuple[float, ...] | None = None
    leaderboard = []

    for weights in simplex_grid(len(model_names), args.step):
        probs = np.zeros_like(next(iter(predictions.values())))
        for model_name, weight in zip(model_names, weights):
            probs += weight * predictions[model_name]
        probs = probs / probs.sum(axis=1, keepdims=True)
        pred_ids = probs.argmax(axis=1)
        acc = accuracy_score(true_ids, pred_ids)
        entry = {
            "accuracy": float(acc),
            "weights": {model_name: float(weight) for model_name, weight in zip(model_names, weights)},
        }
        leaderboard.append(entry)
        if acc > best_acc:
            best_acc = acc
            best_weights = weights

    leaderboard.sort(key=lambda item: item["accuracy"], reverse=True)
    result = {
        "models_dir": str(Path(args.models_dir)),
        "model_names": model_names,
        "step": args.step,
        "num_rows": int(len(base)),
        "class_names": CLASS_NAMES,
        "best": leaderboard[0],
        "top10": leaderboard[:10],
    }
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    print("Best ensemble weights:")
    print(json.dumps(result["best"], ensure_ascii=False, indent=2))
    print(f"Saved search result to {output_path}")
    print("CLI argument:")
    assert best_weights is not None
    print("--model-weights " + " ".join(f"{name}={weight:.4g}" for name, weight in zip(model_names, best_weights)))


if __name__ == "__main__":
    main()
