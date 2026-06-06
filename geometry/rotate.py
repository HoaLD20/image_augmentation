from __future__ import annotations

import albumentations as A
import cv2
import numpy as np


def rotate_image(image: np.ndarray, angle: float) -> np.ndarray:
    transform = A.Rotate(
        limit=(angle, angle),
        border_mode=cv2.BORDER_REFLECT_101,
        p=1.0,
    )
    return transform(image=image)["image"]
