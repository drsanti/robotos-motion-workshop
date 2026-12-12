"""Strongly-typed domain models shared across CLI, PySide6 GUI, 3D Sim, and MCP labs."""

from __future__ import annotations

from dataclasses import dataclass, field
import math
import time
from typing import Literal


@dataclass(frozen=True)
class ImuSample:
    """Single 6-axis IMU sample from the ws28p board (accel in m/s^2, gyro in deg/s)."""

    timestamp: float
    ax: float
    ay: float
    az: float
    gx: float = 0.0
    gy: float = 0.0
    gz: float = 0.0

    @property
    def accel_mag(self) -> float:
        return math.sqrt(self.ax * self.ax + self.ay * self.ay + self.az * self.az)


@dataclass(frozen=True)
class ButtonEvent:
    """Physical button event from ws28p (Button 1 or Button 2)."""

    timestamp: float
    button_id: Literal[1, 2]
    pressed: bool
    event: Literal["down", "up", "short", "long"] = "short"


@dataclass
class DronePose:
    """3D Drone state inside RobotOS Studio's simulation scene."""

    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    yaw_deg: float = 0.0
    armed: bool = False
    flying: bool = False
    battery_pct: float = 100.0


@dataclass
class ArmJoints:
    """6-DOF Robot Arm joint angles in degrees + gripper openness (0.0 closed .. 1.0 open)."""

    j1: float = 0.0
    j2: float = -25.0
    j3: float = 55.0
    j4: float = 0.0
    j5: float = 30.0
    j6: float = 0.0
    gripper: float = 1.0

    def as_list(self) -> list[float]:
        return [self.j1, self.j2, self.j3, self.j4, self.j5, self.j6]


@dataclass(frozen=True)
class SafetyLimits:
    """Workspace & actuation guardrails enforced in automation and HIL labs."""

    max_drone_alt_m: float = 4.0
    max_drone_radius_m: float = 6.0
    max_joint_deg: float = 135.0
    max_tilt_deg: float = 45.0
    max_rms_g: float = 2.5
    estop_active: bool = False
    updated_at: float = field(default_factory=time.time)
