# Lab 04 — PySide6 Real-Time 6-Axis IMU Oscilloscope (`ws28p`)

**Track 2: PySide6 + pyqtgraph GUI & Board HMI** · Estimated time: 50 min

## Objective
Build a 60 FPS desktop oscilloscope in **PySide6 + pyqtgraph** that plots real-time `ws28p` Accelerometer (`X/Y/Z` in solid Red/Green/Blue) and Gyroscope traces, shows live **Button 1 & Button 2** indicator badges, and supports freeze/resume via **Button 1** and peak-hold reset via **Button 2**.

## Architecture (UI / Logic Separation)
```text
04-gui-realtime-imu-scope/
├── controller.py       # Pure Python ring buffers, tilt/peak math, Button 1/2 handlers (zero Qt imports)
├── ui/
│   ├── __init__.py
│   └── main_window.py  # PySide6 QMainWindow + pyqtgraph plots + button indicators
└── main.py             # Application entrypoint (--demo, --host)
```

## Quick Run

Auto-detects RobotOS Studio (`:7421`) and falls back to `--demo` automatically if Studio is not running.

### macOS / Linux
```bash
./run.sh 4
# Force demo mode:
./run.sh 4 --demo
```

### Windows (PowerShell)
```powershell
.un.ps1 4
# Force demo mode:
.un.ps1 4 --demo
```
