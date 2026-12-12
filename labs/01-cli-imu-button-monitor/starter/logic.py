"""Lab 01 (Starter) — Pure logic for ws28p IMU telemetry & Button 1/2 state machine."""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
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
        """Update tilt, magnitude, peak magnitude, and write CSV row if recording."""
        self.snapshot.sample_count += 1
        self.snapshot.latest = sample

        # TODO 1: Compute pitch_deg and roll_deg using compute_tilt_deg(sample)
        pitch, roll = 0.0, 0.0

        self.snapshot.pitch_deg = pitch
        self.snapshot.roll_deg = roll
        self.snapshot.accel_mag = sample.accel_mag

        # TODO 2: Update self.snapshot.peak_mag if sample.accel_mag is higher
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
        """Handle ws28p physical buttons:
        - Button 1: toggle CSV recording on/off
        - Button 2: increment marker_count
        """
        if not event.pressed:
            return self.snapshot

        # TODO 3: Implement Button 1 (toggle recording) and Button 2 (increment marker_count)
        self.snapshot.last_button_msg = f"BTN{event.button_id} ({event.event})"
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
