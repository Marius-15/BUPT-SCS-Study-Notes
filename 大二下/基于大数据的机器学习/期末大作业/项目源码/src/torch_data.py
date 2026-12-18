from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Mapping

import pandas as pd
import torch
from PIL import Image
from timm.data import create_transform
from torch.utils.data import Dataset
from torchvision import transforms
from torchvision.transforms import functional as F

from src.config import PROJECT_ROOT


IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def resolve_path(path: str | Path) -> Path:
    path = Path(path)
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    return path.resolve()


def _normalize_data_config(data_config: Mapping[str, Any] | None, image_size: int | None = None) -> dict[str, Any]:
    config = dict(data_config or {})
    if "input_size" not in config:
        final_size = int(image_size or 224)
        config["input_size"] = (3, final_size, final_size)
    elif image_size is not None and image_size > 0:
        channels = int(config["input_size"][0])
        config["input_size"] = (channels, image_size, image_size)
    config.setdefault("interpolation", "bicubic")
    config.setdefault("mean", IMAGENET_MEAN)
    config.setdefault("std", IMAGENET_STD)
    config.setdefault("crop_pct", 0.95)
    config.setdefault("crop_mode", "center")
    return config


def _to_interpolation_mode(name: str) -> transforms.InterpolationMode:
    lookup = {
        "nearest": transforms.InterpolationMode.NEAREST,
        "bilinear": transforms.InterpolationMode.BILINEAR,
        "bicubic": transforms.InterpolationMode.BICUBIC,
        "box": transforms.InterpolationMode.BOX,
        "hamming": transforms.InterpolationMode.HAMMING,
        "lanczos": transforms.InterpolationMode.LANCZOS,
    }
    return lookup.get(str(name).lower(), transforms.InterpolationMode.BICUBIC)


def build_train_transform(
    data_config: Mapping[str, Any] | None,
    image_size: int | None = None,
    random_erasing: float = 0.0,
    auto_augment: str | None = None,
) -> transforms.Compose:
    config = _normalize_data_config(data_config, image_size=image_size)
    return create_transform(
        input_size=config["input_size"],
        is_training=True,
        interpolation=str(config["interpolation"]),
        mean=tuple(config["mean"]),
        std=tuple(config["std"]),
        scale=(0.72, 1.0),
        ratio=(0.85, 1.15),
        hflip=0.5,
        color_jitter=0.15,
        auto_augment=auto_augment,
        re_prob=random_erasing,
    )


def build_eval_transform(
    data_config: Mapping[str, Any] | None,
    image_size: int | None = None,
    hflip: bool = False,
    crop_mode: str | None = None,
) -> transforms.Compose:
    config = _normalize_data_config(data_config, image_size=image_size)
    target_size = int(config["input_size"][-1])
    crop_pct = float(config.get("crop_pct", 1.0))
    resize_size = max(target_size, int(math.floor(target_size / crop_pct)))
    interpolation = _to_interpolation_mode(str(config["interpolation"]))
    ops = [
        transforms.Resize(resize_size, interpolation=interpolation),
        FixedCrop(target_size, mode=crop_mode or str(config.get("crop_mode", "center"))),
    ]
    if hflip:
        ops.append(transforms.RandomHorizontalFlip(p=1.0))
    ops.extend(
        [
            transforms.ToTensor(),
            transforms.Normalize(tuple(config["mean"]), tuple(config["std"])),
        ]
    )
    return transforms.Compose(ops)


class FixedCrop:
    def __init__(self, size: int, mode: str = "center") -> None:
        self.size = int(size)
        self.mode = mode.lower()

    def __call__(self, image: Image.Image) -> Image.Image:
        width, height = image.size
        crop_w = min(self.size, width)
        crop_h = min(self.size, height)

        if self.mode == "center":
            top = max((height - crop_h) // 2, 0)
            left = max((width - crop_w) // 2, 0)
        elif self.mode == "top_left":
            top, left = 0, 0
        elif self.mode == "top_right":
            top, left = 0, max(width - crop_w, 0)
        elif self.mode == "bottom_left":
            top, left = max(height - crop_h, 0), 0
        elif self.mode == "bottom_right":
            top, left = max(height - crop_h, 0), max(width - crop_w, 0)
        else:
            raise ValueError(f"Unsupported crop mode: {self.mode}")

        return F.crop(image, top=top, left=left, height=crop_h, width=crop_w)


class ImageClassificationDataset(Dataset):
    def __init__(
        self,
        frame: pd.DataFrame,
        transform: transforms.Compose,
        path_col: str = "path",
        label_col: str | None = "label_id",
    ) -> None:
        self.paths = [resolve_path(p) for p in frame[path_col].tolist()]
        self.labels = None if label_col is None or label_col not in frame.columns else frame[label_col].astype(int).tolist()
        self.transform = transform

    def __len__(self) -> int:
        return len(self.paths)

    def __getitem__(self, index: int):
        image = Image.open(self.paths[index]).convert("RGB")
        image = self.transform(image)
        if self.labels is None:
            return image
        return image, torch.tensor(self.labels[index], dtype=torch.long)


def seed_worker(worker_id: int) -> None:
    worker_seed = torch.initial_seed() % 2**32
    import random

    import numpy as np

    np.random.seed(worker_seed)
    random.seed(worker_seed)


def make_loader(
    dataset: Dataset,
    batch_size: int,
    shuffle: bool,
    workers: int,
    seed: int,
    drop_last: bool = False,
    prefetch_factor: int = 2,
) -> torch.utils.data.DataLoader:
    generator = torch.Generator()
    generator.manual_seed(seed)
    return torch.utils.data.DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=shuffle,
        num_workers=workers,
        pin_memory=torch.cuda.is_available(),
        persistent_workers=workers > 0,
        prefetch_factor=prefetch_factor if workers > 0 else None,
        worker_init_fn=seed_worker if workers > 0 else None,
        generator=generator,
        drop_last=drop_last,
    )
