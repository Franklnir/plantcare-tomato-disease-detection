"""Input contract and tf.data preprocessing pipeline for PlantCare-AI."""

from pathlib import Path
from typing import List, Tuple
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers


def build_augmentation_layer() -> keras.Sequential:
    """Build training-only augmentation layer. Inactive during inference/testing."""
    return keras.Sequential([
        layers.RandomFlip("horizontal_and_vertical", name="aug_flip"),
        layers.RandomRotation(0.05, fill_mode="reflect", name="aug_rotation"),
        layers.RandomZoom(0.05, fill_mode="reflect", name="aug_zoom"),
        layers.RandomContrast(0.1, name="aug_contrast"),
    ], name="training_augmentation")


def load_and_preprocess_image(image_path: tf.Tensor, target_size: Tuple[int, int] = (260, 260)) -> tf.Tensor:
    """Read file, decode JPEG/PNG, convert to RGB, resize to target_size float32 in [0, 255]."""
    raw = tf.io.read_file(image_path)
    img = tf.io.decode_image(raw, channels=3, expand_animations=False)
    img = tf.image.resize(img, target_size, method="bilinear")
    img = tf.cast(img, tf.float32)
    return img


def create_dataset(
    image_paths: List[str],
    labels: List[int],
    batch_size: int = 16,
    is_training: bool = False,
    shuffle_buffer: int = 1024,
    seed: int = 42,
    target_size: Tuple[int, int] = (260, 260),
) -> tf.data.Dataset:
    """Create optimized tf.data.Dataset pipeline."""
    paths_ds = tf.data.Dataset.from_tensor_slices(image_paths)
    labels_ds = tf.data.Dataset.from_tensor_slices(labels)
    ds = tf.data.Dataset.zip((paths_ds, labels_ds))

    def _map_fn(path, label):
        img = load_and_preprocess_image(path, target_size)
        return img, label

    if is_training:
        ds = ds.shuffle(buffer_size=min(len(image_paths), shuffle_buffer), seed=seed, reshuffle_each_iteration=True)

    ds = ds.map(_map_fn, num_parallel_calls=tf.data.AUTOTUNE)
    ds = ds.batch(batch_size, drop_remainder=False)
    ds = ds.prefetch(buffer_size=tf.data.AUTOTUNE)
    return ds
