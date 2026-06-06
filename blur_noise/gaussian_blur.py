from __future__ import annotations

import cv2
import numpy as np

from blur_noise.kernel import odd_kernel


def gaussian_blur(image: np.ndarray, kernel_size: int) -> np.ndarray:
    kernel = odd_kernel(kernel_size)
    return cv2.GaussianBlur(image, (kernel, kernel), 0)
