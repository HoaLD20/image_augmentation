from __future__ import annotations

from PySide6.QtWidgets import QCheckBox, QFormLayout, QGroupBox

from ui.group_helpers import (
    PipelineCheckFactory,
    connect_select_all,
    double_spin_box,
    spin_box,
)


class WeatherGroup(QGroupBox):
    def __init__(self, pipeline_check: PipelineCheckFactory) -> None:
        super().__init__("Weather")
        self.setCheckable(True)
        self.setChecked(True)

        form = QFormLayout(self)
        select_all = QCheckBox("Select All")
        form.addRow(select_all)

        self.rain_check = pipeline_check("Rain")
        self.rain_probability_spin = double_spin_box(0.0, 1.0, 0.5, 0.05)
        self.rain_drop_length_spin = spin_box(1, 200, 20)
        form.addRow(self.rain_check)
        form.addRow("Probability", self.rain_probability_spin)
        form.addRow("Drop length", self.rain_drop_length_spin)

        self.fog_check = pipeline_check("Fog")
        self.fog_probability_spin = double_spin_box(0.0, 1.0, 0.5, 0.05)
        self.fog_min_spin = double_spin_box(0.0, 1.0, 0.2, 0.05)
        self.fog_max_spin = double_spin_box(0.0, 1.0, 0.5, 0.05)
        form.addRow(self.fog_check)
        form.addRow("Probability", self.fog_probability_spin)
        form.addRow("Fog min", self.fog_min_spin)
        form.addRow("Fog max", self.fog_max_spin)

        self.shadow_check = pipeline_check("Shadow")
        self.shadow_probability_spin = double_spin_box(0.0, 1.0, 0.5, 0.05)
        self.shadow_min_spin = spin_box(1, 20, 1)
        self.shadow_max_spin = spin_box(1, 20, 2)
        form.addRow(self.shadow_check)
        form.addRow("Probability", self.shadow_probability_spin)
        form.addRow("Shadows min", self.shadow_min_spin)
        form.addRow("Shadows max", self.shadow_max_spin)

        self.sun_flare_check = pipeline_check("Sun flare")
        self.sun_flare_probability_spin = double_spin_box(0.0, 1.0, 0.3, 0.05)
        self.sun_flare_radius_spin = spin_box(1, 1000, 100)
        form.addRow(self.sun_flare_check)
        form.addRow("Probability", self.sun_flare_probability_spin)
        form.addRow("Radius", self.sun_flare_radius_spin)

        connect_select_all(
            select_all,
            [
                self.rain_check,
                self.fog_check,
                self.shadow_check,
                self.sun_flare_check,
            ],
        )

    def values(self) -> dict[str, int | float | bool]:
        shadow_min = self.shadow_min_spin.value()
        shadow_max = self.shadow_max_spin.value()
        if shadow_min > shadow_max:
            shadow_min, shadow_max = shadow_max, shadow_min

        fog_min = self.fog_min_spin.value()
        fog_max = self.fog_max_spin.value()
        if fog_min > fog_max:
            fog_min, fog_max = fog_max, fog_min

        return {
            "rain": self.rain_check.isChecked(),
            "rain_probability": self.rain_probability_spin.value(),
            "rain_drop_length": self.rain_drop_length_spin.value(),
            "fog": self.fog_check.isChecked(),
            "fog_probability": self.fog_probability_spin.value(),
            "fog_min": fog_min,
            "fog_max": fog_max,
            "shadow": self.shadow_check.isChecked(),
            "shadow_probability": self.shadow_probability_spin.value(),
            "shadow_min": shadow_min,
            "shadow_max": shadow_max,
            "sun_flare": self.sun_flare_check.isChecked(),
            "sun_flare_probability": self.sun_flare_probability_spin.value(),
            "sun_flare_radius": self.sun_flare_radius_spin.value(),
        }
