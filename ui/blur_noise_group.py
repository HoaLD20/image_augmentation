from __future__ import annotations

from PySide6.QtWidgets import QCheckBox, QFormLayout, QGroupBox

from ui.group_helpers import PipelineCheckFactory, connect_select_all, spin_box


class BlurNoiseGroup(QGroupBox):
    def __init__(self, pipeline_check: PipelineCheckFactory) -> None:
        super().__init__("Blur / Noise")
        self.setCheckable(True)
        self.setChecked(True)

        form = QFormLayout(self)
        select_all = QCheckBox("Select All")
        form.addRow(select_all)

        self.gaussian_blur_check = pipeline_check("Gaussian Blur")
        self.gaussian_blur_kernel_spin = spin_box(1, 99, 5)
        form.addRow(self.gaussian_blur_check)
        form.addRow("Kernel Size", self.gaussian_blur_kernel_spin)

        self.motion_blur_check = pipeline_check("Motion Blur")
        self.motion_blur_kernel_spin = spin_box(1, 99, 7)
        form.addRow(self.motion_blur_check)
        form.addRow("Kernel Size", self.motion_blur_kernel_spin)

        self.gaussian_noise_check = pipeline_check("Gaussian Noise")
        self.gaussian_noise_variance_spin = spin_box(0, 1000, 10)
        form.addRow(self.gaussian_noise_check)
        form.addRow("Variance", self.gaussian_noise_variance_spin)

        connect_select_all(
            select_all,
            [
                self.gaussian_blur_check,
                self.motion_blur_check,
                self.gaussian_noise_check,
            ],
        )

    def values(self) -> dict[str, int | bool]:
        return {
            "gaussian_blur": self.gaussian_blur_check.isChecked(),
            "gaussian_blur_kernel": self.gaussian_blur_kernel_spin.value(),
            "motion_blur": self.motion_blur_check.isChecked(),
            "motion_blur_kernel": self.motion_blur_kernel_spin.value(),
            "gaussian_noise": self.gaussian_noise_check.isChecked(),
            "gaussian_noise_variance": self.gaussian_noise_variance_spin.value(),
        }
