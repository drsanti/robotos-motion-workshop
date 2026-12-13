"""Cross-platform RobotOS Studio 3D Drone & Robot Arm simulation client (:7421)."""

from __future__ import annotations

import math
import threading
import time
from typing import Any, Optional

import requests

from .models import ArmJoints, DronePose


class StudioSimClient:
    """Drives RobotOS Studio's 3D Robotics workspace via `studio-host` HTTP APIs:
    - `POST /robotics/scene`     — scene/autopilot/arm target commands
    - `POST /robotics/cmd`       — direct velocity/stop commands (`vx_mps`, `vy_mps`, `vz_mps`, `yaw_rate_rps`)
    - `GET  /robotics/state`     — current scene & telemetry snapshot
    - `GET  /robotics/telemetry` — live pose & kinematics telemetry
    """

    def __init__(
        self,
        host_url: str = "http://127.0.0.1:7421",
        demo: bool = False,
        timeout: float = 2.0,
    ) -> None:
        self.host_url = host_url.rstrip("/")
        self.demo = demo
        self.timeout = timeout
        self._http = requests.Session()
        self._http.trust_env = False
        self._wp_cancel = threading.Event()
        self._wp_thread: Optional[threading.Thread] = None
        self.drone = DronePose()
        self.arm = ArmJoints()

    def get_state(self) -> dict[str, Any]:
        if self.demo:
            return {
                "ok": True,
                "demo": True,
                "drone": self.drone.__dict__,
                "arm": self.arm.__dict__,
            }
        r = self._http.get(f"{self.host_url}/robotics/state", timeout=self.timeout)
        r.raise_for_status()
        return r.json()

    def get_telemetry(self) -> dict[str, Any]:
        if self.demo:
            return {
                "ok": True,
                "demo": True,
                "telemetry": {
                    "kind": "drone",
                    "pose": {"x_m": self.drone.x, "y_m": self.drone.z, "z_m": self.drone.y, "yaw_rad": math.radians(self.drone.yaw_deg)},
                },
            }
        r = self._http.get(f"{self.host_url}/robotics/telemetry", timeout=self.timeout)
        r.raise_for_status()
        return r.json()

    def post_scene(self, payload: dict[str, Any]) -> dict[str, Any]:
        if self.demo:
            return {"ok": True, "demo": True, "forwarded": payload}
        r = self._http.post(f"{self.host_url}/robotics/scene", json=payload, timeout=self.timeout)
        r.raise_for_status()
        return r.json()

    def post_cmd(self, payload: dict[str, Any]) -> dict[str, Any]:
        if self.demo:
            return {"ok": True, "demo": True, "forwarded": payload}
        r = self._http.post(f"{self.host_url}/robotics/cmd", json=payload, timeout=self.timeout)
        r.raise_for_status()
        return r.json()

    # --- 3D Drone Controls (RobotOS Studio Y-up: x_m=right, y_m=altitude, z_m=forward) ---

    def _cancel_waypoint(self) -> None:
        self._wp_cancel.set()
        if self._wp_thread and self._wp_thread.is_alive():
            self._wp_thread.join(timeout=0.5)
        self._wp_cancel.clear()

    def _fly_worker(self, tx: float, ty_fwd: float, tz_alt: float, max_s: float = 6.0) -> None:
        """Closed-loop proportional controller driving Studio's 3D Drone to (tx, ty_fwd, tz_alt)."""
        t0 = time.monotonic()
        while not self._wp_cancel.is_set() and (time.monotonic() - t0) < max_s:
            try:
                tel = self.get_telemetry().get("telemetry") or {}
                pose = tel.get("pose") or {}
                cx = float(pose.get("x_m", self.drone.x))
                cz_alt = float(pose.get("y_m", self.drone.z))
                cy_fwd = float(pose.get("z_m", self.drone.y))
                ex, ey, ez = tx - cx, ty_fwd - cy_fwd, tz_alt - cz_alt
                dist = math.sqrt(ex * ex + ey * ey + ez * ez)
                if dist < 0.08:
                    break
                gain = 1.6
                vx = max(-2.0, min(2.0, ex * gain))
                vy = max(-2.0, min(2.0, ey * gain))
                vz = max(-1.5, min(1.5, ez * gain))
                self.drone_velocity(vx, vy, vz, _cancel_wp=False)
            except Exception:
                break
            time.sleep(0.08)
        try:
            self.drone_velocity(0.0, 0.0, 0.0, _cancel_wp=False)
        except Exception:
            pass

    def drone_takeoff(self, altitude_m: float = 1.5, drone_id: str = "drone-1") -> dict[str, Any]:
        self.drone.armed = True
        self.drone.flying = True
        self.drone.z = max(0.2, min(4.5, altitude_m))
        if self.demo:
            return {"ok": True, "demo": True, "altitude": self.drone.z}
        self.post_scene({"kind": "drone", "stop": False, "paused": False})
        tel = (self.get_telemetry().get("telemetry") or {}).get("pose") or {}
        cx = float(tel.get("x_m", 0.0))
        cy = float(tel.get("z_m", 0.0))
        return self.drone_move_to(cx, cy, self.drone.z)

    def drone_move_to(
        self,
        x: float,
        y: float,
        z: float,
        yaw_deg: Optional[float] = None,
        drone_id: str = "drone-1",
    ) -> dict[str, Any]:
        """Fly the 3D drone smoothly to (x, y, z_alt) using Studio v0.2+ native `droneTarget` autopilot."""
        self.drone.x, self.drone.y, self.drone.z = float(x), float(y), max(0.0, float(z))
        if yaw_deg is not None:
            self.drone.yaw_deg = float(yaw_deg)
        if self.demo:
            return {"ok": True, "demo": True, "target": [self.drone.x, self.drone.y, self.drone.z]}
        self._cancel_waypoint()
        # Native 60 FPS closed-loop waypoint in RobotOS Studio v0.2+
        return self.post_scene(
            {
                "kind": "drone",
                "stop": False,
                "paused": False,
                "droneTarget": {
                    "x_m": self.drone.x,
                    "y_m": self.drone.z,  # Studio Y is altitude
                    "z_m": self.drone.y,  # Studio Z is forward/back
                    "yaw_rad": math.radians(self.drone.yaw_deg),
                },
            }
        )

    def drone_velocity(
        self,
        vx: float,
        vy: float,
        vz: float,
        yaw_rate: float = 0.0,
        drone_id: str = "drone-1",
        _cancel_wp: bool = True,
    ) -> dict[str, Any]:
        """Send live velocity command: vx (right/left), vy (forward/back), vz (up/down), yaw_rate (rad/s)."""
        if _cancel_wp:
            self._cancel_waypoint()
        return self.post_cmd(
            {
                "vx_mps": float(vx),
                "vy_mps": float(vz),  # Studio vy_mps is vertical altitude velocity
                "vz_mps": float(vy),  # Studio vz_mps is forward/back velocity
                "yaw_rate_rps": float(yaw_rate),
                "autoExternal": True,
            }
        )

    def drone_hover(self) -> dict[str, Any]:
        self._cancel_waypoint()
        return self.drone_velocity(0.0, 0.0, 0.0, _cancel_wp=False)

    def drone_land(self, drone_id: str = "drone-1") -> dict[str, Any]:
        self.drone.z = 0.0
        self.drone.flying = False
        if self.demo:
            return {"ok": True, "demo": True, "action": "land"}
        tel = (self.get_telemetry().get("telemetry") or {}).get("pose") or {}
        cx = float(tel.get("x_m", 0.0))
        cy = float(tel.get("z_m", 0.0))
        return self.drone_move_to(cx, cy, 0.0)

    def emergency_stop(self) -> dict[str, Any]:
        self._cancel_waypoint()
        self.drone.flying = False
        return self.post_cmd({"stop": True})

    # --- 3D Robot Arm Controls ---

    def arm_set_joints(self, joints: ArmJoints, arm_id: str = "arm-1") -> dict[str, Any]:
        self.arm = ArmJoints(
            j1=joints.j1,
            j2=joints.j2,
            j3=joints.j3,
            j4=joints.j4,
            j5=joints.j5,
            j6=joints.j6,
            gripper=joints.gripper,
        )
        return self.post_scene(
            {
                "kind": "robot_arm",
                "stop": False,
                "paused": False,
                "armTargetRad": [round(math.radians(deg), 4) for deg in self.arm.as_list()],
            }
        )

    def arm_move_pose(
        self,
        x: float,
        y: float,
        z: float,
        gripper: Optional[float] = None,
        arm_id: str = "arm-1",
    ) -> dict[str, Any]:
        """Approximate 6-DOF inverse kinematics mapping (x, y, z) -> armTargetRad for Studio 3D Arm."""
        if gripper is not None:
            self.arm.gripper = max(0.0, min(1.0, float(gripper)))
        j1 = math.degrees(math.atan2(y, max(0.05, x)))
        reach = math.hypot(x, y)
        j2 = max(-80.0, min(60.0, -35.0 + (reach - 0.35) * 90.0))
        j3 = max(-90.0, min(110.0, 75.0 - (z - 0.16) * 140.0))
        j5 = -(j2 + j3) * 0.5
        joints = ArmJoints(j1=j1, j2=j2, j3=j3, j4=0.0, j5=j5, j6=0.0, gripper=self.arm.gripper)
        return self.arm_set_joints(joints, arm_id=arm_id)

    def arm_grip(self, open_amount: float, arm_id: str = "arm-1") -> dict[str, Any]:
        self.arm.gripper = max(0.0, min(1.0, float(open_amount)))
        return self.post_scene(
            {
                "kind": "robot_arm",
                "gripper": self.arm.gripper,
            }
        )
