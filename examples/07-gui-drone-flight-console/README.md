# Lab 07 — PySide6 3D Drone Flight Console & IMU Tilt-to-Fly

**Track 3: PySide6 GUI for 3D Drone & Robot Arm Sim** · Estimated time: 55 min

## Objective
Build a Ground Control Station (GCS) in **PySide6** that flies RobotOS Studio's 3D simulated drone using either on-screen waypoint controls or **live `ws28p` IMU tilt-to-fly**:
- **Tilt Forward/Back (`pitch`)** → `vx`, **Tilt Left/Right (`roll`)** → `vy` (with configurable deadband & max speed)
- **Button 1**: Arm & Takeoff to `1.5 m`
- **Button 2**: Immediate Land / E-Stop + warning card on the `ws28p` TFT

## Quick Run

Auto-detects RobotOS Studio (`:7421`) and falls back to `--demo` automatically if Studio is not running.

### macOS / Linux
```bash
./run.sh 7
# Force demo mode:
./run.sh 7 --demo
```

### Windows (PowerShell)
```powershell
.un.ps1 7
# Force demo mode:
.un.ps1 7 --demo
```
