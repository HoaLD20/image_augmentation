from __future__ import annotations

import albumentations as A
import numpy as np


def flip_horizontal(image: np.ndarray) -> np.ndarray:
    return A.HorizontalFlip(p=1.0)(image=image)["image"]


def flip_vertical(image: np.ndarray) -> np.ndarray:
    return A.VerticalFlip(p=1.0)(image=image)["image"]
