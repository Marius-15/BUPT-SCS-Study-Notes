from __future__ import annotations

import argparse

import pandas as pd
from sklearn.model_selection import StratifiedKFold, train_test_split

from pathlib import Path

from src.config import BASIC_DATA_DIR, HOLDOUT_TEST_SIZE, N_FOLDS, SEED, SPLITS_DIR
from src.data_utils import scan_basic_data


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create stratified holdout test and 5-fold dev splits.")
    parser.add_argument("--test-size", type=float, default=HOLDOUT_TEST_SIZE)
    parser.add_argument("--folds", type=int, default=N_FOLDS)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--basic-data-dir", default=str(BASIC_DATA_DIR))
    parser.add_argument("--output-dir", default=str(SPLITS_DIR))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    df = scan_basic_data(Path(args.basic_data_dir))
    train_dev_df, holdout_df = train_test_split(
        df,
        test_size=args.test_size,
        stratify=df["label_id"],
        random_state=args.seed,
    )

    train_dev_df = train_dev_df.reset_index(drop=True)
    holdout_df = holdout_df.reset_index(drop=True)
    train_dev_df["fold"] = -1

    skf = StratifiedKFold(n_splits=args.folds, shuffle=True, random_state=args.seed)
    for fold, (_, val_idx) in enumerate(skf.split(train_dev_df["path"], train_dev_df["label_id"])):
        train_dev_df.loc[val_idx, "fold"] = fold

    df.to_csv(output_dir / "all_basic.csv", index=False, encoding="utf-8")
    train_dev_df.to_csv(output_dir / "dev_folds.csv", index=False, encoding="utf-8")
    holdout_df.to_csv(output_dir / "holdout_test.csv", index=False, encoding="utf-8")

    print("Created splits:")
    print(f"  all_basic:     {len(df)}")
    print(f"  dev_folds:     {len(train_dev_df)}")
    print(f"  holdout_test:  {len(holdout_df)}")
    print("\nHoldout class counts:")
    print(holdout_df.groupby(["label", "label_id"]).size())
    print("\nDev fold counts:")
    print(train_dev_df.groupby(["fold", "label"]).size().unstack(fill_value=0))


if __name__ == "__main__":
    main()
