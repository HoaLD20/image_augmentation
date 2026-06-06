from __future__ import annotations

import random

import albumentations as A
import numpy as np


def apply_rain(image: np.ndarray, probability: float, drop_length: int, rng: random.Random) -> np.ndarray:
    if rng.random() > probability:
        return image.copy()

    transform = A.RandomRain(
        slant_range=(-10, 10),
        drop_length=max(1, drop_length),
        drop_width=1,
        drop_color=(200, 200, 200),
        blur_value=3,
        brightness_coefficient=0.8,
        rain_type="default",
        p=1.0,
    )
    return transform(image=image)["image"]
