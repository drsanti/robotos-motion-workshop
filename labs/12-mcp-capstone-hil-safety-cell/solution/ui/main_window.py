"""Lab 12 — PySide6 HIL Safety Cell Supervisor Window."""

from __future__ import annotations

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class SafetyCellWindow(QMainWindow):
    def __init__(self, supervisor, demo: bool = False) -> None:
        super().__init__()
        self.supervisor = supervisor
        self.setWindowTitle(f"Lab 12 Capstone · HIL Safety Cell Supervisor {'[DEMO]' if demo else '[LIVE]'}")
        self.resize(820, 540)

        root = QWidget()
        layout = QVBoxLayout(root)

        self.lbl_banner = QLabel("MODE: READY")
        self.lbl_banner.setStyleSheet("font-size:20px;font-weight:bold;padding:10px;border-radius:6px;background:#1e293b;color:white;")
        self.lbl_imu = QLabel("Tilt: Pitch=+0.0° · Roll=+0.0° · Mag=9.81 m/s²")
        layout.addWidget(self.lbl_banner)
        layout.addWidget(self.lbl_imu)

        row = QHBoxLayout()
        btn_start = QPushButton("Cycle Start / Reset (BTN 1)")
        btn_estop = QPushButton("HARDWARE E-STOP (BTN 2)")
        btn_estop.setStyleSheet("background:#dc2626;color:white;font-weight:bold;padding:8px;")
        btn_start.clicked.connect(self.supervisor.start_or_reset)
        btn_estop.clicked.connect(lambda: self.supervisor.trigger_estop("Operator UI E-STOP"))
        row.addWidget(btn_start)
        row.addWidget(btn_estop)
        layout.addLayout(row)

        self.event_list = QListWidget()
        layout.addWidget(self.event_list, stretch=1)
        self.setCentralWidget(root)

        self._last_len = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh)
        self._timer.start(100)

    def _refresh(self) -> None:
        st = self.supervisor.status
        bg = {"READY": "#1e293b", "RUNNING": "#15803d", "ESTOP": "#b91c1c"}.get(st.mode, "#1e293b")
        reason = f" — {st.estop_reason}" if st.estop_reason else ""
        self.lbl_banner.setText(f"CELL MODE: {st.mode}{reason}")
        self.lbl_banner.setStyleSheet(f"font-size:20px;font-weight:bold;padding:10px;border-radius:6px;background:{bg};color:white;")
        self.lbl_imu.setText(f"Tilt: Pitch={st.pitch_deg:+.1f}° · Roll={st.roll_deg:+.1f}° · Mag={st.accel_mag:.2f} m/s²")
        if len(st.events) != self._last_len:
            self.event_list.clear()
            self.event_list.addItems(st.events)
            self.event_list.scrollToBottom()
            self._last_len = len(st.events)
