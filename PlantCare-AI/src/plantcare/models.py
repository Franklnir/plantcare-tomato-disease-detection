"""Model definitions: Model A (Custom CNN) and Model B (EfficientNetV2B2)."""

from typing import Tuple
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from plantcare.preprocess import build_augmentation_layer


def build_custom_cnn(
    input_shape: Tuple[int, int, int] = (260, 260, 3),
    num_classes: int = 10,
    dropout_rate: float = 0.3,
    use_augmentation: bool = True,
) -> keras.Model:
    """Model A: 3-block Convolutional Neural Network trained from scratch."""
    inputs = keras.Input(shape=input_shape, dtype="float32", name="image_input")
    x = inputs
    if use_augmentation:
        aug = build_augmentation_layer()
        x = aug(x)

    # Custom CNN internal normalization [0, 255] -> [0, 1]
    x = layers.Rescaling(1.0 / 255.0, name="rescaling")(x)

    # Block 1 (32 filters)
    x = layers.Conv2D(32, (3, 3), padding="same", use_bias=False, kernel_initializer="he_normal", name="conv1")(x)
    x = layers.BatchNormalization(name="bn1")(x)
    x = layers.ReLU(name="relu1")(x)
    x = layers.MaxPooling2D((2, 2), name="pool1")(x)

    # Block 2 (64 filters)
    x = layers.Conv2D(64, (3, 3), padding="same", use_bias=False, kernel_initializer="he_normal", name="conv2")(x)
    x = layers.BatchNormalization(name="bn2")(x)
    x = layers.ReLU(name="relu2")(x)
    x = layers.MaxPooling2D((2, 2), name="pool2")(x)

    # Block 3 (128 filters)
    x = layers.Conv2D(128, (3, 3), padding="same", use_bias=False, kernel_initializer="he_normal", name="conv3")(x)
    x = layers.BatchNormalization(name="bn3")(x)
    x = layers.ReLU(name="relu3")(x)
    x = layers.MaxPooling2D((2, 2), name="pool3")(x)

    # Head
    x = layers.GlobalAveragePooling2D(name="gap")(x)
    x = layers.Dense(128, activation="relu", name="dense128")(x)
    x = layers.Dropout(dropout_rate, name="dropout")(x)
    outputs = layers.Dense(num_classes, activation="softmax", dtype="float32", name="predictions")(x)

    model = keras.Model(inputs=inputs, outputs=outputs, name="plantcare_custom_cnn")
    return model


def build_efficientnetv2b2(
    input_shape: Tuple[int, int, int] = (260, 260, 3),
    num_classes: int = 10,
    dropout_rate: float = 0.3,
    use_augmentation: bool = True,
    weights: str = "imagenet",
) -> Tuple[keras.Model, keras.Model]:
    """Model B: Transfer learning with EfficientNetV2B2."""
    inputs = keras.Input(shape=input_shape, dtype="float32", name="image_input")
    x = inputs
    if use_augmentation:
        aug = build_augmentation_layer()
        x = aug(x)

    base = keras.applications.EfficientNetV2B2(
        include_top=False,
        weights=weights,
        input_shape=input_shape,
        include_preprocessing=True,  # Handles internal [0, 255] normalization
    )
    base.trainable = False

    # Freeze base model during feature extraction (training=False keeps BN in inference mode)
    x = base(x, training=False)
    x = layers.GlobalAveragePooling2D(name="gap")(x)
    x = layers.Dropout(dropout_rate, name="dropout")(x)
    outputs = layers.Dense(num_classes, activation="softmax", dtype="float32", name="predictions")(x)

    model = keras.Model(inputs=inputs, outputs=outputs, name="plantcare_efficientnetv2b2")
    return model, base


def setup_finetuning(
    model: keras.Model,
    base_model: keras.Model,
    unfreeze_last_layers: int = 30,
) -> int:
    """Unfreeze top N layers of base model for fine-tuning while keeping BatchNormalization frozen."""
    base_model.trainable = True
    trainable_count = 0
    total_layers = len(base_model.layers)
    freeze_until = max(0, total_layers - unfreeze_last_layers)

    for i, layer in enumerate(base_model.layers):
        if i < freeze_until:
            layer.trainable = False
        else:
            # Crucial: Keep BatchNormalization layers frozen during fine-tuning
            if isinstance(layer, (layers.BatchNormalization, keras.layers.BatchNormalization)):
                layer.trainable = False
            else:
                layer.trainable = True
                trainable_count += 1

    return trainable_count
