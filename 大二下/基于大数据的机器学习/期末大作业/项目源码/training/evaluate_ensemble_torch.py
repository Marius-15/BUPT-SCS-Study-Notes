from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

from src.config import CLASS_NAMES, MODELS_DIR, PREDICTIONS_DIR, SPLITS_DIR
from src.torch_inference_utils import (
    discover_checkpoints,
    load_model_weights_json,
    parse_model_weights,
    predict_ensemble,
    probabilities_to_frame,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate PyTorch ensemble checkpoints on holdout test.")
    parser.add_argument("--holdout-csv", default=str(SPLITS_DIR / "holdout_test.csv"))
    parser.add_argument("--models-dir", default=str(MODELS_DIR / "torch"))
    parser.add_argument("--model-names", nargs="*", default=None)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--no-tta", action="store_true")
    parser.add_argument("--tta-mode", choices=["flip", "multicrop"], default="flip")
    parser.add_argument("--no-amp", action="store_true")
    parser.add_argument("--model-weights", nargs="*", default=None, help="Optional model-level weights, e.g. tv_convnext_tiny=0.6 tv_efficientnet_v2_s=0.4")
    parser.add_argument("--weights-json", default=None, help="Path to ensemble_weight_search*.json; uses best.weights from the file.")
    parser.add_argument("--output", default=str(PREDICTIONS_DIR / "holdout_ensemble_predictions_torch.csv"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(args.holdout_csv)
    checkpoints = discover_checkpoints(Path(args.models_dir), args.model_names)
    if args.model_weights and args.weights_json:
        raise ValueError("Use either --model-weights or --weights-json, not both.")
    model_weights = load_model_weights_json(args.weights_json) if args.weights_json else parse_model_weights(args.model_weights)
    tta_mode = "none" if args.no_tta else args.tta_mode
    print(f"Using {len(checkpoints)} checkpoints.")
    probs = predict_ensemble(
        checkpoints,
        df,
        batch_size=args.batch_size,
        workers=args.workers,
        tta_mode=tta_mode,
        amp=not args.no_amp,
        model_weights=model_weights,
    )
    out = probabilities_to_frame(df, probs)
    out.to_csv(output_path, index=False, encoding="utf-8")

    acc = accuracy_score(out["label_id"], out["pred_id"])
    print(f"\nHoldout ensemble accuracy: {acc:.5f}")
    print("\nClassification report:")
    print(classification_report(out["label_id"], out["pred_id"], target_names=CLASS_NAMES, digits=4))
    print("\nConfusion matrix:")
    print(confusion_matrix(out["label_id"], out["pred_id"]))
    print(f"\nSaved predictions to {output_path}")


if __name__ == "__main__":
    main()
