"""Lab 03 (Solution) — Rolling RMS & FFT vibration diagnostics logic."""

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
        if len(self._ax) < 16:
            return self.report

        rx = compute_rms(list(self._ax))
        ry = compute_rms(list(self._ay))
        rz = compute_rms(list(self._az))
        total = (rx * rx + ry * ry + rz * rz) ** 0.5
        freq_hz, amp = dominant_frequency_hz(list(self._ax), self.sample_rate_hz)

        self.report.rms_x = rx
        self.report.rms_y = ry
        self.report.rms_z = rz
        self.report.rms_total = total
        self.report.peak_freq_hz = freq_hz
        self.report.peak_amp = amp
        self.report.alarm_active = total >= self.warn_rms
        if self.report.alarm_active:
            self.report.status_note = f"High vibration ({total:.2f} m/s²) @ {freq_hz:.1f} Hz"
        else:
            self.report.status_note = "Within ISO vibration envelope"
        return self.report

    def handle_button(self, event: ButtonEvent, latest: Optional[ImuSample]) -> VibrationReport:
        if not event.pressed:
            return self.report
        if event.button_id == 1 and latest is not None:
            self._baseline = (latest.ax, latest.ay, latest.az)
            self._ax.clear()
            self._ay.clear()
            self._az.clear()
            self.report.alarm_muted = False
            self.report.status_note = "BTN1 → Baseline calibrated"
        elif event.button_id == 2:
            self.report.alarm_muted = not self.report.alarm_muted
            self.report.status_note = "BTN2 → Alarm muted" if self.report.alarm_muted else "BTN2 → Alarm unmuted"
        return self.report
