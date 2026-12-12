"""Lab 07 — PySide6 3D Drone Flight Console Window."""

from __future__ import annotations

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QCheckBox,
    QDoubleSpinBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class DroneConsoleWindow(QMainWindow):
    def __init__(self, controller, demo: bool = False) -> None:
        super().__init__()
        self.controller = controller
        self.setWindowTitle(f"Lab 07 · 3D Drone Flight Console {'[DEMO]' if demo else '[LIVE]'}")
        self.resize(760, 440)

        root = QWidget()
        layout = QVBoxLayout(root)

        self.lbl_status = QLabel(self.controller.telemetry.status)
        self.lbl_pose = QLabel("Pose: X=0.0 Y=0.0 Z=0.0 m | Vel: Vx=0.00 Vy=0.00 m/s")
        self.lbl_imu = QLabel("ws28p IMU: Pitch=+0.0° · Roll=+0.0°")
        layout.addWidget(self.lbl_status)
        layout.addWidget(self.lbl_pose)
        layout.addWidget(self.lbl_imu)

        # Flight actions
        act_row = QHBoxLayout()
        btn_takeoff = QPushButton("Takeoff 1.5m (BTN 1)")
        btn_land = QPushButton("Land (BTN 2)")
        btn_estop = QPushButton("E-STOP")
        btn_estop.setStyleSheet("background:#dc2626;color:white;font-weight:bold;")
        self.chk_tilt = QCheckBox("Enable ws28p IMU Tilt-to-Fly")
        btn_takeoff.clicked.connect(lambda: self.controller.takeoff(1.5))
        btn_land.clicked.connect(self.controller.land)
        btn_estop.clicked.connect(self.controller.estop)
        self.chk_tilt.toggled.connect(self._toggle_tilt)
        for w in (btn_takeoff, btn_land, btn_estop, self.chk_tilt):
            act_row.addWidget(w)
        layout.addLayout(act_row)

        # Waypoint box
        wp_box = QGroupBox("Cartesian Waypoint Command (meters)")
        wp_row = QHBoxLayout(wp_box)
        self.sp_x = QDoubleSpinBox()
        self.sp_y = QDoubleSpinBox()
        self.sp_z = QDoubleSpinBox()
        for sp, lo, hi, val in ((self.sp_x, -5, 5, 1.5), (self.sp_y, -5, 5, 0.0), (self.sp_z, 0.3, 4.0, 1.5)):
            sp.setRange(lo, hi)
            sp.setSingleStep(0.5)
            sp.setValue(val)
            wp_row.addWidget(sp)
        btn_go = QPushButton("Fly to Waypoint")
        btn_go.clicked.connect(lambda: self.controller.goto(self.sp_x.value(), self.sp_y.value(), self.sp_z.value()))
        wp_row.addWidget(btn_go)
        layout.addWidget(wp_box)

        self.setCentralWidget(root)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh)
        self._timer.start(80)

    def _toggle_tilt(self, checked: bool) -> None:
        self.controller.set_tilt_mode(checked)

    def _refresh(self) -> None:
        try:
            pose = (self.controller.sim.get_telemetry().get("telemetry") or {}).get("pose")
            if isinstance(pose, dict):
                self.controller.telemetry.x = float(pose.get("x_m", self.controller.telemetry.x))
                self.controller.telemetry.y = float(pose.get("z_m", self.controller.telemetry.y))
                self.controller.telemetry.z = float(pose.get("y_m", self.controller.telemetry.z))
        except Exception:
            pass
        t = self.controller.telemetry
        self.lbl_status.setText(f"Status: {t.status}")
        self.lbl_pose.setText(f"Pose: X={t.x:.1f} Y={t.y:.1f} Z={t.z:.1f} m | Vel: Vx={t.vx:+.2f} Vy={t.vy:+.2f} m/s")
        self.lbl_imu.setText(f"ws28p IMU: Pitch={t.pitch_deg:+.1f}° · Roll={t.roll_deg:+.1f}°")
