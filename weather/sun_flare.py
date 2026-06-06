from __future__ import annotations

import random

import cv2
import numpy as np


def apply_sun_flare(
    image: np.ndarray,
    probability: float,
    radius: int,
    rng: random.Random,
) -> np.ndarray:
    if rng.random() > probability:
        return image.copy()

    height, width = image.shape[:2]
    center = (
        rng.randint(max(0, width // 4), max(0, width - 1)),
        rng.randint(0, max(0, height // 2)),
    )
    flare_radius = max(1, radius)
    overlay = image.copy()

    cv2.circle(overlay, center, flare_radius, (255, 245, 210), -1)
    for index in range(1, 4):
        spot_radius = max(4, flare_radius // (index * 4))
        spot_center = (
            min(width - 1, center[0] + rng.randint(-flare_radius, flare_radius)),
            min(height - 1, center[1] + rng.randint(0, flare_radius * 2)),
        )
        cv2.circle(overlay, spot_center, spot_radius, (255, 235, 180), -1)

    alpha = 0.35
    return cv2.addWeighted(overlay, alpha, image, 1.0 - alpha, 0)
