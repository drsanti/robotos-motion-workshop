"""Lab 03 (Starter) — Rolling RMS & FFT vibration diagnostics logic."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Optional

from common.dsp import compute_rms, dominant_frequency_hz
from common.models import ButtonEvent, ImuSample


@dataclass
class VibrationReport:
    window_fill: int = 0
    window_size: int = 128
    rms_x: float = 0.0
    rms_y: float = 0.0
    rms_z: float = 0.0
    rms_total: float = 0.0
    peak_freq_hz: float = 0.0
    peak_amp: float = 0.0
    alarm_active: bool = False
    alarm_muted: bool = False
    status_note: str = "Collecting window..."


class VibrationAnalyzer:
    def __init__(
        self,
        window_size: int = 128,
        sample_rate_hz: float = 50.0,
        warn_rms: float = 2.0,
    ) -> None:
        self.window_size = window_size
        self.sample_rate_hz = sample_rate_hz
        self.warn_rms = warn_rms
        self._ax: deque[float] = deque(maxlen=window_size)
        self._ay: deque[float] = deque(maxlen=window_size)
        self._az: deque[float] = deque(maxlen=window_size)
        self._baseline = (0.0, 0.0, 9.81)
        self.report = VibrationReport(window_size=window_size)

    def push_sample(self, sample: ImuSample) -> VibrationReport:
        self._ax.append(sample.ax - self._baseline[0])
        self._ay.append(sample.ay - self._baseline[1])
        self._az.append(sample.az - self._baseline[2])
        self.report.window_fill = len(self._ax)
        return self.analyze()

    def analyze(self) -> VibrationReport:
        """Compute per-axis RMS, total RMS, dominant frequency, and alarm state."""
        if len(self._ax) < 16:
            return self.report

        # TODO 1: Compute rms_x, rms_y, rms_z using compute_rms(...)
        rx, ry, rz = 0.0, 0.0, 0.0
        total = (rx * rx + ry * ry + rz * rz) ** 0.5

        # TODO 2: Compute dominant_frequency_hz(list(self._ax), self.sample_rate_hz)
        freq_hz, amp = 0.0, 0.0

        self.report.rms_x = rx
        self.report.rms_y = ry
        self.report.rms_z = rz
        self.report.rms_total = total
        self.report.peak_freq_hz = freq_hz
        self.report.peak_amp = amp
        self.report.alarm_active = total >= self.warn_rms
        return self.report

    def handle_button(self, event: ButtonEvent, latest: Optional[ImuSample]) -> VibrationReport:
        if not event.pressed:
            return self.report
        # TODO 3: Button 1 -> calibrate baseline to latest sample; Button 2 -> mute alarm
        return self.report
