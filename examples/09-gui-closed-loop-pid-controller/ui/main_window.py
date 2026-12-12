"""Lab 09 — PySide6 + pyqtgraph Closed-Loop PID Tuner Window."""

from __future__ import annotations

import pyqtgraph as pg
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QDoubleSpinBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from common.plot_widget import ScaledPlotWidget


class PidTunerWindow(QMainWindow):
    def __init__(self, controller, demo: bool = False) -> None:
        super().__init__()
        self.controller = controller
        self.setWindowTitle(f"Lab 09 · Closed-Loop PID Altitude Tuner {'[DEMO]' if demo else '[LIVE]'}")
        self.resize(1040, 640)

        root = QWidget()
        layout = QVBoxLayout(root)

        bar = QHBoxLayout()
        self.sp_kp = self._spin(0.0, 10.0, 0.1, controller.pid.kp)
        self.sp_ki = self._spin(0.0, 5.0, 0.05, controller.pid.ki)
        self.sp_kd = self._spin(0.0, 5.0, 0.05, controller.pid.kd)
        self.sp_target = self._spin(0.3, 3.8, 0.25, controller.setpoint_m)
        btn_reset = QPushButton("Reset (BTN 2)")
        btn_reset.clicked.connect(self.controller.reset)

        for label, widget in (
            ("Kp:", self.sp_kp),
            ("Ki:", self.sp_ki),
            ("Kd:", self.sp_kd),
            ("Setpoint (m):", self.sp_target),
        ):
            bar.addWidget(QLabel(label))
            bar.addWidget(widget)
            widget.valueChanged.connect(self._apply_params)
        bar.addWidget(btn_reset)
        layout.addLayout(bar)

        self.plot_widget = ScaledPlotWidget(
            "Altitude Response — Setpoint (Green) · Altitude (Blue) · Effort (Red)",
            y_label="m / effort",
            default_min=-2.0,
            default_max=4.5,
            step=0.5,
        )
        self.plot = self.plot_widget.plot
        self.c_sp = self.plot.plot(pen=pg.mkPen("#4ade80", width=2))
        self.c_pv = self.plot.plot(pen=pg.mkPen("#60a5fa", width=2))
        self.c_u = self.plot.plot(pen=pg.mkPen("#f87171", width=2))
        layout.addWidget(self.plot_widget, stretch=1)

        self.setCentralWidget(root)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(50)

    @staticmethod
    def _spin(lo: float, hi: float, step: float, val: float) -> QDoubleSpinBox:
        sp = QDoubleSpinBox()
        sp.setRange(lo, hi)
        sp.setSingleStep(step)
        sp.setValue(val)
        return sp

    def _apply_params(self) -> None:
        self.controller.set_gains(self.sp_kp.value(), self.sp_ki.value(), self.sp_kd.value())
        self.controller.setpoint_m = self.sp_target.value()

    def _tick(self) -> None:
        self.controller.step(0.05)
        self.c_sp.setData(list(self.controller.sp_hist))
        self.c_pv.setData(list(self.controller.pv_hist))
        self.c_u.setData(list(self.controller.u_hist))
