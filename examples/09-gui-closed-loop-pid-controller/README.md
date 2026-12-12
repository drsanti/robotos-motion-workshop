# Lab 09 — PySide6 Closed-Loop PID Altitude & Disturbance Tuner

**Track 3: PySide6 GUI for 3D Drone & Robot Arm Sim** · Estimated time: 60 min

## Objective
Build a real-time **PID Control Loop Workbench** in **PySide6 + pyqtgraph** that drives RobotOS Studio's 3D Drone altitude (`z`) against live `ws28p` IMU wind/tilt disturbances:
- Tune `Kp`, `Ki`, `Kd` live while watching **Setpoint (Green)** vs. **Measured Altitude (Blue)** and **Control Effort (Red)**
- Tilt the `ws28p` board to inject a live vertical disturbance and observe PID rejection
- **Button 1**: Toggle step setpoint (`1.0 m` ↔ `2.5 m`) to measure rise time & overshoot
- **Button 2**: Reset PID integrator and plant state

## Quick Run

Auto-detects RobotOS Studio (`:7421`) and falls back to `--demo` automatically if Studio is not running.

### macOS / Linux
```bash
./run.sh 9
# Force demo mode:
./run.sh 9 --demo
```

### Windows (PowerShell)
```powershell
.un.ps1 9
# Force demo mode:
.un.ps1 9 --demo
```
