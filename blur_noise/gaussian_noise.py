from __future__ import annotations

import random

import numpy as np


def gaussian_noise(image: np.ndarray, variance: int, rng: random.Random) -> np.ndarray:
    sigma = max(0.0, float(variance)) ** 0.5
    noise_rng = np.random.default_rng(rng.randint(0, 2**32 - 1))
    noise = noise_rng.normal(0.0, sigma, image.shape)
    noisy = image.astype(np.float32) + noise
    return np.clip(noisy, 0, 255).astype(np.uint8)
