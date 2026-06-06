from __future__ import annotations

from PySide6.QtWidgets import QCheckBox, QFormLayout, QGroupBox

from ui.group_helpers import (
    PipelineCheckFactory,
    connect_select_all,
    double_spin_box,
)


class ColorGroup(QGroupBox):
    def __init__(self, pipeline_check: PipelineCheckFactory) -> None:
        super().__init__("Color")
        self.setCheckable(True)
        self.setChecked(True)

        form = QFormLayout(self)
        select_all = QCheckBox("Select All")
        form.addRow(select_all)

        self.brightness_check = pipeline_check("Brightness")
        self.brightness_limit_spin = double_spin_box(0.0, 1.0, 0.2, 0.05)
        form.addRow(self.brightness_check)
        form.addRow("Brightness Limit", self.brightness_limit_spin)

        self.contrast_check = pipeline_check("Contrast")
        self.contrast_limit_spin = double_spin_box(0.0, 1.0, 0.2, 0.05)
        form.addRow(self.contrast_check)
        form.addRow("Contrast Limit", self.contrast_limit_spin)

        self.grayscale_check = pipeline_check("Grayscale")
        form.addRow(self.grayscale_check)

        connect_select_all(
            select_all,
            [
                self.brightness_check,
                self.contrast_check,
                self.grayscale_check,
            ],
        )

    def values(self) -> dict[str, float | bool]:
        return {
            "brightness": self.brightness_check.isChecked(),
            "brightness_limit": self.brightness_limit_spin.value(),
            "contrast": self.contrast_check.isChecked(),
            "contrast_limit": self.contrast_limit_spin.value(),
            "grayscale": self.grayscale_check.isChecked(),
        }
