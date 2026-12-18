from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_MODELS = ["tv_efficientnet_v2_s", "tv_convnext_tiny", "tv_convnext_small"]
DEFAULT_WEIGHTS_JSON = "artifacts/predictions/ensemble_weight_search_final_clean.json"


def run_module(module: str, args: list[str]) -> None:
    command = [sys.executable, "-m", module, *args]
    print("\nRunning:", " ".join(command), flush=True)
    subprocess.run(command, cwd=PROJECT_ROOT, check=True)


def command_predict(args: argparse.Namespace) -> None:
    command = ["--output", args.output, "--mode", "knn_probe"]
    if args.skip_knn_refresh:
        command.append("--skip-knn-refresh")
    run_module("pipeline.final_submission", command)


def command_predict_cnn(args: argparse.Namespace) -> None:
    command = [
        "--pred-dir",
        args.pred_dir,
        "--models-dir",
        args.models_dir,
        "--model-names",
        *args.models,
        "--batch-size",
        str(args.batch_size),
        "--workers",
        str(args.workers),
        "--tta-mode",
        args.tta_mode,
        "--weights-json",
        args.weights_json,
        "--csv-output",
        args.detail_output,
        "--submission-output",
        args.output,
    ]
    if args.no_amp:
        command.append("--no-amp")
    run_module("pipeline.cnn_predict", command)


def command_evaluate_iid(args: argparse.Namespace) -> None:
    run_module(
        "pipeline.iid_evaluate",
        [
            "--runs",
            str(args.runs),
            "--sample-size",
            str(args.sample_size),
            "--seed",
            str(args.seed),
            "--output-dir",
            args.output_dir,
        ],
    )


def command_train(args: argparse.Namespace) -> None:
    if args.prepare_folds:
        run_module(
            "training.prepare_full_folds",
            [
                "--basic-data-dir",
                args.basic_data_dir,
                "--output",
                args.splits_csv,
            ],
        )

    for model in args.models:
        command = [
            "--model",
            model,
            "--folds",
            *[str(fold) for fold in args.folds],
            "--splits-csv",
            args.splits_csv,
            "--output-dir",
            args.output_dir,
            "--batch-size",
            str(args.batch_size),
            "--workers",
            str(args.workers),
            "--head-epochs",
            str(args.head_epochs),
            "--finetune-epochs",
            str(args.finetune_epochs),
        ]
        if args.no_amp:
            command.append("--no-amp")
        run_module("training.train_cv_torch", command)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Six-class image classification: train, evaluate, and export pred_result.csv."
    )
    subparsers = parser.add_subparsers(dest="command")

    predict = subparsers.add_parser("predict", help="Generate the verified final CSV ensemble submission.")
    predict.add_argument("--output", default="pred_result.csv")
    predict.add_argument("--skip-knn-refresh", action="store_true")
    predict.set_defaults(func=command_predict)

    predict_cnn = subparsers.add_parser("predict-cnn", help="Re-run the three-model CNN ensemble only.")
    predict_cnn.add_argument("--pred-dir", default="data/pred_data")
    predict_cnn.add_argument("--models-dir", default="artifacts/models/final_torch_clean")
    predict_cnn.add_argument("--models", nargs="+", default=DEFAULT_MODELS)
    predict_cnn.add_argument("--weights-json", default=DEFAULT_WEIGHTS_JSON)
    predict_cnn.add_argument("--tta-mode", choices=["flip", "multicrop"], default="multicrop")
    predict_cnn.add_argument("--batch-size", type=int, default=64)
    predict_cnn.add_argument("--workers", type=int, default=0)
    predict_cnn.add_argument("--no-amp", action="store_true")
    predict_cnn.add_argument("--detail-output", default="artifacts/predictions/pred_data_final_clean_multicrop.csv")
    predict_cnn.add_argument("--output", default="pred_result_cnn.csv")
    predict_cnn.set_defaults(func=command_predict_cnn)

    evaluate = subparsers.add_parser("evaluate-iid", help="Repeated OOF evaluation on random labelled samples.")
    evaluate.add_argument("--runs", type=int, default=30)
    evaluate.add_argument("--sample-size", type=int, default=100)
    evaluate.add_argument("--seed", type=int, default=20260619)
    evaluate.add_argument("--output-dir", default="artifacts/evaluations")
    evaluate.set_defaults(func=command_evaluate_iid)

    train = subparsers.add_parser("train", help="Train the current three-model 5-fold ensemble.")
    train.add_argument("--models", nargs="+", default=DEFAULT_MODELS)
    train.add_argument("--folds", nargs="+", type=int, default=[0, 1, 2, 3, 4])
    train.add_argument("--basic-data-dir", default="data/basic_data_clean")
    train.add_argument("--splits-csv", default="artifacts/splits_clean/full_basic_folds.csv")
    train.add_argument("--output-dir", default="artifacts/models/final_torch_clean")
    train.add_argument("--prepare-folds", action="store_true")
    train.add_argument("--batch-size", type=int, default=64)
    train.add_argument("--workers", type=int, default=4)
    train.add_argument("--head-epochs", type=int, default=8)
    train.add_argument("--finetune-epochs", type=int, default=45)
    train.add_argument("--no-amp", action="store_true")
    train.set_defaults(func=command_train)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if not args.command:
        args = parser.parse_args(["predict"])
    args.func(args)


if __name__ == "__main__":
    main()
