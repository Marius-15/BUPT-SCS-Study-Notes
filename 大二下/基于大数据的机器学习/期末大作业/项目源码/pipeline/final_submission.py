from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import pandas as pd

from src.config import PROJECT_ROOT


def resolve(path: str | Path) -> Path:
    path = Path(path)
    return path if path.is_absolute() else PROJECT_ROOT / path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate final CSV submission from the trained model ensemble.")
    parser.add_argument("--output", default="pred_result.csv")
    parser.add_argument("--mode", default="knn_probe", choices=["stable", "pair_probe", "mountain_probe", "knn_probe"])
    parser.add_argument("--skip-knn-refresh", action="store_true")
    return parser.parse_args()


def run_module(module: str, args: list[str]) -> None:
    command = [sys.executable, "-m", module, *args]
    print("Running:", " ".join(command), flush=True)
    subprocess.run(command, cwd=PROJECT_ROOT, check=True)


def validate_submission(path: Path) -> None:
    frame = pd.read_csv(path)
    expected_columns = ["pic_num", "predict_label"]
    if frame.columns.tolist() != expected_columns:
        raise ValueError(f"Bad columns: {frame.columns.tolist()}, expected {expected_columns}")
    if len(frame) != 100:
        raise ValueError(f"Expected 100 rows, got {len(frame)}")
    if frame["pic_num"].nunique() != 100 or frame["pic_num"].duplicated().any():
        raise ValueError("pic_num must contain 100 unique values")
    if not frame["predict_label"].between(0, 5).all():
        raise ValueError("predict_label must be in [0, 5]")


def main() -> None:
    args = parse_args()
    output = resolve(args.output)

    if not args.skip_knn_refresh:
        run_module(
            "pipeline.clip_knn",
            [
                "--pred-csv",
                "artifacts/predictions/pred_data_final_clean_multicrop.csv",
            ]
        )

    run_module("pipeline.arbitration", ["--mode", args.mode, "--output", str(output)])
    validate_submission(output)
    print(f"Final submission saved to {output}")


if __name__ == "__main__":
    main()
