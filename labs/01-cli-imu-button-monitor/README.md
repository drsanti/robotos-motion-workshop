# Lab 01 — CLI IMU & Dual-Button Telemetry Monitor (`ws28p`)

**Track 1: Python CLI & `ws28p` Hardware I/O** · Estimated time: 45 min

## Objective
Stream live 6-axis IMU telemetry (~50 Hz) and **Button 1 / Button 2** events from the `ws28p` board into a clean terminal dashboard, while keeping telemetry math (`logic.py`) strictly separated from terminal rendering (`cli.py`).

- **Button 1**: Toggle live CSV logging (`PAUSE / RECORDING`)
- **Button 2**: Mark an inspection event marker (`MARKER #N`) in the log

## Architecture
```text
starter/ (or solution/)
├── logic.py   # Pure Python: tilt calculation, rolling stats, Button 1/2 state machine, CSV logger
└── cli.py     # Rich terminal UI: renders telemetry table and handles CLI flags (--demo, --host)
```

## Run Instructions

### macOS / Linux
```bash
# Starter (edit TODOs in starter/logic.py)
.venv/bin/python labs/01-cli-imu-button-monitor/starter/cli.py --demo

# Reference Solution (demo mode or live board via RobotOS Studio)
.venv/bin/python labs/01-cli-imu-button-monitor/solution/cli.py --demo
.venv/bin/python labs/01-cli-imu-button-monitor/solution/cli.py
```

### Windows (PowerShell)
```powershell
# Starter
.venv\Scripts\python.exe labs\01-cli-imu-button-monitor\starter\cli.py --demo

# Reference Solution
.venv\Scripts\python.exe labs\01-cli-imu-button-monitor\solution\cli.py --demo
.venv\Scripts\python.exe labs\01-cli-imu-button-monitor\solution\cli.py
```

## Starter Tasks
1. Open `starter/logic.py` and complete `TelemetryMonitor.process_imu()` to compute pitch/roll via `compute_tilt_deg()` and track peak acceleration magnitude.
2. Complete `TelemetryMonitor.handle_button()` so **Button 1** toggles `recording` and **Button 2** increments `marker_count`.
