#!/usr/bin/env python3
"""Lab 03 (Solution) — CLI Vibration & FFT Condition Monitor."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
import time

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from rich.console import Console
from rich.live import Live
from rich.table import Table

from common.board_client import Ws28pBoardClient
from logic import VibrationAnalyzer, VibrationReport


def render_table(rep: VibrationReport, warn_rms: float) -> Table:
    table = Table(title="Lab 03 · ws28p Vibration RMS & FFT Diagnostics")
    table.add_column("Channel", style="cyan", width=24)
    table.add_column("Measurement", style="bold white", width=34)

    table.add_row("Window Fill", f"{rep.window_fill} / {rep.window_size} samples")
    table.add_row("RMS X / Y / Z (m/s²)", f"{rep.rms_x:.2f} / {rep.rms_y:.2f} / {rep.rms_z:.2f}")
    table.add_row("Total RMS (m/s²)", f"{rep.rms_total:.2f}  (limit: {warn_rms:.2f})")
    table.add_row("Dominant Freq (FFT)", f"{rep.peak_freq_hz:.1f} Hz  (amp {rep.peak_amp:.2f})")
    state = "[red]ALARM[/red]" if rep.alarm_active else "[green]NORMAL[/green]"
    if rep.alarm_muted:
        state += " [yellow](MUTED)[/yellow]"
    table.add_row("Machine Health", state)
    table.add_row("Controls", "BTN1: Zero Baseline · BTN2: Mute Alarm")
    table.add_row("Note", rep.status_note)
    return table


def main() -> None:
    parser = argparse.ArgumentParser(description="Lab 03: Vibration RMS & FFT Diagnostics")
    parser.add_argument("--host", default="http://127.0.0.1:7421")
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--warn-rms", type=float, default=2.0)
    parser.add_argument("--seconds", type=float, default=0.0)
    args = parser.parse_args()

    board = Ws28pBoardClient(host_url=args.host, demo=args.demo)
    analyzer = VibrationAnalyzer(warn_rms=args.warn_rms)
    last_alert_ts = 0.0

    def on_imu(sample):
        nonlocal last_alert_ts
        rep = analyzer.push_sample(sample)
        now = time.monotonic()
        if rep.alarm_active and not rep.alarm_muted and (now - last_alert_ts) > 4.0:
            last_alert_ts = now
            board.tft_status("VIBRATION WARN", [f"RMS: {rep.rms_total:.2f} m/s2", f"PK: {rep.peak_freq_hz:.1f} Hz"], "#f59e0b")
            board.speaker_alarm("warn")

    board.on_imu(on_imu)
    board.on_button(lambda ev: analyzer.handle_button(ev, board.latest_imu))
    board.start()

    console = Console()
    t0 = time.monotonic()
    try:
        with Live(render_table(analyzer.report, args.warn_rms), console=console, refresh_per_second=10) as live:
            while True:
                live.update(render_table(analyzer.report, args.warn_rms))
                if args.seconds > 0 and (time.monotonic() - t0) >= args.seconds:
                    break
                time.sleep(0.1)
    except KeyboardInterrupt:
        pass
    finally:
        board.stop()


if __name__ == "__main__":
    main()
