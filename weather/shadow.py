from __future__ import annotations

import random

import cv2
import numpy as np


def apply_shadow(
    image: np.ndarray,
    probability: float,
    shadow_min: int,
    shadow_max: int,
    rng: random.Random,
) -> np.ndarray:
    if rng.random() > probability:
        return image.copy()

    count_min = max(1, shadow_min)
    count_max = max(count_min, shadow_max)
    height, width = image.shape[:2]
    mask = np.zeros((height, width), dtype=np.uint8)

    for _ in range(rng.randint(count_min, count_max)):
        polygon = np.array(
            [
                [rng.randint(0, width), rng.randint(0, height)],
                [rng.randint(0, width), rng.randint(0, height)],
                [rng.randint(0, width), rng.randint(0, height)],
                [rng.randint(0, width), rng.randint(0, height)],
            ],
            dtype=np.int32,
        )
        cv2.fillPoly(mask, [polygon], 255)

    shadow = image.astype(np.float32)
    shadow[mask == 255] *= 0.55
    return np.clip(shadow, 0, 255).astype(np.uint8)
