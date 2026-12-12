"""Lab 06 (Solution) — Pure Python DAQ + FFT Spectrum Controller (no Qt imports)."""

from __future__ import annotations

from collections import deque
import csv
from pathlib import Path
import time

from common.board_client import Ws28pBoardClient
from common.dsp import compute_fft_spectrum
from common.models import ButtonEvent, ImuSample


class DaqController:
    def __init__(self, board: Ws28pBoardClient, window_size: int = 128, sample_rate_hz: float = 50.0) -> None:
        self.board = board
        self.window_size = window_size
        self.sample_rate_hz = sample_rate_hz
        self.ax: deque[float] = deque(maxlen=window_size)
        self.ay: deque[float] = deque(maxlen=window_size)
        self.az: deque[float] = deque(maxlen=window_size)
        self.recording: bool = False
        self.recorded: list[ImuSample] = []
        self.last_status: str = "Idle — press BTN 1 or Record to capture"

    def on_imu(self, sample: ImuSample) -> None:
        self.ax.append(sample.ax)
        self.ay.append(sample.ay)
        self.az.append(sample.az)
        if self.recording:
            self.recorded.append(sample)

    def on_button(self, event: ButtonEvent) -> None:
        if not event.pressed:
            return
        if event.button_id == 1:
            self.toggle_recording()
        elif event.button_id == 2:
            self.export_csv()

    def toggle_recording(self) -> bool:
        self.recording = not self.recording
        if self.recording:
            self.recorded.clear()
            self.last_status = "Recording session..."
            self.board.tft_status("DAQ RECORDING", ["Capturing 50 Hz IMU", "BTN2 to export CSV"], "#3b82f6")
        else:
            self.last_status = f"Captured {len(self.recorded)} samples (ready to export)"
        return self.recording

    def compute_spectrum(self) -> tuple[list[float], list[float]]:
        if len(self.ax) < 16:
            return [], []
        freqs, mags = compute_fft_spectrum(list(self.ax), self.sample_rate_hz)
        return freqs.tolist(), mags.tolist()

    def export_csv(self, out_dir: Path | None = None) -> Path | None:
        if not self.recorded:
            self.last_status = "Nothing to export yet — record samples first"
            return None
        target_dir = out_dir or Path("exports")
        target_dir.mkdir(parents=True, exist_ok=True)
        path = target_dir / f"daq_{int(time.time())}.csv"
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp", "ax", "ay", "az", "gx", "gy", "gz"])
            for s in self.recorded:
                writer.writerow([f"{s.timestamp:.4f}", s.ax, s.ay, s.az, s.gx, s.gy, s.gz])
        self.last_status = f"Exported {len(self.recorded)} rows → {path}"
        self.board.tft_status("CSV EXPORTED", [f"Rows: {len(self.recorded)}", path.name[:24]], "#22c55e")
        self.board.speaker_alarm("ok")
        return path
