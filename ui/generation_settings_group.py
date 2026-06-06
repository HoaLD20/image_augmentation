from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QFormLayout, QGroupBox

from ui.group_helpers import spin_box


class GenerationSettingsGroup(QGroupBox):
    def __init__(self) -> None:
        super().__init__("Generation Settings")
        form = QFormLayout(self)

        self.random_seed_spin = spin_box(0, 999999, 42)
        self.output_format_combo = QComboBox()
        self.output_format_combo.addItems(["jpg", "png"])

        form.addRow("Random Seed", self.random_seed_spin)
        form.addRow("Output Format", self.output_format_combo)

    def values(self) -> dict[str, int | str]:
        return {
            "seed": self.random_seed_spin.value(),
            "output_format": self.output_format_combo.currentText(),
        }
