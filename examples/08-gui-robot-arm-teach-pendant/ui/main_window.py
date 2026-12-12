"""Lab 08 — PySide6 6-DOF Robot Arm Teach Pendant Window."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QMainWindow,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)


class TeachPendantWindow(QMainWindow):
    def __init__(self, controller, demo: bool = False) -> None:
        super().__init__()
        self.controller = controller
        self.setWindowTitle(f"Lab 08 · 6-DOF Robot Arm Teach Pendant {'[DEMO]' if demo else '[LIVE]'}")
        self.resize(840, 620)

        root = QWidget()
        layout = QVBoxLayout(root)

        self.lbl_status = QLabel(self.controller.status)
        layout.addWidget(self.lbl_status)

        self.sliders: list[QSlider] = []
        self.val_labels: list[QLabel] = []
        for idx in range(1, 7):
            row = QHBoxLayout()
            lbl = QLabel(f"J{idx}:")
            lbl.setFixedWidth(28)
            sl = QSlider(Qt.Orientation.Horizontal)
            sl.setRange(-135, 135)
            sl.setValue(int(getattr(self.controller.current, f"j{idx}")))
            val = QLabel(f"{sl.value():+d}°")
            val.setFixedWidth(54)
            sl.valueChanged.connect(lambda v, j=idx, vl=val: (vl.setText(f"{v:+d}°"), self.controller.set_joint(j, v)))
            row.addWidget(lbl)
            row.addWidget(sl)
            row.addWidget(val)
            layout.addLayout(row)
            self.sliders.append(sl)
            self.val_labels.append(val)

        # Gripper slider
        g_row = QHBoxLayout()
        g_row.addWidget(QLabel("Grip:"))
        self.grip_slider = QSlider(Qt.Orientation.Horizontal)
        self.grip_slider.setRange(0, 100)
        self.grip_slider.setValue(100)
        self.grip_lbl = QLabel("100%")
        self.grip_slider.valueChanged.connect(lambda v: (self.grip_lbl.setText(f"{v}%"), self.controller.set_gripper(v / 100.0)))
        g_row.addWidget(self.grip_slider)
        g_row.addWidget(self.grip_lbl)
        layout.addLayout(g_row)

        # Program controls
        btns = QHBoxLayout()
        b_rec = QPushButton("Record Waypoint (BTN 1)")
        b_step = QPushButton("Step Next (BTN 2)")
        b_save = QPushButton("Save JSON Program")
        b_rec.clicked.connect(self.controller.record_waypoint)
        b_step.clicked.connect(self.controller.step_next)
        b_save.clicked.connect(lambda: self.controller.save_program(Path("exports/arm_program.json")))
        for b in (b_rec, b_step, b_save):
            btns.addWidget(b)
        layout.addLayout(btns)

        self.wp_list = QListWidget()
        layout.addWidget(self.wp_list, stretch=1)
        self.setCentralWidget(root)

        self._last_count = -1
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh)
        self._timer.start(120)

    def _refresh(self) -> None:
        self.lbl_status.setText(self.controller.status)
        if len(self.controller.waypoints) != self._last_count:
            self.wp_list.clear()
            for i, wp in enumerate(self.controller.waypoints, start=1):
                self.wp_list.addItem(
                    f"WP #{i}: J=[{wp.j1:.0f}, {wp.j2:.0f}, {wp.j3:.0f}, {wp.j4:.0f}, {wp.j5:.0f}, {wp.j6:.0f}] grip={wp.gripper:.2f}"
                )
            self._last_count = len(self.controller.waypoints)
