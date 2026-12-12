"""Cross-platform RobotOS Studio 3D Drone & Robot Arm simulation client (:7421)."""

from __future__ import annotations

from typing import Any, Optional

import requests

from .models import ArmJoints, DronePose


class StudioSimClient:
    """Drives RobotOS Studio's 3D Robotics workspace via `studio-host` HTTP APIs:
    - `POST /scene` — scene commands (drone, arm, camera, obstacles)
    - `POST /cmd`   — direct motion/velocity/stop commands
    - `GET  /state` — current scene & telemetry snapshot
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

    # --- 3D Drone Controls ---

    def drone_takeoff(self, altitude_m: float = 1.5, drone_id: str = "drone-1") -> dict[str, Any]:
        self.drone.armed = True
        self.drone.flying = True
        self.drone.z = max(0.2, min(4.5, altitude_m))
        return self.post_scene(
            {"target": "drone", "id": drone_id, "action": "takeoff", "altitude": self.drone.z}
        )

    def drone_move_to(
        self,
        x: float,
        y: float,
        z: float,
        yaw_deg: Optional[float] = None,
        drone_id: str = "drone-1",
    ) -> dict[str, Any]:
        self.drone.x, self.drone.y, self.drone.z = float(x), float(y), max(0.0, float(z))
        if yaw_deg is not None:
            self.drone.yaw_deg = float(yaw_deg)
        return self.post_scene(
            {
                "target": "drone",
                "id": drone_id,
                "action": "move_to",
                "position": [self.drone.x, self.drone.y, self.drone.z],
                "yawDeg": self.drone.yaw_deg,
            }
        )

    def drone_velocity(
        self,
        vx: float,
        vy: float,
        vz: float,
        yaw_rate: float = 0.0,
        drone_id: str = "drone-1",
    ) -> dict[str, Any]:
        return self.post_cmd(
            {
                "target": "drone",
                "id": drone_id,
                "vx": float(vx),
                "vy": float(vy),
                "vz": float(vz),
                "yawRate": float(yaw_rate),
            }
        )

    def drone_land(self, drone_id: str = "drone-1") -> dict[str, Any]:
        self.drone.z = 0.0
        self.drone.flying = False
        return self.post_scene({"target": "drone", "id": drone_id, "action": "land"})

    def emergency_stop(self) -> dict[str, Any]:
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
                "target": "arm",
                "id": arm_id,
                "action": "set_joints",
                "jointsDeg": self.arm.as_list(),
                "gripper": self.arm.gripper,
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
        if gripper is not None:
            self.arm.gripper = max(0.0, min(1.0, float(gripper)))
        return self.post_scene(
            {
                "target": "arm",
                "id": arm_id,
                "action": "move_pose",
                "position": [float(x), float(y), float(z)],
                "gripper": self.arm.gripper,
            }
        )

    def arm_grip(self, open_amount: float, arm_id: str = "arm-1") -> dict[str, Any]:
        self.arm.gripper = max(0.0, min(1.0, float(open_amount)))
        return self.post_scene(
            {"target": "arm", "id": arm_id, "action": "gripper", "value": self.arm.gripper}
        )
