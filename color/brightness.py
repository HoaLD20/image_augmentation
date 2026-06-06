from __future__ import annotations

import cv2
import numpy as np


def adjust_brightness(image: np.ndarray, limit: float) -> np.ndarray:
    beta = int(max(-1.0, min(1.0, limit)) * 255)
    return cv2.convertScaleAbs(image, alpha=1.0, beta=beta)
