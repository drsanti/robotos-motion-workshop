"""Reusable PySide6 + pyqtgraph plot widget with Auto-Scale toggle and Y Min/Max controls."""

from __future__ import annotations

import pyqtgraph as pg
from PySide6.QtWidgets import (
    QCheckBox,
    QDoubleSpinBox,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)


class ScaledPlotWidget(QWidget):
    """Wraps a `pyqtgraph.PlotWidget` with a compact Y-axis control strip:
    - Auto Scale checkbox (enabled by default)
    - Y Min / Y Max spinboxes (active when Auto Scale is unchecked)
    """

    def __init__(
        self,
        title: str,
        *,
        y_label: str = "",
        x_label: str = "",
        default_min: float = -20.0,
        default_max: float = 20.0,
        step: float = 1.0,
        auto_scale: bool = True,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        # Compact Y-scale control header
        bar = QHBoxLayout()
        bar.setContentsMargins(2, 0, 2, 0)
        bar.setSpacing(8)

        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("font-weight: 600;")
        bar.addWidget(lbl_title, stretch=1)

        self.chk_auto = QCheckBox("Auto Scale")
        self.chk_auto.setChecked(auto_scale)
        bar.addWidget(self.chk_auto)

        bar.addWidget(QLabel("Min:"))
        self.sp_min = QDoubleSpinBox()
        self.sp_min.setRange(-10000.0, 10000.0)
        self.sp_min.setDecimals(2)
        self.sp_min.setSingleStep(step)
        self.sp_min.setValue(default_min)
        self.sp_min.setFixedWidth(84)
        bar.addWidget(self.sp_min)

        bar.addWidget(QLabel("Max:"))
        self.sp_max = QDoubleSpinBox()
        self.sp_max.setRange(-10000.0, 10000.0)
        self.sp_max.setDecimals(2)
        self.sp_max.setSingleStep(step)
        self.sp_max.setValue(default_max)
        self.sp_max.setFixedWidth(84)
        bar.addWidget(self.sp_max)

        layout.addLayout(bar)

        pg.setConfigOptions(antialias=True)
        self.plot = pg.PlotWidget()
        self.plot.showGrid(x=True, y=True, alpha=0.25)
        if y_label:
            self.plot.setLabel("left", y_label)
        if x_label:
            self.plot.setLabel("bottom", x_label)
        layout.addWidget(self.plot, stretch=1)

        self.chk_auto.toggled.connect(self._apply_scale)
        self.sp_min.valueChanged.connect(self._on_bounds_changed)
        self.sp_max.valueChanged.connect(self._on_bounds_changed)
        self._apply_scale(auto_scale)

    def _on_bounds_changed(self) -> None:
        if not self.chk_auto.isChecked():
            self._apply_manual_range()

    def _apply_scale(self, auto: bool) -> None:
        self.sp_min.setEnabled(not auto)
        self.sp_max.setEnabled(not auto)
        if auto:
            self.plot.enableAutoRange(axis="y", enable=True)
        else:
            self.plot.enableAutoRange(axis="y", enable=False)
            self._apply_manual_range()

    def _apply_manual_range(self) -> None:
        lo = self.sp_min.value()
        hi = self.sp_max.value()
        if hi <= lo:
            hi = lo + max(0.1, self.sp_max.singleStep())
        self.plot.setYRange(lo, hi, padding=0.0)
