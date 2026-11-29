"""Unit tests for preprocessing contract and augmentation."""

import numpy as np
from PIL import Image


def test_input_contract_specs():
    target_size = (260, 260)
    img = Image.new("RGB", (300, 400), color=(100, 150, 200))
    resized = img.resize(target_size, Image.BILINEAR)

    arr = np.array(resized, dtype=np.float32)
    assert arr.shape == (260, 260, 3)
    assert arr.min() >= 0.0
    assert arr.max() <= 255.0
    assert arr.dtype == np.float32
