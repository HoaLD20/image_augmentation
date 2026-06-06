from __future__ import annotations

import cv2
import numpy as np


def zoom_image(image: np.ndarray, factor: float) -> np.ndarray:
    if factor <= 0:
        return image

    height, width = image.shape[:2]
    scaled_width = max(1, round(width * factor))
    scaled_height = max(1, round(height * factor))
    scaled = cv2.resize(
        image,
        (scaled_width, scaled_height),
        interpolation=cv2.INTER_LINEAR,
    )

    if factor >= 1:
        x = max(0, (scaled_width - width) // 2)
        y = max(0, (scaled_height - height) // 2)
        return scaled[y : y + height, x : x + width]

    canvas = np.zeros_like(image)
    x = (width - scaled_width) // 2
    y = (height - scaled_height) // 2
    canvas[y : y + scaled_height, x : x + scaled_width] = scaled
    return canvas
