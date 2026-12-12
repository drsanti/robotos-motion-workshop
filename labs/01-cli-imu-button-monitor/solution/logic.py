"""Lab 01 (Solution) — Pure logic for ws28p IMU telemetry & Button 1/2 state machine."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from common.dsp import compute_tilt_deg
from common.models import ButtonEvent, ImuSample


@dataclass
class MonitorSnapshot:
    sample_count: int = 0
    pitch_deg: float = 0.0
    roll_deg: float = 0.0
    accel_mag: float = 0.0
    peak_mag: float = 0.0
    recording: bool = False
    marker_count: int = 0
    last_button_msg: str = "None"
    latest: Optional[ImuSample] = None


class TelemetryMonitor:
    """UI-independent telemetry processor and optional CSV logger."""

    def __init__(self, csv_path: Optional[Path] = None) -> None:
        self.snapshot = MonitorSnapshot()
        self.csv_path = csv_path
        self._csv_file = None
        self._csv_writer = None

    def process_imu(self, sample: ImuSample) -> MonitorSnapshot:
        self.snapshot.sample_count += 1
        self.snapshot.latest = sample

        pitch, roll = compute_tilt_deg(sample)
        self.snapshot.pitch_deg = pitch
        self.snapshot.roll_deg = roll
        self.snapshot.accel_mag = sample.accel_mag
        if sample.accel_mag > self.snapshot.peak_mag:
            self.snapshot.peak_mag = sample.accel_mag

        if self.snapshot.recording and self._csv_writer is not None:
            self._csv_writer.writerow(
                [
                    f"{sample.timestamp:.3f}",
                    f"{sample.ax:.3f}",
                    f"{sample.ay:.3f}",
                    f"{sample.az:.3f}",
                    f"{pitch:.2f}",
                    f"{roll:.2f}",
                    self.snapshot.marker_count,
                ]
            )
        return self.snapshot

    def handle_button(self, event: ButtonEvent) -> MonitorSnapshot:
        if not event.pressed:
            return self.snapshot

        if event.button_id == 1:
            self.snapshot.recording = not self.snapshot.recording
            if self.snapshot.recording:
                self._open_csv()
                self.snapshot.last_button_msg = "BTN1 → Recording STARTED"
            else:
                self.snapshot.last_button_msg = "BTN1 → Recording PAUSED"
        elif event.button_id == 2:
            self.snapshot.marker_count += 1
            self.snapshot.last_button_msg = f"BTN2 → Marker #{self.snapshot.marker_count}"
        return self.snapshot

    def _open_csv(self) -> None:
        if self.csv_path is None or self._csv_file is not None:
            return
        self.csv_path.parent.mkdir(parents=True, exist_ok=True)
        self._csv_file = self.csv_path.open("w", newline="", encoding="utf-8")
        self._csv_writer = csv.writer(self._csv_file)
        self._csv_writer.writerow(["timestamp", "ax", "ay", "az", "pitch_deg", "roll_deg", "marker"])

    def close(self) -> None:
        if self._csv_file is not None:
            self._csv_file.close()
            self._csv_file = None
            self._csv_writer = None
