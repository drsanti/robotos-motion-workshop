"""Lab 04 (Starter) — Pure Python oscilloscope data controller (no Qt imports)."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from common.dsp import compute_tilt_deg
from common.models import ButtonEvent, ImuSample


@dataclass
class ScopeMetrics:
    pitch_deg: float = 0.0
    roll_deg: float = 0.0
    accel_mag: float = 0.0
    peak_mag: float = 0.0
    paused: bool = False
    btn1_active: bool = False
    btn2_active: bool = False
    sample_count: int = 0


class ScopeController:
    def __init__(self, history_len: int = 250) -> None:
        self.history_len = history_len
        self.ax: deque[float] = deque(maxlen=history_len)
        self.ay: deque[float] = deque(maxlen=history_len)
        self.az: deque[float] = deque(maxlen=history_len)
        self.gx: deque[float] = deque(maxlen=history_len)
        self.gy: deque[float] = deque(maxlen=history_len)
        self.gz: deque[float] = deque(maxlen=history_len)
        self.metrics = ScopeMetrics()

    def on_imu(self, sample: ImuSample) -> None:
        """Append incoming IMU sample to ring buffers unless paused."""
        # TODO 1: Return early if self.metrics.paused is True
        self.metrics.sample_count += 1
        self.ax.append(sample.ax)
        self.ay.append(sample.ay)
        self.az.append(sample.az)
        self.gx.append(sample.gx)
        self.gy.append(sample.gy)
        self.gz.append(sample.gz)

        # TODO 2: Update pitch_deg, roll_deg, accel_mag, and peak_mag
        pitch, roll = compute_tilt_deg(sample)
        self.metrics.pitch_deg = pitch
        self.metrics.roll_deg = roll
        self.metrics.accel_mag = sample.accel_mag

    def on_button(self, event: ButtonEvent) -> None:
        """Button 1 toggles Pause/Resume; Button 2 resets Peak Hold & clears traces."""
        if event.button_id == 1:
            self.metrics.btn1_active = event.pressed
        else:
            self.metrics.btn2_active = event.pressed
        if not event.pressed:
            return
        # TODO 3: Handle Button 1 (toggle pause) and Button 2 (call self.reset_buffers())

    def toggle_pause(self) -> bool:
        self.metrics.paused = not self.metrics.paused
        return self.metrics.paused

    def reset_buffers(self) -> None:
        for buf in (self.ax, self.ay, self.az, self.gx, self.gy, self.gz):
            buf.clear()
        self.metrics.peak_mag = 0.0
