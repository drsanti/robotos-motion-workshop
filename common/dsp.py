"""Pure-Python / NumPy signal processing and control algorithms (zero UI dependencies)."""

from __future__ import annotations

import math
from typing import Iterable, Sequence

import numpy as np


def compute_tilt_deg(
    ax_or_sample: float | object,
    ay: float | None = None,
    az: float | None = None,
) -> tuple[float, float]:
    """Compute (pitch_deg, roll_deg) from an ImuSample or (ax, ay, az) accelerometer vector (m/s^2)."""
    if ay is None or az is None:
        ax = float(getattr(ax_or_sample, "ax"))
        ay_f = float(getattr(ax_or_sample, "ay"))
        az_f = float(getattr(ax_or_sample, "az"))
    else:
        ax = float(ax_or_sample)  # type: ignore[arg-type]
        ay_f = float(ay)
        az_f = float(az)
    # Use |az| so boards whose Z-axis points down at rest (e.g. ws28p az ≈ -9.81) read ~0° roll when flat
    az_ref = abs(az_f) if abs(az_f) > 1e-6 else 1e-6
    roll = math.degrees(math.atan2(ay_f, az_ref))
    pitch = math.degrees(math.atan2(-ax, math.sqrt(ay_f * ay_f + az_f * az_f) + 1e-9))
    return pitch, roll


def compute_rms(values: Sequence[float]) -> float:
    """Root-mean-square magnitude of a sequence (removes DC mean for vibration RMS)."""
    if not values:
        return 0.0
    arr = np.asarray(values, dtype=np.float64)
    ac = arr - np.mean(arr)
    return float(np.sqrt(np.mean(ac * ac)))


def compute_fft_spectrum(
    values: Sequence[float],
    sample_rate_hz: float = 50.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute single-sided FFT (freqs_hz, magnitudes) with Hann windowing."""
    n = len(values)
    if n < 8:
        return np.zeros(1, dtype=np.float64), np.zeros(1, dtype=np.float64)
    arr = np.asarray(values, dtype=np.float64)
    arr = arr - np.mean(arr)
    window = np.hanning(n)
    spectrum = np.fft.rfft(arr * window)
    mags = (2.0 / max(1.0, float(np.sum(window)))) * np.abs(spectrum)
    freqs = np.fft.rfftfreq(n, d=1.0 / max(1.0, sample_rate_hz))
    return freqs, mags


def dominant_frequency_hz(values: Sequence[float], sample_rate_hz: float = 50.0) -> tuple[float, float]:
    """Return (peak_freq_hz, peak_magnitude) ignoring DC bin 0."""
    freqs, mags = compute_fft_spectrum(values, sample_rate_hz)
    if len(mags) <= 1:
        return 0.0, 0.0
    idx = int(np.argmax(mags[1:])) + 1
    return float(freqs[idx]), float(mags[idx])


class PidController:
    """Discrete PID controller with anti-windup integral clamping."""

    def __init__(
        self,
        kp: float = 1.2,
        ki: float = 0.2,
        kd: float = 0.08,
        out_min: float = -2.0,
        out_max: float = 2.0,
        integral_limit: float = 2.0,
        output_limit: float | None = None,
    ) -> None:
        self.kp = kp
        self.ki = ki
        self.kd = kd
        if output_limit is not None:
            out_min, out_max = -abs(output_limit), abs(output_limit)
        self.out_min = out_min
        self.out_max = out_max
        self.integral_limit = integral_limit
        self._integral = 0.0
        self._prev_error: float | None = None

    def reset(self) -> None:
        self._integral = 0.0
        self._prev_error = None

    def set_gains(self, kp: float, ki: float, kd: float) -> None:
        self.kp = kp
        self.ki = ki
        self.kd = kd

    def update(self, error: float, dt: float) -> float:
        dt = max(1e-4, dt)
        self._integral += error * dt
        self._integral = max(-self.integral_limit, min(self.integral_limit, self._integral))
        derivative = 0.0 if self._prev_error is None else (error - self._prev_error) / dt
        self._prev_error = error
        raw = self.kp * error + self.ki * self._integral + self.kd * derivative
        return max(self.out_min, min(self.out_max, raw))

    def step(self, setpoint: float, measured: float, dt: float) -> float:
        return self.update(setpoint - measured, dt)


def moving_average(values: Iterable[float], window: int = 5) -> list[float]:
    arr = np.asarray(list(values), dtype=np.float64)
    if len(arr) == 0 or window <= 1:
        return arr.tolist()
    kernel = np.ones(window, dtype=np.float64) / window
    return np.convolve(arr, kernel, mode="same").tolist()
