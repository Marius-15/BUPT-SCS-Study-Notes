from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import tensorflow as tf
from tensorflow.keras import layers

from src.config import NUM_CLASSES


@dataclass(frozen=True)
class ModelSpec:
    constructor: Callable
    preprocess: Callable
    default_image_size: int
    kwargs: dict


def _efficientnet_v2_spec(constructor: Callable, image_size: int) -> ModelSpec:
    return ModelSpec(
        constructor=constructor,
        preprocess=tf.keras.applications.efficientnet_v2.preprocess_input,
        default_image_size=image_size,
        kwargs={"include_preprocessing": False},
    )


MODEL_SPECS = {
    "efficientnetv2b0": _efficientnet_v2_spec(tf.keras.applications.EfficientNetV2B0, 150),
    "efficientnetv2b1": _efficientnet_v2_spec(tf.keras.applications.EfficientNetV2B1, 150),
    "efficientnetv2b2": _efficientnet_v2_spec(tf.keras.applications.EfficientNetV2B2, 150),
    "efficientnetv2s": _efficientnet_v2_spec(tf.keras.applications.EfficientNetV2S, 150),
    "convnexttiny": ModelSpec(
        constructor=tf.keras.applications.ConvNeXtTiny,
        preprocess=tf.keras.applications.convnext.preprocess_input,
        default_image_size=150,
        kwargs={"include_preprocessing": False},
    ),
    "densenet121": ModelSpec(
        constructor=tf.keras.applications.DenseNet121,
        preprocess=tf.keras.applications.densenet.preprocess_input,
        default_image_size=150,
        kwargs={},
    ),
    "resnet50v2": ModelSpec(
        constructor=tf.keras.applications.ResNet50V2,
        preprocess=tf.keras.applications.resnet_v2.preprocess_input,
        default_image_size=150,
        kwargs={},
    ),
}


def available_models() -> list[str]:
    return sorted(MODEL_SPECS)


def build_augmentation() -> tf.keras.Sequential:
    return tf.keras.Sequential(
        [
            layers.RandomFlip("horizontal"),
            layers.RandomRotation(0.06),
            layers.RandomZoom(height_factor=(-0.10, 0.10), width_factor=(-0.10, 0.10)),
            layers.RandomTranslation(height_factor=0.06, width_factor=0.06),
            layers.RandomContrast(0.12),
        ],
        name="augmentation",
    )


def build_model(
    model_name: str,
    image_size: int | None = None,
    weights: str | None = "imagenet",
    dropout: float = 0.30,
    use_augmentation: bool = True,
) -> tf.keras.Model:
    model_name = model_name.lower()
    if model_name not in MODEL_SPECS:
        raise ValueError(f"Unknown model '{model_name}'. Available: {', '.join(available_models())}")

    spec = MODEL_SPECS[model_name]
    image_size = image_size or spec.default_image_size

    inputs = layers.Input(shape=(image_size, image_size, 3), name="image")
    x = build_augmentation()(inputs) if use_augmentation else inputs
    x = layers.Lambda(spec.preprocess, name=f"{model_name}_preprocess")(x)

    backbone = spec.constructor(
        include_top=False,
        weights=weights,
        input_shape=(image_size, image_size, 3),
        pooling=None,
        **spec.kwargs,
    )
    backbone.trainable = False

    x = backbone(x, training=False)
    x = layers.GlobalAveragePooling2D(name="avg_pool")(x)
    x = layers.Dropout(dropout, name="dropout")(x)
    outputs = layers.Dense(NUM_CLASSES, activation="softmax", dtype="float32", name="predictions")(x)
    return tf.keras.Model(inputs, outputs, name=f"{model_name}_classifier")


def get_backbone(model: tf.keras.Model, model_name: str) -> tf.keras.Model:
    for layer in model.layers:
        if isinstance(layer, tf.keras.Model) and layer.name != "augmentation":
            return layer
    raise ValueError(f"No backbone model found inside {model.name} for '{model_name}'.")


def set_backbone_trainable(model: tf.keras.Model, model_name: str, trainable_fraction: float) -> int:
    backbone = get_backbone(model, model_name)
    backbone.trainable = True
    layers_to_train = max(1, int(len(backbone.layers) * trainable_fraction))
    freeze_until = len(backbone.layers) - layers_to_train
    for layer in backbone.layers[:freeze_until]:
        layer.trainable = False
    for layer in backbone.layers[freeze_until:]:
        layer.trainable = True
    return layers_to_train


def compile_model(
    model: tf.keras.Model,
    learning_rate: float,
    weight_decay: float,
    label_smoothing: float,
) -> None:
    optimizer = tf.keras.optimizers.AdamW(learning_rate=learning_rate, weight_decay=weight_decay)
    loss = tf.keras.losses.CategoricalCrossentropy(label_smoothing=label_smoothing)
    model.compile(
        optimizer=optimizer,
        loss=loss,
        metrics=[tf.keras.metrics.CategoricalAccuracy(name="accuracy")],
    )
