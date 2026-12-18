from __future__ import annotations

import argparse
from pathlib import Path

from sklearn.model_selection import StratifiedKFold

from src.config import BASIC_DATA_DIR, N_FOLDS, SEED, SPLITS_DIR
from src.data_utils import scan_basic_data


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create 5 stratified folds using all basic_data.")
    parser.add_argument("--folds", type=int, default=N_FOLDS)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--basic-data-dir", default=str(BASIC_DATA_DIR))
    parser.add_argument("--output", default=str(SPLITS_DIR / "full_basic_folds.csv"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    df = scan_basic_data(Path(args.basic_data_dir)).reset_index(drop=True)
    df["fold"] = -1
    skf = StratifiedKFold(n_splits=args.folds, shuffle=True, random_state=args.seed)
    for fold, (_, val_idx) in enumerate(skf.split(df["path"], df["label_id"])):
        df.loc[val_idx, "fold"] = fold

    df.to_csv(output_path, index=False, encoding="utf-8")
    print(f"Created full-data folds: {len(df)} images -> {output_path}")
    print(df.groupby(["fold", "label"]).size().unstack(fill_value=0))


if __name__ == "__main__":
    main()
