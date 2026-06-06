from __future__ import annotations

import cv2
import numpy as np


def adjust_contrast(image: np.ndarray, limit: float) -> np.ndarray:
    alpha = 1.0 + max(-1.0, min(1.0, limit))
    return cv2.convertScaleAbs(image, alpha=alpha, beta=0)
