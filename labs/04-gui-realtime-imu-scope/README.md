# Lab 04 — PySide6 Real-Time 6-Axis IMU Oscilloscope (`ws28p`)

**Track 2: PySide6 + pyqtgraph GUI & Board HMI** · Estimated time: 50 min

## Objective
Build a 60 FPS desktop oscilloscope in **PySide6 + pyqtgraph** that plots real-time `ws28p` Accelerometer (`X/Y/Z` in solid Red/Green/Blue) and Gyroscope traces, shows live **Button 1 & Button 2** indicator badges, and supports freeze/resume via **Button 1** and peak-hold reset via **Button 2**.

## Architecture (UI / Logic Separation)
```text
starter/ (or solution/)
├── controller.py       # Pure Python ring buffers, tilt/peak math, Button 1/2 handlers (zero Qt imports)
├── ui/
│   ├── __init__.py
│   └── main_window.py  # PySide6 QMainWindow + pyqtgraph plots + button indicators
└── main.py             # Application entrypoint (--demo, --host)
```

## Run Instructions

### macOS / Linux
```bash
.venv/bin/python labs/04-gui-realtime-imu-scope/solution/main.py --demo
```

### Windows (PowerShell)
```powershell
.venv\Scripts\python.exe labs\04-gui-realtime-imu-scope\solution\main.py --demo
```

## Starter Tasks
1. Open `starter/controller.py` and complete `ScopeController.on_imu()` so samples are only appended when `not self.paused` and `peak_mag` tracks the maximum acceleration magnitude.
2. Complete `ScopeController.on_button()` so **Button 1** toggles `paused` and **Button 2** clears buffers & resets `peak_mag`.
