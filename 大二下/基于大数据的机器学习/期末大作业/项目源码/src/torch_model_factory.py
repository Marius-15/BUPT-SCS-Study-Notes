from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import timm
import torch
from timm.data import resolve_model_data_config
from torch import nn
from torchvision.models import (
    ConvNeXt_Small_Weights,
    ConvNeXt_Tiny_Weights,
    EfficientNet_V2_M_Weights,
    EfficientNet_V2_S_Weights,
    convnext_small,
    convnext_tiny,
    efficientnet_v2_m,
    efficientnet_v2_s,
)

from src.config import NUM_CLASSES


DEFAULT_TORCH_MODELS = [
    "tv_efficientnet_v2_s",
    "tv_convnext_tiny",
]

STRONG_TORCH_MODELS = [
    "tv_efficientnet_v2_s",
    "tv_convnext_tiny",
    "tv_convnext_small",
]


@dataclass(frozen=True)
class TorchvisionModelSpec:
    builder: Callable[..., nn.Module]
    weights_enum: object
    data_config: dict[str, object]


TORCHVISION_MODELS: dict[str, TorchvisionModelSpec] = {
    "tv_efficientnet_v2_s": TorchvisionModelSpec(
        builder=efficientnet_v2_s,
        weights_enum=EfficientNet_V2_S_Weights.DEFAULT,
        data_config={
            "input_size": (3, 224, 224),
            "interpolation": "bilinear",
            "mean": (0.485, 0.456, 0.406),
            "std": (0.229, 0.224, 0.225),
            "crop_pct": 0.95,
            "crop_mode": "center",
        },
    ),
    "tv_convnext_tiny": TorchvisionModelSpec(
        builder=convnext_tiny,
        weights_enum=ConvNeXt_Tiny_Weights.DEFAULT,
        data_config={
            "input_size": (3, 224, 224),
            "interpolation": "bilinear",
            "mean": (0.485, 0.456, 0.406),
            "std": (0.229, 0.224, 0.225),
            "crop_pct": 0.95,
            "crop_mode": "center",
        },
    ),
    "tv_convnext_small": TorchvisionModelSpec(
        builder=convnext_small,
        weights_enum=ConvNeXt_Small_Weights.DEFAULT,
        data_config={
            "input_size": (3, 224, 224),
            "interpolation": "bilinear",
            "mean": (0.485, 0.456, 0.406),
            "std": (0.229, 0.224, 0.225),
            "crop_pct": 0.95,
            "crop_mode": "center",
        },
    ),
    "tv_efficientnet_v2_m": TorchvisionModelSpec(
        builder=efficientnet_v2_m,
        weights_enum=EfficientNet_V2_M_Weights.DEFAULT,
        data_config={
            "input_size": (3, 224, 224),
            "interpolation": "bilinear",
            "mean": (0.485, 0.456, 0.406),
            "std": (0.229, 0.224, 0.225),
            "crop_pct": 0.95,
            "crop_mode": "center",
        },
    ),
}


def _replace_classifier(model: nn.Module, num_classes: int) -> nn.Module:
    if hasattr(model, "classifier"):
        classifier = model.classifier
        if isinstance(classifier, nn.Sequential):
            last_layer = classifier[-1]
            if isinstance(last_layer, nn.Linear):
                classifier[-1] = nn.Linear(last_layer.in_features, num_classes)
                return model
        if isinstance(classifier, nn.Linear):
            model.classifier = nn.Linear(classifier.in_features, num_classes)
            return model
    if hasattr(model, "fc") and isinstance(model.fc, nn.Linear):
        model.fc = nn.Linear(model.fc.in_features, num_classes)
        return model
    raise ValueError(f"Unable to replace classifier head for model type: {type(model)!r}")


def _attach_data_config(model: nn.Module, data_config: dict[str, object]) -> nn.Module:
    model._codex_data_config = dict(data_config)
    return model


def _build_torchvision_model(model_name: str, pretrained: bool = True) -> nn.Module:
    spec = TORCHVISION_MODELS[model_name]
    weights = spec.weights_enum if pretrained else None
    model = spec.builder(weights=weights)
    model = _replace_classifier(model, NUM_CLASSES)
    return _attach_data_config(model, spec.data_config)


def build_torch_model(model_name: str, pretrained: bool = True) -> nn.Module:
    if model_name in TORCHVISION_MODELS:
        return _build_torchvision_model(model_name, pretrained=pretrained)
    try:
        return timm.create_model(model_name, pretrained=pretrained, num_classes=NUM_CLASSES)
    except Exception as exc:
        if pretrained:
            raise RuntimeError(
                f"Failed to load pretrained weights for '{model_name}'. "
                "If the server cannot reach the model host, prefer the built-in stable defaults "
                "'tv_efficientnet_v2_s' and 'tv_convnext_tiny', or rerun with --no-pretrained."
            ) from exc
        raise


def get_model_data_config(model: nn.Module, image_size: int | None = None) -> dict[str, object]:
    if hasattr(model, "_codex_data_config"):
        data_config = dict(model._codex_data_config)
    else:
        data_config = dict(resolve_model_data_config(model))
    if image_size is not None and image_size > 0:
        channels = int(data_config.get("input_size", (3, image_size, image_size))[0])
        data_config["input_size"] = (channels, image_size, image_size)
    return data_config


def get_model_image_size(model: nn.Module, image_size: int | None = None) -> int:
    data_config = get_model_data_config(model, image_size=image_size)
    return int(data_config["input_size"][-1])


def freeze_backbone(model: nn.Module) -> None:
    for param in model.parameters():
        param.requires_grad = False

    classifier = model.get_classifier() if hasattr(model, "get_classifier") else None
    if classifier is not None:
        for param in classifier.parameters():
            param.requires_grad = True
        return

    for name, param in model.named_parameters():
        if any(key in name.lower() for key in ["head", "classifier", "fc"]):
            param.requires_grad = True


def unfreeze_all(model: nn.Module) -> None:
    for param in model.parameters():
        param.requires_grad = True


def trainable_parameters(model: nn.Module):
    return [param for param in model.parameters() if param.requires_grad]


def count_trainable(model: nn.Module) -> int:
    return sum(param.numel() for param in model.parameters() if param.requires_grad)
