from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from src.config import MODELS_DIR, PRED_DATA_DIR, PREDICTIONS_DIR, PROJECT_ROOT
from src.data_utils import relative_to_project
from src.torch_inference_utils import (
    discover_checkpoints,
    load_model_weights_json,
    parse_model_weights,
    predict_ensemble,
    probabilities_to_frame,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the PyTorch CNN ensemble and export CSV predictions.")
    parser.add_argument("--pred-dir", default=str(PRED_DATA_DIR))
    parser.add_argument("--models-dir", default=str(MODELS_DIR / "final_torch_clean"))
    parser.add_argument("--model-names", nargs="*", default=None)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--workers", type=int, default=0)
    parser.add_argument("--no-tta", action="store_true")
    parser.add_argument("--tta-mode", choices=["flip", "multicrop"], default="multicrop")
    parser.add_argument("--no-amp", action="store_true")
    parser.add_argument("--model-weights", nargs="*", default=None)
    parser.add_argument("--weights-json", default=None)
    parser.add_argument("--csv-output", default=str(PREDICTIONS_DIR / "pred_data_final_clean_multicrop.csv"))
    parser.add_argument("--submission-output", default=str(PROJECT_ROOT / "pred_result_cnn.csv"))
    return parser.parse_args()


def read_pred_data(pred_dir: Path) -> pd.DataFrame:
    image_paths = sorted(pred_dir.glob("*.jpg"), key=lambda path: int(path.stem))
    if not image_paths:
        raise FileNotFoundError(f"No JPG images found under {pred_dir}")
    return pd.DataFrame(
        {
            "pic_num": [int(path.stem) for path in image_paths],
            "path": [relative_to_project(path) for path in image_paths],
        }
    )


def main() -> None:
    args = parse_args()
    pred_df = read_pred_data(Path(args.pred_dir))
    checkpoints = discover_checkpoints(Path(args.models_dir), args.model_names)
    if args.model_weights and args.weights_json:
        raise ValueError("Use either --model-weights or --weights-json, not both.")
    model_weights = (
        load_model_weights_json(args.weights_json)
        if args.weights_json
        else parse_model_weights(args.model_weights)
    )
    tta_mode = "none" if args.no_tta else args.tta_mode
    print(f"Using {len(checkpoints)} checkpoints with TTA={tta_mode}.")
    probs = predict_ensemble(
        checkpoints,
        pred_df,
        batch_size=args.batch_size,
        workers=args.workers,
        tta_mode=tta_mode,
        amp=not args.no_amp,
        model_weights=model_weights,
    )
    detail = probabilities_to_frame(pred_df, probs)

    csv_output = Path(args.csv_output)
    csv_output.parent.mkdir(parents=True, exist_ok=True)
    detail.to_csv(csv_output, index=False, encoding="utf-8")

    submission = detail[["pic_num", "pred_id"]].rename(columns={"pred_id": "predict_label"})
    submission_output = Path(args.submission_output)
    submission_output.parent.mkdir(parents=True, exist_ok=True)
    submission.to_csv(submission_output, index=False, encoding="utf-8")
    print(f"Saved detailed predictions to {csv_output}")
    print(f"Saved CSV submission to {submission_output}")


if __name__ == "__main__":
    main()
