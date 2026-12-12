"""Lab 04 — PySide6 + pyqtgraph Real-Time IMU Oscilloscope Window."""

from __future__ import annotations

import pyqtgraph as pg
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from common.plot_widget import ScaledPlotWidget


class ImuScopeWindow(QMainWindow):
    def __init__(self, controller, demo: bool = False) -> None:
        super().__init__()
        self.controller = controller
        self.setWindowTitle(f"Lab 04 · ws28p Real-Time IMU Oscilloscope {'[DEMO]' if demo else '[LIVE]'}")
        self.resize(1080, 680)

        root = QWidget()
        layout = QVBoxLayout(root)

        # Header metrics & controls bar
        bar = QHBoxLayout()
        self.lbl_tilt = QLabel("Pitch: +0.0° · Roll: +0.0°")
        self.lbl_mag = QLabel("Mag: 0.00 m/s² · Peak: 0.00 m/s²")
        self.lbl_btn1 = QLabel("BTN 1: Pause/Resume")
        self.lbl_btn2 = QLabel("BTN 2: Reset")
        self.btn_pause = QPushButton("Pause (BTN 1)")
        self.btn_reset = QPushButton("Reset Peak (BTN 2)")
        self.btn_pause.clicked.connect(self._on_pause_click)
        self.btn_reset.clicked.connect(self.controller.reset_buffers)
        for w in (self.lbl_tilt, self.lbl_mag, self.lbl_btn1, self.lbl_btn2, self.btn_pause, self.btn_reset):
            bar.addWidget(w)
        layout.addLayout(bar)

        # Accelerometer plot (solid RGB X/Y/Z) with Auto Scale + Y Min/Max
        self.accel_widget = ScaledPlotWidget(
            "Accelerometer (m/s²) — X (Red) · Y (Green) · Z (Blue)",
            y_label="m/s²",
            default_min=-20.0,
            default_max=20.0,
            step=1.0,
        )
        self.accel_plot = self.accel_widget.plot
        self.c_ax = self.accel_plot.plot(pen=pg.mkPen("#f87171", width=2), name="X")
        self.c_ay = self.accel_plot.plot(pen=pg.mkPen("#4ade80", width=2), name="Y")
        self.c_az = self.accel_plot.plot(pen=pg.mkPen("#60a5fa", width=2), name="Z")
        layout.addWidget(self.accel_widget, stretch=1)

        # Gyroscope plot with Auto Scale + Y Min/Max
        self.gyro_widget = ScaledPlotWidget(
            "Gyroscope — GX (Red) · GY (Green) · GZ (Blue)",
            y_label="rad/s",
            default_min=-10.0,
            default_max=10.0,
            step=1.0,
        )
        self.gyro_plot = self.gyro_widget.plot
        self.c_gx = self.gyro_plot.plot(pen=pg.mkPen("#f87171", width=2))
        self.c_gy = self.gyro_plot.plot(pen=pg.mkPen("#4ade80", width=2))
        self.c_gz = self.gyro_plot.plot(pen=pg.mkPen("#60a5fa", width=2))
        layout.addWidget(self.gyro_widget, stretch=1)

        self.setCentralWidget(root)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh)
        self._timer.start(33)  # ~30 FPS UI refresh

    def _on_pause_click(self) -> None:
        paused = self.controller.toggle_pause()
        self.btn_pause.setText("Resume (BTN 1)" if paused else "Pause (BTN 1)")

    def _refresh(self) -> None:
        m = self.controller.metrics
        self.lbl_tilt.setText(f"Pitch: {m.pitch_deg:+.1f}° · Roll: {m.roll_deg:+.1f}°")
        self.lbl_mag.setText(f"Mag: {m.accel_mag:.2f} m/s² · Peak: {m.peak_mag:.2f} m/s²")
        self.btn_pause.setText("Resume (BTN 1)" if m.paused else "Pause (BTN 1)")
        self.c_ax.setData(list(self.controller.ax))
        self.c_ay.setData(list(self.controller.ay))
        self.c_az.setData(list(self.controller.az))
        self.c_gx.setData(list(self.controller.gx))
        self.c_gy.setData(list(self.controller.gy))
        self.c_gz.setData(list(self.controller.gz))
