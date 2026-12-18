from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import tensorflow as tf

from src.config import CLASS_NAMES, MODELS_DIR, NUM_CLASSES
from src.data_utils import make_dataset
from src.model_factory import build_model


@dataclass(frozen=True)
class CheckpointInfo:
    path: Path
    model_name: str
    image_size: int
    fold: int | None


def load_checkpoint_info(checkpoint_path: Path) -> CheckpointInfo:
    fold_dir = checkpoint_path.parent
    metadata_path = fold_dir / "metadata.json"
    if metadata_path.exists():
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        return CheckpointInfo(
            path=checkpoint_path,
            model_name=metadata["model"],
            image_size=int(metadata["image_size"]),
            fold=metadata.get("fold"),
        )

    return CheckpointInfo(
        path=checkpoint_path,
        model_name=fold_dir.parent.name.lower(),
        image_size=150,
        fold=None,
    )


def discover_checkpoints(models_dir: Path = MODELS_DIR, model_names: list[str] | None = None) -> list[CheckpointInfo]:
    model_filter = {name.lower() for name in model_names} if model_names else None
    checkpoints = []
    for checkpoint_path in sorted(models_dir.glob("*/*/best.weights.h5")):
        info = load_checkpoint_info(checkpoint_path)
        if model_filter is not None and info.model_name.lower() not in model_filter:
            continue
        checkpoints.append(info)
    if not checkpoints:
        raise FileNotFoundError(f"No checkpoints found under {models_dir}")
    return checkpoints


def predict_single_checkpoint(
    info: CheckpointInfo,
    paths: pd.Series,
    batch_size: int,
    tta: bool,
) -> np.ndarray:
    print(f"Loading {info.model_name} fold={info.fold} from {info.path}")
    model = build_model(info.model_name, image_size=info.image_size, weights=None)
    model.load_weights(info.path)

    ds = make_dataset(
        paths,
        labels=None,
        image_size=info.image_size,
        batch_size=batch_size,
        shuffle=False,
        seed=0,
    )
    probs = model.predict(ds, verbose=1)

    if tta:
        flip_ds = make_dataset(
            paths,
            labels=None,
            image_size=info.image_size,
            batch_size=batch_size,
            shuffle=False,
            seed=0,
            flip=True,
        )
        probs = (probs + model.predict(flip_ds, verbose=1)) / 2.0

    tf.keras.backend.clear_session()
    return probs


def predict_ensemble(
    checkpoints: list[CheckpointInfo],
    paths: pd.Series,
    batch_size: int = 64,
    tta: bool = True,
) -> np.ndarray:
    all_probs = []
    for checkpoint in checkpoints:
        all_probs.append(predict_single_checkpoint(checkpoint, paths, batch_size=batch_size, tta=tta))
    probs = np.mean(np.stack(all_probs, axis=0), axis=0)
    probs = probs / probs.sum(axis=1, keepdims=True)
    return probs


def probabilities_to_frame(df: pd.DataFrame, probs: np.ndarray) -> pd.DataFrame:
    pred_ids = probs.argmax(axis=1)
    output = df.copy()
    output["pred_id"] = pred_ids
    output["pred_label"] = [CLASS_NAMES[idx] for idx in pred_ids]
    for idx in range(NUM_CLASSES):
        output[f"prob_{idx}"] = probs[:, idx]
    return output

