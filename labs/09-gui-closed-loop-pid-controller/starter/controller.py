"""Lab 09 (Starter) — Pure Python Closed-Loop PID Controller & Plant Model."""

from __future__ import annotations

from collections import deque

from common.board_client import Ws28pBoardClient
from common.dsp import PidController, compute_tilt_deg
from common.models import ButtonEvent, ImuSample
from common.sim_client import StudioSimClient


class PidWorkbenchController:
    def __init__(self, board: Ws28pBoardClient, sim: StudioSimClient, history: int = 200) -> None:
        self.board = board
        self.sim = sim
        self.pid = PidController(kp=1.6, ki=0.25, kd=0.45, output_limit=2.0)
        self.setpoint_m: float = 1.5
        self.altitude_m: float = 0.0
        self.velocity_z: float = 0.0
        self.disturbance: float = 0.0
        self.sp_hist: deque[float] = deque(maxlen=history)
        self.pv_hist: deque[float] = deque(maxlen=history)
        self.u_hist: deque[float] = deque(maxlen=history)

    def set_gains(self, kp: float, ki: float, kd: float) -> None:
        self.pid.kp = kp
        self.pid.ki = ki
        self.pid.kd = kd

    def on_imu(self, sample: ImuSample) -> None:
        pitch, _ = compute_tilt_deg(sample)
        # Mild synthetic wind disturbance proportional to board pitch
        self.disturbance = max(-0.6, min(0.6, pitch / 45.0))

    def step(self, dt: float = 0.05) -> float:
        """Advance plant physics by dt using PID control effort and push to RobotOS Studio."""
        error = self.setpoint_m - self.altitude_m

        # TODO 1: Compute control effort u = self.pid.update(error, dt)
        u = 0.0

        # Simple 2nd-order vertical drone dynamics with drag + disturbance
        accel_z = (u - 0.65 * self.velocity_z + self.disturbance)
        self.velocity_z += accel_z * dt
        self.altitude_m = max(0.0, min(4.0, self.altitude_m + self.velocity_z * dt))

        self.sp_hist.append(self.setpoint_m)
        self.pv_hist.append(self.altitude_m)
        self.u_hist.append(u)
        self.sim.drone_move_to(0.0, 0.0, self.altitude_m)
        return self.altitude_m

    def reset(self) -> None:
        self.pid.reset()
        self.altitude_m = 0.0
        self.velocity_z = 0.0
        self.sp_hist.clear()
        self.pv_hist.clear()
        self.u_hist.clear()

    def on_button(self, event: ButtonEvent) -> None:
        if not event.pressed:
            return
        # TODO 2: Button 1 toggles setpoint_m between 1.0 and 2.5; Button 2 calls self.reset()
