from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import shutil
from collections import Counter, defaultdict
from pathlib import Path

from src.config import BASIC_DATA_DIR, CLASS_NAMES, PROJECT_ROOT
from src.data_utils import relative_to_project


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a conflict-free copy/link tree for basic_data.")
    parser.add_argument("--source-dir", default=str(BASIC_DATA_DIR), help="Original labelled training directory.")
    parser.add_argument(
        "--conflict-csv",
        default=str(PROJECT_ROOT / "conflict_review_2024_2026" / "conflict_pairs_expanded.csv"),
        help="CSV with md5/path conflicts generated from 2024 vs current data.",
    )
    parser.add_argument("--clean-dir", default=str(PROJECT_ROOT / "data" / "basic_data_clean"))
    parser.add_argument("--quarantine-dir", default=str(PROJECT_ROOT / "data" / "conflict_quarantine"))
    parser.add_argument("--copy-clean", action="store_true", help="Copy clean images instead of hard-linking them.")
    parser.add_argument("--overwrite", action="store_true", help="Remove previous generated output directories first.")
    return parser.parse_args()


def file_md5(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def copy_or_link(src: Path, dst: Path, copy: bool) -> str:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        dst.unlink()
    if copy:
        shutil.copy2(src, dst)
        return "copy"
    try:
        os.link(src, dst)
        return "hardlink"
    except OSError:
        shutil.copy2(src, dst)
        return "copy"


def read_conflicts(conflict_csv: Path) -> tuple[set[str], dict[str, list[dict[str, str]]]]:
    conflict_hashes: set[str] = set()
    rows_by_md5: dict[str, list[dict[str, str]]] = defaultdict(list)
    with conflict_csv.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if "md5" not in (reader.fieldnames or []):
            raise ValueError(f"Missing md5 column in {conflict_csv}")
        for row in reader:
            md5 = row["md5"].strip()
            if not md5:
                continue
            conflict_hashes.add(md5)
            rows_by_md5[md5].append(dict(row))
    if not conflict_hashes:
        raise RuntimeError(f"No conflict hashes found in {conflict_csv}")
    return conflict_hashes, rows_by_md5


def ensure_class_dirs(root: Path) -> None:
    for class_name in CLASS_NAMES:
        (root / class_name).mkdir(parents=True, exist_ok=True)


def remove_generated_dir(path: Path) -> None:
    resolved = path.resolve()
    if PROJECT_ROOT.resolve() not in resolved.parents:
        raise ValueError(f"Refusing to remove outside project root: {resolved}")
    if path.exists():
        shutil.rmtree(path)


def main() -> None:
    args = parse_args()
    source_dir = Path(args.source_dir)
    conflict_csv = Path(args.conflict_csv)
    clean_dir = Path(args.clean_dir)
    quarantine_dir = Path(args.quarantine_dir)

    if not source_dir.exists():
        raise FileNotFoundError(source_dir)
    if not conflict_csv.exists():
        raise FileNotFoundError(conflict_csv)

    if args.overwrite:
        remove_generated_dir(clean_dir)
        remove_generated_dir(quarantine_dir)
    elif clean_dir.exists() or quarantine_dir.exists():
        raise FileExistsError("Output directory exists. Rerun with --overwrite to rebuild generated outputs.")

    conflict_hashes, rows_by_md5 = read_conflicts(conflict_csv)
    ensure_class_dirs(clean_dir)
    ensure_class_dirs(quarantine_dir / "current_2026")
    (quarantine_dir / "reference_2024").mkdir(parents=True, exist_ok=True)

    clean_counts: Counter[str] = Counter()
    quarantine_counts: Counter[str] = Counter()
    conflict_records: list[dict[str, object]] = []
    link_mode_counts: Counter[str] = Counter()

    for class_name in CLASS_NAMES:
        class_dir = source_dir / class_name
        if not class_dir.exists():
            raise FileNotFoundError(f"Missing class directory: {class_dir}")
        for src in sorted(class_dir.glob("*.jpg")):
            md5 = file_md5(src)
            if md5 in conflict_hashes:
                dst = quarantine_dir / "current_2026" / class_name / src.name
                shutil.copy2(src, dst)
                quarantine_counts[class_name] += 1
                conflict_records.append(
                    {
                        "md5": md5,
                        "source_path": relative_to_project(src),
                        "quarantine_path": relative_to_project(dst),
                        "label": class_name,
                        "label_id": CLASS_NAMES.index(class_name),
                        "conflict_rows": rows_by_md5.get(md5, []),
                    }
                )
                continue

            dst = clean_dir / class_name / src.name
            mode = copy_or_link(src, dst, copy=args.copy_clean)
            link_mode_counts[mode] += 1
            clean_counts[class_name] += 1

    copied_2024_refs = 0
    seen_refs: set[Path] = set()
    for rows in rows_by_md5.values():
        for row in rows:
            ref = row.get("path_2024", "").strip()
            if not ref:
                continue
            ref_path = (PROJECT_ROOT / ref).resolve()
            if ref_path in seen_refs or not ref_path.exists():
                continue
            seen_refs.add(ref_path)
            label = row.get("label_2024_num", "unknown")
            dst = quarantine_dir / "reference_2024" / str(label) / ref_path.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ref_path, dst)
            copied_2024_refs += 1

    manifest = {
        "source_dir": relative_to_project(source_dir),
        "clean_dir": relative_to_project(clean_dir),
        "quarantine_dir": relative_to_project(quarantine_dir),
        "conflict_csv": relative_to_project(conflict_csv),
        "conflict_unique_hashes": len(conflict_hashes),
        "clean_total": sum(clean_counts.values()),
        "quarantine_current_total": sum(quarantine_counts.values()),
        "quarantine_reference_2024_total": copied_2024_refs,
        "clean_counts": dict(clean_counts),
        "quarantine_counts": dict(quarantine_counts),
        "link_modes": dict(link_mode_counts),
    }
    quarantine_dir.mkdir(parents=True, exist_ok=True)
    (quarantine_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    with (quarantine_dir / "conflict_records.json").open("w", encoding="utf-8") as handle:
        json.dump(conflict_records, handle, ensure_ascii=False, indent=2)

    print("Created conflict-free training directory.")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
