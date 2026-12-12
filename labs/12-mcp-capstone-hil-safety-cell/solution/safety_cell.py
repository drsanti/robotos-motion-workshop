"""Lab 12 (Solution) — Pure Python HIL Safety Cell State Machine (no Qt imports)."""

from __future__ import annotations

from dataclasses import dataclass, field
import time

from common.board_client import Ws28pBoardClient
from common.dsp import compute_tilt_deg
from common.models import ButtonEvent, ImuSample, SafetyLimits
from common.sim_client import StudioSimClient


@dataclass
class CellStatus:
    mode: str = "READY"  # READY | RUNNING | ESTOP
    estop_reason: str = ""
    pitch_deg: float = 0.0
    roll_deg: float = 0.0
    accel_mag: float = 0.0
    events: list[str] = field(default_factory=list)


class SafetyCellSupervisor:
    def __init__(
        self,
        board: Ws28pBoardClient,
        sim: StudioSimClient,
        limits: SafetyLimits | None = None,
    ) -> None:
        self.board = board
        self.sim = sim
        self.limits = limits or SafetyLimits()
        self.status = CellStatus()
        self._log("Safety cell initialized (READY)")

    def _log(self, msg: str) -> None:
        self.status.events.append(f"[{time.strftime('%H:%M:%S')}] {msg}")
        if len(self.status.events) > 120:
            self.status.events.pop(0)

    def start_or_reset(self) -> None:
        self.status.mode = "RUNNING"
        self.status.estop_reason = ""
        self.board.tft_status("CELL RUNNING", ["HIL Watchdog ARMED", "BTN2 = E-STOP"], "#22c55e")
        self.board.speaker_alarm("ok")
        self._log("BTN1 / Operator → CELL RUNNING")

    def trigger_estop(self, reason: str) -> None:
        if self.status.mode == "ESTOP":
            return
        self.status.mode = "ESTOP"
        self.status.estop_reason = reason
        self.sim.emergency_stop()
        self.board.tft_status("E-STOP LATCHED", [reason[:24], "BTN1 TO RESET"], "#ef4444")
        self.board.speaker_alarm("estop")
        self._log(f"E-STOP TRIPPED: {reason}")

    def on_imu(self, sample: ImuSample) -> None:
        pitch, roll = compute_tilt_deg(sample)
        self.status.pitch_deg = pitch
        self.status.roll_deg = roll
        self.status.accel_mag = sample.accel_mag

        if self.status.mode != "RUNNING":
            return

        if abs(pitch) > self.limits.max_tilt_deg or abs(roll) > self.limits.max_tilt_deg:
            self.trigger_estop(f"Tilt limit ({pitch:.0f}°/{roll:.0f}°)")
        elif sample.accel_mag > self.limits.max_rms_g * 9.81:
            self.trigger_estop(f"Shock limit ({sample.accel_mag:.1f} m/s²)")

    def on_button(self, event: ButtonEvent) -> None:
        if not event.pressed:
            return
        if event.button_id == 1:
            self.start_or_reset()
        elif event.button_id == 2:
            self.trigger_estop("Hardware BTN2 E-STOP")
