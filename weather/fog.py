from __future__ import annotations

import random

import albumentations as A
import numpy as np


def apply_fog(
    image: np.ndarray,
    probability: float,
    fog_min: float,
    fog_max: float,
    rng: random.Random,
) -> np.ndarray:
    if rng.random() > probability:
        return image.copy()

    lower = max(0.0, min(1.0, fog_min))
    upper = max(0.0, min(1.0, fog_max))
    if lower > upper:
        lower, upper = upper, lower

    transform = A.RandomFog(
        fog_coef_range=(lower, upper),
        alpha_coef=0.08,
        p=1.0,
    )
    return transform(image=image)["image"]
