# Lab 01 — CLI IMU & Dual-Button Telemetry Monitor (`ws28p`)

**Track 1: Python CLI & `ws28p` Hardware I/O** · Estimated time: 45 min

## Objective
Stream live 6-axis IMU telemetry (~50 Hz) and **Button 1 / Button 2** events from the `ws28p` board into a clean terminal dashboard, while keeping telemetry math (`logic.py`) strictly separated from terminal rendering (`cli.py`).

- **Button 1**: Toggle live CSV logging (`PAUSE / RECORDING`)
- **Button 2**: Mark an inspection event marker (`MARKER #N`) in the log

## Architecture
```text
01-cli-imu-button-monitor/
├── logic.py   # Pure Python: tilt calculation, rolling stats, Button 1/2 state machine, CSV logger
└── cli.py     # Rich terminal UI: renders telemetry table and handles CLI flags (--demo, --host)
```

## Quick Run

Auto-detects RobotOS Studio (`:7421`) and falls back to `--demo` automatically if Studio is not running.

### macOS / Linux
```bash
./run.sh 1
# Force demo mode:
./run.sh 1 --demo
```

### Windows (PowerShell)
```powershell
.un.ps1 1
# Force demo mode:
.un.ps1 1 --demo
```
