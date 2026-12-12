# Lab 09 — PySide6 Closed-Loop PID Altitude & Disturbance Tuner

**Track 3: PySide6 GUI for 3D Drone & Robot Arm Sim** · Estimated time: 60 min

## Objective
Build a real-time **PID Control Loop Workbench** in **PySide6 + pyqtgraph** that drives RobotOS Studio's 3D Drone altitude (`z`) against live `ws28p` IMU wind/tilt disturbances:
- Tune `Kp`, `Ki`, `Kd` live while watching **Setpoint (Green)** vs. **Measured Altitude (Blue)** and **Control Effort (Red)**
- Tilt the `ws28p` board to inject a live vertical disturbance and observe PID rejection
- **Button 1**: Toggle step setpoint (`1.0 m` ↔ `2.5 m`) to measure rise time & overshoot
- **Button 2**: Reset PID integrator and plant state

## Run Instructions

### macOS / Linux
```bash
.venv/bin/python labs/09-gui-closed-loop-pid-controller/solution/main.py --demo
```

### Windows (PowerShell)
```powershell
.venv\Scripts\python.exe labs\09-gui-closed-loop-pid-controller\solution\main.py --demo
```

## Starter Tasks
1. Open `starter/controller.py` and complete `PidWorkbenchController.step()` using `self.pid.update(error, dt)` from `common.dsp`.
2. Complete `PidWorkbenchController.on_button()` so **Button 1** toggles `setpoint_m` between `1.0` and `2.5`, and **Button 2** calls `self.reset()`.
