"""Lab 05 — PySide6 HMI Operator Panel for ws28p TFT & Speaker."""

from __future__ import annotations

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)
from PySide6.QtCore import Qt

COLORS = {
    "OK (Green)": "#22c55e",
    "WARN (Amber)": "#f59e0b",
    "FAULT / E-STOP (Red)": "#ef4444",
    "INFO (Blue)": "#3b82f6",
}


class BoardHmiWindow(QMainWindow):
    def __init__(self, controller, demo: bool = False) -> None:
        super().__init__()
        self.controller = controller
        self.setWindowTitle(f"Lab 05 · ws28p Board HMI Controller {'[DEMO]' if demo else '[LIVE]'}")
        self.resize(780, 560)

        root = QWidget()
        layout = QVBoxLayout(root)

        # TFT Composer Group
        tft_box = QGroupBox("TFT Display Card Composer")
        form = QFormLayout(tft_box)
        self.ed_title = QLineEdit("CELL NORMAL")
        self.ed_line1 = QLineEdit("STATION 01 · READY")
        self.ed_line2 = QLineEdit("PRESS BTN1 TO ACK")
        self.cb_color = QComboBox()
        self.cb_color.addItems(list(COLORS.keys()))
        btn_send = QPushButton("Send to ws28p TFT")
        btn_send.clicked.connect(self._send_tft)
        form.addRow("Title", self.ed_title)
        form.addRow("Line 1", self.ed_line1)
        form.addRow("Line 2", self.ed_line2)
        form.addRow("Severity Color", self.cb_color)
        form.addRow(btn_send)
        layout.addWidget(tft_box)

        # Speaker Controls Group
        spk_box = QGroupBox("Speaker Synthesizer & Industrial Alarms")
        spk_layout = QVBoxLayout(spk_box)
        slider_row = QHBoxLayout()
        self.freq_slider = QSlider(Qt.Orientation.Horizontal)
        self.freq_slider.setRange(220, 2400)
        self.freq_slider.setValue(880)
        btn_beep = QPushButton("Play Tone")
        btn_beep.clicked.connect(lambda: self.controller.play_tone(self.freq_slider.value()))
        slider_row.addWidget(self.freq_slider)
        slider_row.addWidget(btn_beep)
        spk_layout.addLayout(slider_row)

        alarm_row = QHBoxLayout()
        for level, label in (("ok", "OK Chime"), ("warn", "Warning Beep"), ("estop", "E-STOP Siren")):
            b = QPushButton(label)
            b.clicked.connect(lambda _=False, lv=level: self.controller.trigger_alarm(lv))
            alarm_row.addWidget(b)
        spk_layout.addLayout(alarm_row)
        layout.addWidget(spk_box)

        # Audit Log
        self.log_list = QListWidget()
        layout.addWidget(self.log_list, stretch=1)
        self.setCentralWidget(root)

        self._last_log_count = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._sync_log)
        self._timer.start(150)

    def _send_tft(self) -> None:
        color_hex = COLORS[self.cb_color.currentText()]
        self.controller.send_card(
            self.ed_title.text().strip() or "STATUS",
            self.ed_line1.text().strip(),
            self.ed_line2.text().strip(),
            color_hex,
        )

    def _sync_log(self) -> None:
        logs = self.controller.state.audit_log
        if len(logs) != self._last_log_count:
            self.log_list.clear()
            self.log_list.addItems(logs)
            self.log_list.scrollToBottom()
            self._last_log_count = len(logs)
