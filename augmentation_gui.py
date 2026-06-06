from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from PySide6.QtCore import QObject, Qt, QThread, Signal
from PySide6.QtGui import QAction, QBrush, QColor, QImage, QImageReader, QPen, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFileDialog,
    QFrame,
    QGraphicsScene,
    QGraphicsView,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QSplitter,
    QStatusBar,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from geometry import GeometryConfig, GeometryProcessor, SUPPORTED_IMAGE_EXTENSIONS
from ui.blur_noise_group import BlurNoiseGroup
from ui.color_group import ColorGroup
from ui.generation_settings_group import GenerationSettingsGroup
from ui.geometry_group import GeometryGroup
from ui.weather_group import WeatherGroup

IMAGE_FILTER = "Images (*.jpg *.jpeg *.png *.bmp *.tiff *.webp)"


class PreviewView(QGraphicsView):
    def __init__(self, title: str) -> None:
        super().__init__()
        self.setMinimumHeight(210)
        self.setScene(QGraphicsScene(self))
        self.setRenderHints(self.renderHints())
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setObjectName("previewView")
        self._build_placeholder(title)

    def _build_placeholder(self, title: str) -> None:
        scene = self.scene()
        if scene is None:
            return

        scene.setSceneRect(0, 0, 560, 360)
        scene.addRect(0, 0, 560, 360, QPen(QColor("#2b3442")), QBrush(QColor("#111820")))
        scene.addText(title).setDefaultTextColor(QColor("#e9eef5"))
        hint = scene.addText("No image loaded")
        hint.setDefaultTextColor(QColor("#7f8b99"))
        hint.setPos(220, 190)

    def set_image(self, image: QImage) -> None:
        scene = self.scene()
        if scene is None:
            return

        scene.clear()
        pixmap = QPixmap.fromImage(image)
        item = scene.addPixmap(pixmap)
        scene.setSceneRect(item.boundingRect())
        self.fitInView(scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)


class DatasetWorker(QObject):
    progress = Signal(str)
    finished = Signal(int)
    error = Signal(str)

    def __init__(
        self,
        image_paths: list[Path],
        input_root: Path | None,
        output_dir: Path,
        config: GeometryConfig,
    ) -> None:
        super().__init__()
        self.image_paths = image_paths
        self.input_root = input_root
        self.output_dir = output_dir
        self.config = config
        self.processor = GeometryProcessor()

    def run(self) -> None:
        try:
            saved_count = 0
            for image_path in self.image_paths:
                relative_parent = self._relative_parent(image_path)
                self.progress.emit(f"Generating: {image_path.name}")
                saved_count += self.processor.save_augmented(
                    image_path=image_path,
                    output_dir=self.output_dir,
                    config=self.config,
                    relative_parent=relative_parent,
                )
            self.finished.emit(saved_count)
        except Exception as exc:
            self.error.emit(str(exc))

    def _relative_parent(self, image_path: Path) -> Path | None:
        if self.input_root is None:
            return None

        try:
            relative_path = image_path.parent.relative_to(self.input_root)
        except ValueError:
            return None
        return None if str(relative_path) == "." else relative_path


