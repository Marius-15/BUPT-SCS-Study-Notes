from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import CLASS_NAMES, NUM_CLASSES, PROJECT_ROOT


MODEL_WEIGHTS = {
    "tv_efficientnet_v2_s": 0.15,
    "tv_convnext_tiny": 0.55,
    "tv_convnext_small": 0.30,
}


def resolve(path: str | Path) -> Path:
    path = Path(path)
    return path if path.is_absolute() else PROJECT_ROOT / path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Repeated IID evaluation using leakage-free OOF predictions.")
    parser.add_argument("--models-dir", default="artifacts/models/final_torch_clean")
    parser.add_argument("--runs", type=int, default=30)
    parser.add_argument("--sample-size", type=int, default=100)
    parser.add_argument("--seed", type=int, default=20260619)
    parser.add_argument("--output-dir", default="artifacts/evaluations")
    return parser.parse_args()


def load_oof(models_dir: Path) -> pd.DataFrame:
    prob_cols = [f"prob_{idx}" for idx in range(NUM_CLASSES)]
    expected: pd.DataFrame | None = None
    probs: np.ndarray | None = None
    for model_name, weight in MODEL_WEIGHTS.items():
        paths = sorted((models_dir / model_name).glob("fold_*/val_predictions.csv"))
        if not paths:
            raise FileNotFoundError(f"No OOF predictions found for {model_name}")
        frame = pd.concat([pd.read_csv(path) for path in paths], ignore_index=True).sort_values("path").reset_index(drop=True)
        if expected is None:
            expected = frame[["path", "label", "label_id"]].copy()
            probs = np.zeros((len(frame), NUM_CLASSES), dtype=np.float64)
        elif not expected["path"].equals(frame["path"]) or not expected["label_id"].equals(frame["label_id"]):
            raise ValueError(f"OOF rows for {model_name} do not align")
        probs += weight * frame[prob_cols].to_numpy(dtype=np.float64)

    assert expected is not None and probs is not None
    expected["pred_id"] = probs.argmax(axis=1)
    expected["pred_label"] = [CLASS_NAMES[idx] for idx in expected["pred_id"]]
    expected["correct"] = expected["pred_id"].eq(expected["label_id"])
    return expected


def main() -> None:
    args = parse_args()
    oof = load_oof(resolve(args.models_dir))
    if args.sample_size > len(oof):
        raise ValueError(f"sample-size {args.sample_size} exceeds OOF rows {len(oof)}")

    run_rows = []
    error_frames = []
    for run_idx in range(args.runs):
        seed = args.seed + run_idx
        sample = oof.sample(n=args.sample_size, random_state=seed)
        run_rows.append(
            {
                "run": run_idx + 1,
                "seed": seed,
                "accuracy": float(sample["correct"].mean()),
                "errors": int((~sample["correct"]).sum()),
            }
        )
        errors = sample[~sample["correct"]][["path", "label", "label_id", "pred_label", "pred_id"]].copy()
        errors["run"] = run_idx + 1
        errors["seed"] = seed
        error_frames.append(errors)

    runs = pd.DataFrame(run_rows)
    errors = pd.concat(error_frames, ignore_index=True)
    summary = {
        "runs": args.runs,
        "sample_size": args.sample_size,
        "base_seed": args.seed,
        "overall_oof_accuracy": float(oof["correct"].mean()),
        "mean_accuracy": float(runs["accuracy"].mean()),
        "std_accuracy": float(runs["accuracy"].std(ddof=1)) if len(runs) > 1 else 0.0,
        "min_accuracy": float(runs["accuracy"].min()),
        "median_accuracy": float(runs["accuracy"].median()),
        "max_accuracy": float(runs["accuracy"].max()),
        "runs_at_least_95": int((runs["accuracy"] >= 0.95).sum()),
    }

    output_dir = resolve(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = f"iid_{args.sample_size}_oof_{args.runs}_runs"
    runs.to_csv(output_dir / f"{stem}.csv", index=False, encoding="utf-8")
    errors.to_csv(output_dir / f"{stem}_errors.csv", index=False, encoding="utf-8")
    (output_dir / f"{stem}_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(runs.to_string(index=False, formatters={"accuracy": lambda value: f"{value:.2%}"}))


if __name__ == "__main__":
    main()
