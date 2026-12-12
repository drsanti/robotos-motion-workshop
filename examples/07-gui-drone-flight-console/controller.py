"""Lab 07 — Pure Python 3D Drone GCS & ws28p IMU Tilt-to-Fly Controller."""

from __future__ import annotations

from dataclasses import dataclass
import time

from common.board_client import Ws28pBoardClient
from common.dsp import compute_tilt_deg
from common.models import ButtonEvent, ImuSample, SafetyLimits
from common.sim_client import StudioSimClient


@dataclass
class FlightTelemetry:
    armed: bool = False
    flying: bool = False
    tilt_mode: bool = False
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    vx: float = 0.0
    vy: float = 0.0
    pitch_deg: float = 0.0
    roll_deg: float = 0.0
    status: str = "DISARMED — Press BTN 1 or Takeoff"


class DroneFlightController:
    def __init__(self, board: Ws28pBoardClient, sim: StudioSimClient) -> None:
        self.board = board
        self.sim = sim
        self.limits = SafetyLimits()
        self.telemetry = FlightTelemetry()
        self._last_vel_tx: float = 0.0

    def tilt_to_velocity(
        self,
        pitch_deg: float,
        roll_deg: float,
        deadband_deg: float = 5.0,
        max_speed: float = 1.5,
    ) -> tuple[float, float]:
        def _axis(deg: float) -> float:
            if abs(deg) < deadband_deg:
                return 0.0
            scaled = (deg / 30.0) * max_speed
            return max(-max_speed, min(max_speed, scaled))

        return _axis(pitch_deg), _axis(roll_deg)

    def takeoff(self, altitude_m: float = 1.5) -> None:
        alt = max(0.3, min(self.limits.max_drone_alt_m, altitude_m))
        self.sim.drone_takeoff(alt)
        self.telemetry.armed = True
        self.telemetry.flying = True
        self.telemetry.z = alt
        self.telemetry.status = f"AIRBORNE @ {alt:.1f} m"
        self.board.tft_status("DRONE AIRBORNE", [f"ALT: {alt:.1f} m", "BTN2 = LAND"], "#22c55e")
        self.board.speaker_beep(880, 120)

    def goto(self, x: float, y: float, z: float) -> None:
        z_safe = max(0.3, min(self.limits.max_drone_alt_m, z))
        self.telemetry.armed = True
        self.telemetry.flying = True
        self.sim.drone_move_to(x, y, z_safe)
        self.telemetry.x, self.telemetry.y, self.telemetry.z = x, y, z_safe
        self.telemetry.status = f"WAYPOINT ({x:.1f}, {y:.1f}, {z_safe:.1f})"

    def set_tilt_mode(self, enabled: bool) -> None:
        self.telemetry.tilt_mode = enabled
        if enabled:
            self.telemetry.armed = True
            self.telemetry.flying = True
            self.telemetry.status = "IMU TILT-TO-FLY ACTIVE — Tilt ws28p board!"
        else:
            self.telemetry.vx = 0.0
            self.telemetry.vy = 0.0
            self.sim.drone_velocity(0.0, 0.0, 0.0)
            self.telemetry.status = "HOVER (Tilt-to-Fly paused)"

    def land(self) -> None:
        self.sim.drone_land()
        self.telemetry.flying = False
        self.telemetry.z = 0.0
        self.telemetry.vx = 0.0
        self.telemetry.vy = 0.0
        self.telemetry.status = "LANDED"
        self.board.tft_status("DRONE LANDED", ["MOTORS IDLE", "BTN1 = TAKEOFF"], "#3b82f6")
        self.board.speaker_beep(523, 150)

    def estop(self) -> None:
        self.sim.emergency_stop()
        self.telemetry.flying = False
        self.telemetry.tilt_mode = False
        self.telemetry.status = "E-STOP TRIGGERED"
        self.board.tft_status("E-STOP", ["DRONE HALTED"], "#ef4444")
        self.board.speaker_alarm("estop")

    def on_imu(self, sample: ImuSample) -> None:
        pitch, roll = compute_tilt_deg(sample)
        self.telemetry.pitch_deg = pitch
        self.telemetry.roll_deg = roll
        if self.telemetry.tilt_mode:
            vx, vy = self.tilt_to_velocity(pitch, roll)
            self.telemetry.vx, self.telemetry.vy = vx, vy
            now = time.monotonic()
            if (now - self._last_vel_tx) >= 0.06:
                self._last_vel_tx = now
                try:
                    self.sim.drone_velocity(vx, vy, 0.0)
                except Exception:
                    pass

    def on_button(self, event: ButtonEvent) -> None:
        if not event.pressed:
            return
        if event.button_id == 1:
            self.takeoff()
        elif event.button_id == 2:
            self.land()
