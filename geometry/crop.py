from __future__ import annotations

import random

import numpy as np


def crop_image(image: np.ndarray, width: int, height: int, rng: random.Random) -> np.ndarray:
    image_height, image_width = image.shape[:2]
    crop_width = min(max(1, width), image_width)
    crop_height = min(max(1, height), image_height)
    max_x = max(0, image_width - crop_width)
    max_y = max(0, image_height - crop_height)
    x = rng.randint(0, max_x) if max_x else 0
    y = rng.randint(0, max_y) if max_y else 0
    return image[y : y + crop_height, x : x + crop_width]