class Augmentation(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.pipeline_toggles: list[tuple[str, QCheckBox]] = []
        self.processor = GeometryProcessor()
        self.current_image: np.ndarray | None = None
        self.current_image_path: Path | None = None
        self.last_detected_input_path: Path | None = None
        self.dataset_thread: QThread | None = None
        self.dataset_worker: DatasetWorker | None = None
        self.setWindowTitle("Augment Studio")
        self.resize(1600, 900)
        self.setMinimumSize(1280, 720)

        self._build_menus()
        self._build_toolbar()
        self._build_workspace()
        self._build_status_bar()
        self._apply_theme()
        self._update_pipeline()

    def _build_menus(self) -> None:
        menu_bar = self.menuBar()

        file_menu = menu_bar.addMenu("File")
        open_image = QAction("Open Image", self)
        open_image.triggered.connect(self._browse_image)
        open_folder = QAction("Open Folder", self)
        open_folder.triggered.connect(self._browse_input_folder)
        output_folder = QAction("Select Output Folder", self)
        output_folder.triggered.connect(self._browse_output_folder)
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addActions([open_image, open_folder, output_folder])
        file_menu.addSeparator()
        file_menu.addAction(exit_action)

        pipeline_menu = menu_bar.addMenu("Pipeline")
        pipeline_menu.addAction("Save Configuration", self._save_config_requested)
        pipeline_menu.addAction("Load Configuration", self._load_config_requested)

        help_menu = menu_bar.addMenu("Help")
        help_menu.addAction("About", self._about_requested)

    def _build_toolbar(self) -> None:
        toolbar = QToolBar("Main Toolbar")
        toolbar.setMovable(False)
        toolbar.setIconSize(self.iconSize())
        self.addToolBar(toolbar)

        toolbar.addAction("Open Image", self._browse_image)
        toolbar.addAction("Open Folder", self._browse_input_folder)
        toolbar.addAction("Output", self._browse_output_folder)
        toolbar.addSeparator()

    def _build_workspace(self) -> None:
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self._build_left_panel())
        splitter.addWidget(self._build_center_panel())
        splitter.addWidget(self._build_right_panel())
        splitter.setSizes([300, 1000, 300])
        splitter.setCollapsible(0, False)
        splitter.setCollapsible(1, False)
        splitter.setCollapsible(2, False)
        self.setCentralWidget(splitter)

    def _build_left_panel(self) -> QWidget:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumWidth(260)
        scroll.setObjectName("sidePanel")

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(14)
        layout.addWidget(self._build_input_section())
        self.geometry_group = GeometryGroup(self._pipeline_check)
        self.color_group = ColorGroup(self._pipeline_check)
        self.blur_noise_group = BlurNoiseGroup(self._pipeline_check)
        self.weather_group = WeatherGroup(self._pipeline_check)
        self.generation_settings_group = GenerationSettingsGroup()
        layout.addWidget(self.geometry_group)
        layout.addWidget(self.color_group)
        layout.addWidget(self.blur_noise_group)
        layout.addWidget(self.weather_group)
        layout.addWidget(self.generation_settings_group)
        layout.addStretch()

        scroll.setWidget(content)
        return scroll

    def _build_input_section(self) -> QGroupBox:
        group = QGroupBox("Input")
        layout = QVBoxLayout(group)

        self.single_image_radio = QRadioButton("Single Image")
        self.folder_radio = QRadioButton("Folder")
        self.single_image_radio.setChecked(True)
        mode_layout = QHBoxLayout()
        mode_layout.addWidget(self.single_image_radio)
        mode_layout.addWidget(self.folder_radio)
        layout.addLayout(mode_layout)

        self.input_path_edit = self._path_edit("Selected Path")
        self.input_path_edit.editingFinished.connect(self._input_path_changed_by_user)
        self.input_path_edit.returnPressed.connect(self._input_path_changed_by_user)
        input_browse = QPushButton("Browse")
        input_browse.clicked.connect(self._browse_input)
        layout.addWidget(QLabel("Input"))
        layout.addLayout(self._path_row(self.input_path_edit, input_browse))

        self.output_path_edit = self._path_edit("Output Folder")
        output_browse = QPushButton("Browse")
        output_browse.clicked.connect(self._browse_output_folder)
        layout.addWidget(QLabel("Output"))
        layout.addLayout(self._path_row(self.output_path_edit, output_browse))
        return group

    def _build_center_panel(self) -> QWidget:
        center = QWidget()
        center.setObjectName("centerPanel")
        layout = QVBoxLayout(center)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(14)

        title_row = QHBoxLayout()
        title_row.addWidget(QLabel("Original Image"))
        title_row.addStretch()
        title_row.addWidget(QLabel("Augmented Preview"))
        layout.addLayout(title_row)

        preview_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.original_view = PreviewView("Original Image")
        self.augmented_view = PreviewView("Augmented Preview")
        preview_splitter.addWidget(self.original_view)
        preview_splitter.addWidget(self.augmented_view)
        preview_splitter.setSizes([500, 500])
        preview_splitter.setMaximumHeight(320)
        layout.addWidget(preview_splitter, stretch=2)

        info_group = QGroupBox("Image Info")
        info_layout = QVBoxLayout(info_group)
        self.image_info_text = QPlainTextEdit()
        self.image_info_text.setReadOnly(True)
        self.image_info_text.setPlainText("No image loaded")
        self.image_info_text.setMinimumHeight(220)
        info_layout.addWidget(self.image_info_text)
        layout.addWidget(info_group, stretch=3)
        return center

    def _build_right_panel(self) -> QWidget:
        panel = QWidget()
        panel.setMinimumWidth(260)
        panel.setObjectName("sidePanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(14)

        pipeline_group = QGroupBox("Pipeline")
        pipeline_layout = QVBoxLayout(pipeline_group)
        self.pipeline_list = QListWidget()
        self.pipeline_list.setMinimumHeight(220)
        pipeline_layout.addWidget(self.pipeline_list)
        layout.addWidget(pipeline_group)

        preview_group = QGroupBox("Preview Controls")
        preview_layout = QVBoxLayout(preview_group)
        preview_button = QPushButton("Generate Preview")
        preview_button.clicked.connect(self._preview_requested)
        reset_button = QPushButton("Reset")
        reset_button.clicked.connect(self._reset_preview)
        preview_layout.addWidget(preview_button)
        preview_layout.addWidget(reset_button)
        layout.addWidget(preview_group)

        generation_group = QGroupBox("Generation")
        generation_layout = QVBoxLayout(generation_group)
        generate_button = QPushButton("GENERATE DATASET")
        generate_button.setObjectName("primaryButton")
        generate_button.setMinimumHeight(52)
        generate_button.clicked.connect(self._generate_dataset_requested)
        generation_layout.addWidget(generate_button)
        layout.addWidget(generation_group)
        layout.addStretch()
        return panel

    def _build_status_bar(self) -> None:
        status = QStatusBar()
        status.showMessage("Ready")
        self.setStatusBar(status)

    def _path_edit(self, placeholder: str) -> QLineEdit:
        line_edit = QLineEdit()
        line_edit.setPlaceholderText(placeholder)
        return line_edit

    def _path_row(self, line_edit: QLineEdit, button: QPushButton) -> QHBoxLayout:
        layout = QHBoxLayout()
        layout.addWidget(line_edit, stretch=1)
        layout.addWidget(button)
        return layout

    def _pipeline_check(self, label: str) -> QCheckBox:
        checkbox = QCheckBox(label)
        checkbox.toggled.connect(self._update_pipeline)
        self.pipeline_toggles.append((label, checkbox))
        return checkbox

    def _browse_input(self) -> None:
        if self.folder_radio.isChecked():
            self._browse_input_folder()
        else:
            self._browse_image()

    def _browse_image(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Open Image", str(Path.cwd()), IMAGE_FILTER)
        if not path:
            return
        self.single_image_radio.setChecked(True)
        self.input_path_edit.setText(path)
        self.last_detected_input_path = Path(path)
        self.output_path_edit.setText(str(Path(path).parent))
        self._load_current_image(Path(path))
        self.statusBar().showMessage(f"Image Loaded: {Path(path).name}")

    def _browse_input_folder(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Open Folder", str(Path.cwd()))
        if not path:
            return
        self.folder_radio.setChecked(True)
        self.input_path_edit.setText(path)
        self.last_detected_input_path = Path(path)
        self.current_image = None
        self.current_image_path = None
        self.image_info_text.setPlainText("Folder selected. Generate Preview to inspect the first supported image.")
        self.statusBar().showMessage(f"Folder Loaded: {Path(path).name}")

    def _browse_output_folder(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Select Output Folder", str(Path.cwd()))
        if not path:
            return
        self.output_path_edit.setText(path)
        self.statusBar().showMessage(f"Output Folder: {path}")

    def _input_path_changed_by_user(self) -> None:
        input_text = self.input_path_edit.text().strip().strip('"')
        if not input_text:
            self.current_image = None
            self.current_image_path = None
            self.last_detected_input_path = None
            self.image_info_text.setPlainText("No image loaded")
            self.statusBar().showMessage("Ready")
            return

        input_path = Path(input_text)
        self.input_path_edit.setText(str(input_path))
        if self.last_detected_input_path == input_path:
            return
        self.last_detected_input_path = input_path

        if input_path.is_file() and input_path.suffix.lower() in SUPPORTED_IMAGE_EXTENSIONS:
            self.single_image_radio.setChecked(True)
            self.output_path_edit.setText(str(input_path.parent))
            self._load_current_image(input_path)
            self.statusBar().showMessage(f"Image Loaded: {input_path.name}")
            return

        if input_path.is_dir():
            self.folder_radio.setChecked(True)
            self.output_path_edit.setText(str(input_path))
            image_paths = self._image_paths_from_folder(input_path)
            self.current_image = None
            self.current_image_path = None
            if image_paths:
                self._load_current_image(image_paths[0])
                self.statusBar().showMessage(f"Folder Loaded: {input_path.name}; previewing {image_paths[0].name}")
            else:
                self.image_info_text.setPlainText("Folder selected. No supported images found.")
                self.statusBar().showMessage(f"Folder Loaded: {input_path.name}")
            return

        self.current_image = None
        self.current_image_path = None
        self.image_info_text.setPlainText("Input path not found or unsupported.")
        self.statusBar().showMessage("Input path not found or unsupported")

    def _update_pipeline(self) -> None:
        if not hasattr(self, "pipeline_list"):
            return

        self.pipeline_list.clear()
        active_steps = [
            label for label, checkbox in self.pipeline_toggles if checkbox.isChecked()
        ]
        if not active_steps:
            self.pipeline_list.addItem("No active augmentations")
            return

        for index, label in enumerate(active_steps, start=1):
            self.pipeline_list.addItem(f"{index} {label}")

    def _preview_requested(self) -> None:
        image = self._ensure_preview_image()
        if image is None:
            return

        try:
            preview = self.processor.apply(image, self._geometry_config(), index=1)
        except Exception as exc:
            self._show_error("Preview failed", str(exc))
            return

        self.augmented_view.set_image(self.processor.to_qimage(preview))
        self.statusBar().showMessage("Preview Generated")

    def _reset_preview(self) -> None:
        if self.current_image is None:
            self.statusBar().showMessage("No image loaded")
            return
        self.augmented_view.set_image(self.processor.to_qimage(self.current_image))
        self.statusBar().showMessage("Preview reset")

    def _fit_preview(self) -> None:
        for view in (self.original_view, self.augmented_view):
            scene = view.scene()
            if scene is not None:
                view.fitInView(scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)
        self.statusBar().showMessage("Fit to window")

    def _save_config_requested(self) -> None:
        self.statusBar().showMessage("Save configuration requested")

    def _load_config_requested(self) -> None:
        self.statusBar().showMessage("Load configuration requested")

    def _generate_dataset_requested(self) -> None:
        if self.dataset_thread is not None and self.dataset_thread.isRunning():
            self.statusBar().showMessage("Dataset generation already running")
            return

        try:
            input_path, output_dir, image_paths, input_root = self._generation_paths()
            config = self._geometry_config()
            if not self._has_enabled_augmentation_option(config):
                raise ValueError("Please enable at least one augmentation option before generating.")
        except Exception as exc:
            self._show_error("Cannot generate dataset", str(exc))
            return

        self.dataset_thread = QThread(self)
        self.dataset_worker = DatasetWorker(
            image_paths=image_paths,
            input_root=input_root,
            output_dir=output_dir,
            config=config,
        )
        self.dataset_worker.moveToThread(self.dataset_thread)
        self.dataset_thread.started.connect(self.dataset_worker.run)
        self.dataset_worker.progress.connect(self.statusBar().showMessage)
        self.dataset_worker.finished.connect(self._dataset_finished)
        self.dataset_worker.error.connect(self._dataset_failed)
        self.dataset_worker.finished.connect(self.dataset_thread.quit)
        self.dataset_worker.error.connect(self.dataset_thread.quit)
        self.dataset_thread.finished.connect(self.dataset_worker.deleteLater)
        self.dataset_thread.finished.connect(self.dataset_thread.deleteLater)
        self.dataset_thread.finished.connect(self._clear_dataset_worker)
        self.dataset_thread.start()
        self.statusBar().showMessage(f"Generating Dataset: {input_path}")

    def _load_current_image(self, image_path: Path) -> bool:
        try:
            image = self.processor.load_image(image_path)
        except Exception as exc:
            self._show_error("Invalid image", str(exc))
            return False

        self.current_image = image
        self.current_image_path = image_path
        qimage = self.processor.to_qimage(image)
        self.original_view.set_image(qimage)
        self.augmented_view.set_image(qimage)
        self._update_image_info(image_path, image)
        return True

    def _ensure_preview_image(self) -> np.ndarray | None:
        input_text = self.input_path_edit.text().strip()
        if not input_text:
            self._show_error("No input selected", "Please select or paste an input path.")
            return None

        input_path = Path(input_text)
        if self.folder_radio.isChecked():
            image_paths = self._image_paths_from_folder(input_path)
            if not image_paths:
                self._show_error("No image selected", "The selected folder does not contain supported images.")
                return None
            input_path = image_paths[0]

        if self.current_image is None or self.current_image_path != input_path:
            if not self._load_current_image(input_path):
                return None

        return self.current_image

    def _geometry_config(self) -> GeometryConfig:
        geometry_values = self.geometry_group.values()
        color_values = self.color_group.values()
        blur_noise_values = self.blur_noise_group.values()
        weather_values = self.weather_group.values()
        generation_values = self.generation_settings_group.values()
        return GeometryConfig(
            **geometry_values,
            **color_values,
            **blur_noise_values,
            **weather_values,
            **generation_values,
        )

    def _has_enabled_augmentation_option(self, config: GeometryConfig) -> bool:
        return any(
            [
                config.rotate,
                config.horizontal_flip,
                config.vertical_flip,
                config.zoom,
                config.crop,
                config.brightness,
                config.contrast,
                config.grayscale,
                config.gaussian_blur,
                config.motion_blur,
                config.gaussian_noise,
                config.rain,
                config.fog,
                config.shadow,
                config.sun_flare,
            ]
        )

    def _generation_paths(self) -> tuple[Path, Path, list[Path], Path | None]:
        input_text = self.input_path_edit.text().strip()
        output_text = self.output_path_edit.text().strip()
        if not input_text:
            raise ValueError("Please select or paste an input path.")
        if not output_text:
            raise ValueError("Please select or paste an output folder.")

        input_path = Path(input_text)
        output_dir = Path(output_text)
        output_dir.mkdir(parents=True, exist_ok=True)
        if not output_dir.is_dir():
            raise ValueError("Output path is not a folder.")

        if self.single_image_radio.isChecked():
            if not input_path.is_file():
                raise ValueError("Input image path does not exist.")
            if input_path.suffix.lower() not in SUPPORTED_IMAGE_EXTENSIONS:
                raise ValueError("Input image format is not supported.")
            return input_path, output_dir, [input_path], None

        image_paths = self._image_paths_from_folder(input_path)
        if not image_paths:
            raise ValueError("Input folder does not contain supported images.")
        return input_path, output_dir, image_paths, input_path

    def _image_paths_from_folder(self, folder: Path) -> list[Path]:
        if not folder.is_dir():
            return []
        return sorted(
            path
            for path in folder.rglob("*")
            if path.is_file() and path.suffix.lower() in SUPPORTED_IMAGE_EXTENSIONS
        )

    def _update_image_info(self, image_path: Path, image: np.ndarray) -> None:
        height, width = image.shape[:2]
        channels = image.shape[2] if image.ndim == 3 else 1
        stat = image_path.stat()
        reader = QImageReader(str(image_path))
        format_name = bytes(reader.format()).decode("ascii", errors="ignore") or image_path.suffix.lstrip(".")
        modified = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")

        lines = [
            f"File: {image_path.name}",
            f"Path: {image_path}",
            f"Format: {format_name.upper()}",
            f"Size: {width} x {height} px",
            f"Channels: {channels}",
            f"Dtype: {image.dtype}",
            f"File size: {self._format_file_size(stat.st_size)}",
            f"Modified: {modified}",
        ]

        text_keys = reader.textKeys()
        if text_keys:
            lines.append("")
            lines.append("Metadata:")
            for key in text_keys:
                value = reader.text(key).strip()
                if value:
                    lines.append(f"{key}: {value}")

        self.image_info_text.setPlainText("\n".join(lines))

    def _format_file_size(self, size: int) -> str:
        units = ["B", "KB", "MB", "GB"]
        value = float(size)
        for unit in units:
            if value < 1024 or unit == units[-1]:
                return f"{value:.1f} {unit}" if unit != "B" else f"{size} B"
            value /= 1024
        return f"{size} B"

    def _dataset_finished(self, saved_count: int) -> None:
        self.statusBar().showMessage(f"Completed: {saved_count} images generated")

    def _dataset_failed(self, message: str) -> None:
        self._show_error("Generation failed", message)
        self.statusBar().showMessage("Generation failed")

    def _clear_dataset_worker(self) -> None:
        self.dataset_thread = None
        self.dataset_worker = None

    def _show_error(self, title: str, message: str) -> None:
        QMessageBox.warning(self, title, message)

    def _about_requested(self) -> None:
        self.statusBar().showMessage("AugmentStudio V1.0")

    def _apply_theme(self) -> None:
        self.setStyleSheet(
            """
            QMainWindow, QWidget {
                background: #0f1419;
                color: #e9eef5;
                font-size: 13px;
            }
            QMenuBar, QMenu, QToolBar, QStatusBar {
                background: #151b23;
                color: #e9eef5;
            }
            QMenuBar::item:selected, QMenu::item:selected {
                background: #263241;
            }
            QToolBar {
                border-bottom: 1px solid #283241;
                spacing: 8px;
                padding: 6px;
            }
            QGroupBox {
                border: 1px solid #2b3442;
                border-radius: 6px;
                margin-top: 10px;
                padding: 12px 10px 10px 10px;
                font-weight: 600;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 4px;
                color: #f4c95d;
            }
            QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QListWidget, QPlainTextEdit {
                background: #111820;
                border: 1px solid #2b3442;
                border-radius: 5px;
                color: #e9eef5;
                min-height: 28px;
                padding: 2px 8px;
            }
            QPlainTextEdit {
                line-height: 1.4;
            }
            QPushButton {
                background: #263241;
                border: 1px solid #3a4657;
                border-radius: 5px;
                color: #e9eef5;
                min-height: 30px;
                padding: 5px 10px;
            }
            QPushButton:hover {
                background: #324154;
            }
            QPushButton#primaryButton {
                background: #0f8b8d;
                border-color: #19a7a9;
                color: #ffffff;
                font-weight: 700;
                letter-spacing: 0;
            }
            QPushButton#primaryButton:hover {
                background: #12a0a2;
            }
            QScrollArea, QWidget#sidePanel, QWidget#centerPanel {
                border: none;
            }
            QGraphicsView#previewView {
                background: #111820;
                border: 1px solid #2b3442;
                border-radius: 6px;
            }
            QLabel#sectionTitle {
                color: #f4c95d;
                font-weight: 700;
            }
            QSplitter::handle {
                background: #222b36;
            }
            """
        )


def main() -> None:
    app = QApplication(sys.argv)
    window = Augmentation()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
