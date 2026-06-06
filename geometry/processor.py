from __future__ import annotations

import random
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from PySide6.QtGui import QImage

from blur_noise import gaussian_blur, gaussian_noise, motion_blur
from color import adjust_brightness, adjust_contrast, to_grayscale
from geometry.crop import crop_image
from geometry.flip import flip_horizontal, flip_vertical
from geometry.rotate import rotate_image
from geometry.zoom import zoom_image
from weather import apply_fog, apply_rain, apply_shadow, apply_sun_flare


SUPPORTED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".webp"}


@dataclass(frozen=True)
class GeometryConfig:
    rotate: bool
    angle_min: int
    angle_max: int
    horizontal_flip: bool
    vertical_flip: bool
    zoom: bool
    zoom_min: float
    zoom_max: float
    crop: bool
    crop_width: int
    crop_height: int
    brightness: bool
    brightness_limit: float
    contrast: bool
    contrast_limit: float
    grayscale: bool
    gaussian_blur: bool
    gaussian_blur_kernel: int
    motion_blur: bool
    motion_blur_kernel: int
    gaussian_noise: bool
    gaussian_noise_variance: int
    rain: bool
    rain_probability: float
    rain_drop_length: int
    fog: bool
    fog_probability: float
    fog_min: float
    fog_max: float
    shadow: bool
    shadow_probability: float
    shadow_min: int
    shadow_max: int
    sun_flare: bool
    sun_flare_probability: float
    sun_flare_radius: int
    seed: int
    output_format: str


class GeometryProcessor:
    def load_image(self, image_path: Path) -> np.ndarray:
        image = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError(f"Invalid image: {image_path}")
        return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    def apply(self, image: np.ndarray, config: GeometryConfig, index: int = 0) -> np.ndarray:
        rng = random.Random(config.seed + index)
        result = image.copy()

        if config.rotate:
            angle = rng.uniform(config.angle_min, config.angle_max)
            result = rotate_image(result, angle)

        if config.horizontal_flip:
            result = flip_horizontal(result)

        if config.vertical_flip:
            result = flip_vertical(result)

        if config.zoom:
            factor = rng.uniform(config.zoom_min, config.zoom_max)
            result = zoom_image(result, factor)

        if config.crop:
            result = crop_image(result, config.crop_width, config.crop_height, rng)

        if config.brightness:
            result = adjust_brightness(result, config.brightness_limit)

        if config.contrast:
            result = adjust_contrast(result, config.contrast_limit)

        if config.grayscale:
            result = to_grayscale(result)

        if config.gaussian_blur:
            result = gaussian_blur(result, config.gaussian_blur_kernel)

        if config.motion_blur:
            result = motion_blur(result, config.motion_blur_kernel)

        if config.gaussian_noise:
            result = gaussian_noise(result, config.gaussian_noise_variance, rng)

        if config.rain:
            result = apply_rain(result, config.rain_probability, config.rain_drop_length, rng)

        if config.fog:
            result = apply_fog(result, config.fog_probability, config.fog_min, config.fog_max, rng)

        if config.shadow:
            result = apply_shadow(result, config.shadow_probability, config.shadow_min, config.shadow_max, rng)

        if config.sun_flare:
            result = apply_sun_flare(result, config.sun_flare_probability, config.sun_flare_radius, rng)

        return np.ascontiguousarray(result)

    def save_augmented(
        self,
        image_path: Path,
        output_dir: Path,
        config: GeometryConfig,
        relative_parent: Path | None = None,
    ) -> int:
        source = self.load_image(image_path)
        target_dir = output_dir / relative_parent if relative_parent else output_dir
        target_dir.mkdir(parents=True, exist_ok=True)

        saved_count = 0
        for index, (operation_name, augmented) in enumerate(
            self.apply_enabled_options(source, config),
            start=1,
        ):
            output_path = target_dir / (
                f"{image_path.stem}_{operation_name}_{index:03d}.{config.output_format}"
            )
            self.save_image(augmented, output_path)
            saved_count += 1

        return saved_count

    def apply_enabled_options(
        self,
        image: np.ndarray,
        config: GeometryConfig,
    ) -> list[tuple[str, np.ndarray]]:
        rng = random.Random(config.seed)
        outputs: list[tuple[str, np.ndarray]] = []

        if config.rotate:
            angle = rng.uniform(config.angle_min, config.angle_max)
            outputs.append(("rotate", rotate_image(image.copy(), angle)))

        if config.horizontal_flip:
            outputs.append(("hflip", flip_horizontal(image.copy())))

        if config.vertical_flip:
            outputs.append(("vflip", flip_vertical(image.copy())))

        if config.zoom:
            factor = rng.uniform(config.zoom_min, config.zoom_max)
            outputs.append(("zoom", zoom_image(image.copy(), factor)))

        if config.crop:
            outputs.append(("crop", crop_image(image.copy(), config.crop_width, config.crop_height, rng)))

        if config.brightness:
            outputs.append(("brightness", adjust_brightness(image.copy(), config.brightness_limit)))

        if config.contrast:
            outputs.append(("contrast", adjust_contrast(image.copy(), config.contrast_limit)))

        if config.grayscale:
            outputs.append(("grayscale", to_grayscale(image.copy())))

        if config.gaussian_blur:
            outputs.append(("gaussian_blur", gaussian_blur(image.copy(), config.gaussian_blur_kernel)))

        if config.motion_blur:
            outputs.append(("motion_blur", motion_blur(image.copy(), config.motion_blur_kernel)))

        if config.gaussian_noise:
            outputs.append(("gaussian_noise", gaussian_noise(image.copy(), config.gaussian_noise_variance, rng)))

        if config.rain:
            outputs.append(("rain", apply_rain(image.copy(), config.rain_probability, config.rain_drop_length, rng)))

        if config.fog:
            outputs.append(("fog", apply_fog(image.copy(), config.fog_probability, config.fog_min, config.fog_max, rng)))

        if config.shadow:
            outputs.append(
                (
                    "shadow",
                    apply_shadow(image.copy(), config.shadow_probability, config.shadow_min, config.shadow_max, rng),
                )
            )

        if config.sun_flare:
            outputs.append(
                (
                    "sun_flare",
                    apply_sun_flare(
                        image.copy(),
                        config.sun_flare_probability,
                        config.sun_flare_radius,
                        rng,
                    ),
                )
            )

        return [(name, np.ascontiguousarray(output)) for name, output in outputs]

    def save_image(self, image: np.ndarray, output_path: Path) -> None:
        bgr_image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        if not cv2.imwrite(str(output_path), bgr_image):
            raise ValueError(f"Could not save image: {output_path}")

    def to_qimage(self, image: np.ndarray) -> QImage:
        contiguous = np.ascontiguousarray(image)
        height, width, channels = contiguous.shape
        if channels != 3:
            raise ValueError("Expected RGB image with 3 channels.")

        bytes_per_line = channels * width
        qimage = QImage(
            contiguous.data,
            width,
            height,
            bytes_per_line,
            QImage.Format.Format_RGB888,
        )
        return qimage.copy()
