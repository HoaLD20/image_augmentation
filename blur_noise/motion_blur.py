from __future__ import annotations

import cv2
import numpy as np

from blur_noise.kernel import odd_kernel


def motion_blur(image: np.ndarray, kernel_size: int) -> np.ndarray:
    kernel = odd_kernel(kernel_size)
    matrix = np.zeros((kernel, kernel), dtype=np.float32)
    matrix[kernel // 2, :] = 1.0 / kernel
    return cv2.filter2D(image, -1, matrix)
