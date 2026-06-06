from __future__ import annotations

from collections.abc import Callable

from PySide6.QtWidgets import QCheckBox, QDoubleSpinBox, QSpinBox


PipelineCheckFactory = Callable[[str], QCheckBox]


def spin_box(minimum: int, maximum: int, value: int) -> QSpinBox:
    widget = QSpinBox()
    widget.setRange(minimum, maximum)
    widget.setValue(value)
    return widget


def double_spin_box(
    minimum: float,
    maximum: float,
    value: float,
    step: float,
) -> QDoubleSpinBox:
    widget = QDoubleSpinBox()
    widget.setRange(minimum, maximum)
    widget.setSingleStep(step)
    widget.setDecimals(2)
    widget.setValue(value)
    return widget


def connect_select_all(select_all: QCheckBox, checkboxes: list[QCheckBox]) -> None:
    select_all.toggled.connect(lambda checked: set_group_checked(checkboxes, checked))


def set_group_checked(checkboxes: list[QCheckBox], checked: bool) -> None:
    for checkbox in checkboxes:
        checkbox.setChecked(checked)
