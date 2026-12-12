"""Lab 06 — PySide6 + pyqtgraph Time-Domain & Live FFT Spectrum DAQ Window."""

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


class DaqAnalyzerWindow(QMainWindow):
    def __init__(self, controller, demo: bool = False) -> None:
        super().__init__()
        self.controller = controller
        self.setWindowTitle(f"Lab 06 · Motion DAQ & Live FFT Analyzer {'[DEMO]' if demo else '[LIVE]'}")
        self.resize(1100, 700)

        root = QWidget()
        layout = QVBoxLayout(root)

        bar = QHBoxLayout()
        self.btn_rec = QPushButton("Start Capture (BTN 1)")
        self.btn_export = QPushButton("Export CSV (BTN 2)")
        self.lbl_status = QLabel(self.controller.last_status)
        self.btn_rec.clicked.connect(self.controller.toggle_recording)
        self.btn_export.clicked.connect(lambda: self.controller.export_csv())
        bar.addWidget(self.btn_rec)
        bar.addWidget(self.btn_export)
        bar.addWidget(self.lbl_status, stretch=1)
        layout.addLayout(bar)

        pg.setConfigOptions(antialias=True)
        self.time_plot = pg.PlotWidget(title="Time Domain — Acceleration X/Y/Z (m/s²)")
        self.time_plot.showGrid(x=True, y=True, alpha=0.25)
        self.c_ax = self.time_plot.plot(pen=pg.mkPen("#f87171", width=2))
        self.c_ay = self.time_plot.plot(pen=pg.mkPen("#4ade80", width=2))
        self.c_az = self.time_plot.plot(pen=pg.mkPen("#60a5fa", width=2))
        layout.addWidget(self.time_plot, stretch=1)

        self.fft_plot = pg.PlotWidget(title="Frequency Domain — Live FFT Spectrum (Hz)")
        self.fft_plot.setLabel("bottom", "Frequency (Hz)")
        self.fft_plot.setLabel("left", "Magnitude")
        self.fft_plot.showGrid(x=True, y=True, alpha=0.25)
        self.c_fft = self.fft_plot.plot(pen=pg.mkPen("#38bdf8", width=2), fillLevel=0, brush=(56, 189, 248, 45))
        layout.addWidget(self.fft_plot, stretch=1)

        self.setCentralWidget(root)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh)
        self._timer.start(50)

    def _refresh(self) -> None:
        self.btn_rec.setText("Stop Capture (BTN 1)" if self.controller.recording else "Start Capture (BTN 1)")
        self.lbl_status.setText(self.controller.last_status)
        self.c_ax.setData(list(self.controller.ax))
        self.c_ay.setData(list(self.controller.ay))
        self.c_az.setData(list(self.controller.az))
        freqs, mags = self.controller.compute_spectrum()
        if freqs:
            self.c_fft.setData(freqs, mags)
