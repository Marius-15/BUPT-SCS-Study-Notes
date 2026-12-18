from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import json

import numpy as np
import pandas as pd
import torch

from src.config import CLASS_NAMES, MODELS_DIR, NUM_CLASSES
from src.torch_data import ImageClassificationDataset, build_eval_transform, make_loader
from src.torch_model_factory import build_torch_model


@dataclass(frozen=True)
class TorchCheckpointInfo:
    path: Path
    model_name: str
    image_size: int
    data_config: dict[str, object]
    fold: int | None


def load_checkpoint_info(path: Path) -> TorchCheckpointInfo:
    checkpoint = torch.load(path, map_location="cpu")
    data_config = checkpoint.get("data_config") or {"input_size": (3, int(checkpoint.get("image_size", 150)), int(checkpoint.get("image_size", 150)))}
    return TorchCheckpointInfo(
        path=path,
        model_name=checkpoint["model_name"],
        image_size=int(checkpoint.get("image_size", 150)),
        data_config=data_config,
        fold=checkpoint.get("fold"),
    )


def discover_checkpoints(models_dir: Path = MODELS_DIR / "torch", model_names: list[str] | None = None) -> list[TorchCheckpointInfo]:
    model_filter = {name.lower() for name in model_names} if model_names else None
    checkpoints = []
    for path in sorted(Path(models_dir).glob("*/*/best.pt")):
        info = load_checkpoint_info(path)
        if model_filter is not None and info.model_name.lower() not in model_filter:
            continue
        checkpoints.append(info)
    if not checkpoints:
        raise FileNotFoundError(f"No PyTorch checkpoints found under {models_dir}")
    return checkpoints


def parse_model_weights(items: list[str] | None) -> dict[str, float] | None:
    if not items:
        return None
    weights: dict[str, float] = {}
    for item in items:
        if "=" not in item:
            raise ValueError(f"Expected model=weight, got: {item}")
        model_name, raw_weight = item.split("=", 1)
        model_name = model_name.strip().lower()
        if not model_name:
            raise ValueError(f"Missing model name in weight item: {item}")
        weight = float(raw_weight)
        if weight < 0:
            raise ValueError(f"Model weights must be non-negative: {item}")
        weights[model_name] = weight
    if not any(weight > 0 for weight in weights.values()):
        raise ValueError("At least one model weight must be positive.")
    return weights


def load_model_weights_json(path: str | Path | None) -> dict[str, float] | None:
    if path is None:
        return None
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    best = payload.get("best")
    if not isinstance(best, dict):
        raise ValueError(f"Missing 'best' object in weight search file: {path}")
    weights = best.get("weights")
    if not isinstance(weights, dict) or not weights:
        raise ValueError(f"Missing 'best.weights' in weight search file: {path}")
    normalized = {str(model_name).strip().lower(): float(weight) for model_name, weight in weights.items()}
    if not any(weight > 0 for weight in normalized.values()):
        raise ValueError(f"All weights are non-positive in weight search file: {path}")
    return normalized


def checkpoint_ensemble_weights(
    checkpoints: list[TorchCheckpointInfo],
    model_weights: dict[str, float] | None = None,
) -> np.ndarray:
    if not checkpoints:
        raise ValueError("No checkpoints were provided.")
    if model_weights is None:
        return np.full(len(checkpoints), 1.0 / len(checkpoints), dtype=np.float64)

    counts = Counter(checkpoint.model_name.lower() for checkpoint in checkpoints)
    raw_weights = []
    for checkpoint in checkpoints:
        model_name = checkpoint.model_name.lower()
        model_weight = float(model_weights.get(model_name, 1.0))
        raw_weights.append(model_weight / counts[model_name])
    weights = np.asarray(raw_weights, dtype=np.float64)
    total = float(weights.sum())
    if total <= 0:
        raise ValueError("Resolved checkpoint weights sum to zero.")
    return weights / total


@torch.no_grad()
def predict_checkpoint(
    info: TorchCheckpointInfo,
    frame: pd.DataFrame,
    batch_size: int,
    workers: int,
    tta_mode: str,
    amp: bool,
    device: torch.device,
) -> np.ndarray:
    print(f"Loading {info.model_name} fold={info.fold} from {info.path}")
    checkpoint = torch.load(info.path, map_location=device)
    model = build_torch_model(info.model_name, pretrained=False).to(device)
    model.load_state_dict(checkpoint["model_state"])
    model.eval()

    def run_once(hflip: bool, crop_mode: str) -> np.ndarray:
        dataset = ImageClassificationDataset(
            frame,
            build_eval_transform(info.data_config, hflip=hflip, crop_mode=crop_mode),
            label_col=None,
        )
        loader = make_loader(dataset, batch_size=batch_size, shuffle=False, workers=workers, seed=0)
        probs = []
        for images in loader:
            images = images.to(device, non_blocking=True)
            with torch.amp.autocast("cuda", enabled=amp and device.type == "cuda"):
                logits = model(images)
                prob = torch.softmax(logits, dim=1)
            probs.append(prob.cpu().numpy())
        return np.concatenate(probs, axis=0)

    if tta_mode == "none":
        views = [(False, "center")]
    elif tta_mode == "flip":
        views = [(False, "center"), (True, "center")]
    elif tta_mode == "multicrop":
        crop_modes = ["center", "top_left", "top_right", "bottom_left", "bottom_right"]
        views = [(hflip, crop_mode) for crop_mode in crop_modes for hflip in (False, True)]
    else:
        raise ValueError(f"Unsupported tta_mode: {tta_mode}")

    probs = [run_once(hflip=hflip, crop_mode=crop_mode) for hflip, crop_mode in views]
    mean_probs = np.mean(np.stack(probs, axis=0), axis=0)
    return mean_probs / mean_probs.sum(axis=1, keepdims=True)


def predict_ensemble(
    checkpoints: list[TorchCheckpointInfo],
    frame: pd.DataFrame,
    batch_size: int,
    workers: int,
    tta_mode: str,
    amp: bool,
    model_weights: dict[str, float] | None = None,
) -> np.ndarray:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    all_probs = [
        predict_checkpoint(
            checkpoint,
            frame,
            batch_size=batch_size,
            workers=workers,
            tta_mode=tta_mode,
            amp=amp,
            device=device,
        )
        for checkpoint in checkpoints
    ]
    weights = checkpoint_ensemble_weights(checkpoints, model_weights)
    for checkpoint, weight in zip(checkpoints, weights):
        print(f"Ensemble weight: {checkpoint.model_name} fold={checkpoint.fold} weight={weight:.6f}")
    probs = np.tensordot(weights, np.stack(all_probs, axis=0), axes=(0, 0))
    return probs / probs.sum(axis=1, keepdims=True)


def probabilities_to_frame(df: pd.DataFrame, probs: np.ndarray) -> pd.DataFrame:
    pred_ids = probs.argmax(axis=1)
    output = df.copy()
    output["pred_id"] = pred_ids
    output["pred_label"] = [CLASS_NAMES[idx] for idx in pred_ids]
    for idx in range(NUM_CLASSES):
        output[f"prob_{idx}"] = probs[:, idx]
    return output
