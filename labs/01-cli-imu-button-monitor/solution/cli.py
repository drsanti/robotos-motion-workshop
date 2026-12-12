#!/usr/bin/env python3
"""Lab 01 (Solution) — Rich terminal UI for ws28p IMU & Button 1/2 monitor."""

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
from logic import MonitorSnapshot, TelemetryMonitor


def build_table(snap: MonitorSnapshot, demo: bool) -> Table:
    mode = "DEMO (Synthetic 50 Hz)" if demo else "LIVE (studio-host :7421)"
    table = Table(title=f"Lab 01 · ws28p IMU & Dual-Button Monitor [{mode}]")
    table.add_column("Metric", style="cyan", width=24)
    table.add_column("Value", style="bold white", width=32)

    s = snap.latest
    if s is not None:
        table.add_row("Accel (X, Y, Z) m/s²", f"{s.ax:+.2f}, {s.ay:+.2f}, {s.az:+.2f}")
        table.add_row("Gyro  (X, Y, Z) deg/s", f"{s.gx:+.1f}, {s.gy:+.1f}, {s.gz:+.1f}")
    else:
        table.add_row("Accel (X, Y, Z)", "Waiting for telemetry...")

    table.add_row("Pitch / Roll (deg)", f"{snap.pitch_deg:+.1f}°  /  {snap.roll_deg:+.1f}°")
    table.add_row("Magnitude / Peak (m/s²)", f"{snap.accel_mag:.2f}  /  {snap.peak_mag:.2f}")
    table.add_row("Samples Received", str(snap.sample_count))
    table.add_row("BTN 1 · CSV Recording", "[green]RECORDING[/green]" if snap.recording else "[dim]IDLE[/dim]")
    table.add_row("BTN 2 · Event Markers", str(snap.marker_count))
    table.add_row("Last Button Event", snap.last_button_msg)
    return table


def main() -> None:
    parser = argparse.ArgumentParser(description="Lab 01: ws28p IMU & Button 1/2 Monitor")
    parser.add_argument("--host", default="http://127.0.0.1:7421", help="studio-host URL")
    parser.add_argument("--demo", action="store_true", help="Use synthetic 50 Hz IMU + Buttons")
    parser.add_argument("--csv", default="", help="Optional CSV output path")
    parser.add_argument("--seconds", type=float, default=0.0, help="Auto-exit after N seconds (0 = infinite)")
    args = parser.parse_args()

    csv_path = Path(args.csv) if args.csv else None
    monitor = TelemetryMonitor(csv_path=csv_path)
    board = Ws28pBoardClient(host_url=args.host, demo=args.demo)
    board.on_imu(monitor.process_imu)
    board.on_button(monitor.handle_button)
    board.start()

    console = Console()
    t0 = time.monotonic()
    try:
        with Live(build_table(monitor.snapshot, args.demo), console=console, refresh_per_second=12) as live:
            while True:
                live.update(build_table(monitor.snapshot, args.demo))
                if args.seconds > 0 and (time.monotonic() - t0) >= args.seconds:
                    break
                time.sleep(0.08)
    except KeyboardInterrupt:
        pass
    finally:
        board.stop()
        monitor.close()


if __name__ == "__main__":
    main()
