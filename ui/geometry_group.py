from __future__ import annotations

from PySide6.QtWidgets import QCheckBox, QFormLayout, QGroupBox

from ui.group_helpers import (
    PipelineCheckFactory,
    connect_select_all,
    double_spin_box,
    spin_box,
)


class GeometryGroup(QGroupBox):
    def __init__(self, pipeline_check: PipelineCheckFactory) -> None:
        super().__init__("Geometry")
        self.setCheckable(True)
        self.setChecked(True)

        form = QFormLayout(self)
        select_all = QCheckBox("Select All")
        form.addRow(select_all)

        self.rotate_check = pipeline_check("Rotate")
        self.angle_min_spin = spin_box(-180, 180, -15)
        self.angle_max_spin = spin_box(-180, 180, 15)
        form.addRow(self.rotate_check)
        form.addRow("Angle Min", self.angle_min_spin)
        form.addRow("Angle Max", self.angle_max_spin)

        self.horizontal_flip_check = pipeline_check("Horizontal Flip")
        self.vertical_flip_check = pipeline_check("Vertical Flip")
        form.addRow(self.horizontal_flip_check)
        form.addRow(self.vertical_flip_check)

        self.zoom_check = pipeline_check("Zoom")
        self.zoom_min_spin = double_spin_box(0.1, 5.0, 0.8, 0.1)
        self.zoom_max_spin = double_spin_box(0.1, 5.0, 1.2, 0.1)
        form.addRow(self.zoom_check)
        form.addRow("Zoom Min", self.zoom_min_spin)
        form.addRow("Zoom Max", self.zoom_max_spin)

        self.crop_check = pipeline_check("Crop")
        self.crop_width_spin = spin_box(1, 10000, 512)
        self.crop_height_spin = spin_box(1, 10000, 512)
        form.addRow(self.crop_check)
        form.addRow("Crop Width", self.crop_width_spin)
        form.addRow("Crop Height", self.crop_height_spin)

        connect_select_all(
            select_all,
            [
                self.rotate_check,
                self.horizontal_flip_check,
                self.vertical_flip_check,
                self.zoom_check,
                self.crop_check,
            ],
        )

    def values(self) -> dict[str, int | float | bool]:
        angle_min = self.angle_min_spin.value()
        angle_max = self.angle_max_spin.value()
        if angle_min > angle_max:
            angle_min, angle_max = angle_max, angle_min

        zoom_min = self.zoom_min_spin.value()
        zoom_max = self.zoom_max_spin.value()
        if zoom_min > zoom_max:
            zoom_min, zoom_max = zoom_max, zoom_min

        return {
            "rotate": self.rotate_check.isChecked(),
            "angle_min": angle_min,
            "angle_max": angle_max,
            "horizontal_flip": self.horizontal_flip_check.isChecked(),
            "vertical_flip": self.vertical_flip_check.isChecked(),
            "zoom": self.zoom_check.isChecked(),
            "zoom_min": zoom_min,
            "zoom_max": zoom_max,
            "crop": self.crop_check.isChecked(),
            "crop_width": self.crop_width_spin.value(),
            "crop_height": self.crop_height_spin.value(),
        }
