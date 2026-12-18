from __future__ import annotations

from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

from src.config import BASIC_DATA_DIR, CLASS_TO_ID, NUM_CLASSES, PROJECT_ROOT


def _require_tensorflow():
    import tensorflow as tf

    return tf


def relative_to_project(path: Path) -> str:
    return path.resolve().relative_to(PROJECT_ROOT.resolve()).as_posix()


def scan_basic_data(data_dir: Path = BASIC_DATA_DIR) -> pd.DataFrame:
    rows = []
    for class_name, label_id in CLASS_TO_ID.items():
        class_dir = data_dir / class_name
        if not class_dir.exists():
            raise FileNotFoundError(f"Missing class directory: {class_dir}")
        for image_path in sorted(class_dir.glob("*.jpg")):
            rows.append(
                {
                    "path": relative_to_project(image_path),
                    "label": class_name,
                    "label_id": label_id,
                }
            )
    if not rows:
        raise RuntimeError(f"No jpg images found under {data_dir}")
    return pd.DataFrame(rows)


def resolve_paths(paths: Iterable[str]) -> list[str]:
    resolved = []
    for path in paths:
        p = Path(path)
        if not p.is_absolute():
            p = PROJECT_ROOT / p
        resolved.append(str(p.resolve()))
    return resolved


def load_image(path, image_size: int):
    tf = _require_tensorflow()
    image_bytes = tf.io.read_file(path)
    image = tf.image.decode_jpeg(image_bytes, channels=3)
    image = tf.image.resize_with_pad(image, image_size, image_size)
    return tf.cast(image, tf.float32)


def make_dataset(
    paths: Iterable[str],
    labels: Iterable[int] | None,
    image_size: int,
    batch_size: int,
    shuffle: bool,
    seed: int,
    cache: bool = False,
    flip: bool = False,
 ):
    tf = _require_tensorflow()
    paths = resolve_paths(paths)
    path_ds = tf.data.Dataset.from_tensor_slices(paths)

    if labels is None:
        ds = path_ds.map(
            lambda p: load_image(p, image_size),
            num_parallel_calls=tf.data.AUTOTUNE,
        )
    else:
        labels = np.asarray(list(labels), dtype=np.int32)
        label_ds = tf.data.Dataset.from_tensor_slices(labels)
        ds = tf.data.Dataset.zip((path_ds, label_ds))
        ds = ds.map(
            lambda p, y: (load_image(p, image_size), tf.one_hot(y, NUM_CLASSES)),
            num_parallel_calls=tf.data.AUTOTUNE,
        )

    if flip:
        if labels is None:
            ds = ds.map(lambda x: tf.image.flip_left_right(x), num_parallel_calls=tf.data.AUTOTUNE)
        else:
            ds = ds.map(lambda x, y: (tf.image.flip_left_right(x), y), num_parallel_calls=tf.data.AUTOTUNE)

    if cache:
        ds = ds.cache()
    if shuffle:
        ds = ds.shuffle(buffer_size=min(len(paths), 8192), seed=seed, reshuffle_each_iteration=True)
    return ds.batch(batch_size).prefetch(tf.data.AUTOTUNE)
