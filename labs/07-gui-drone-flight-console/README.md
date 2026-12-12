# Lab 07 — PySide6 3D Drone Flight Console & IMU Tilt-to-Fly

**Track 3: PySide6 GUI for 3D Drone & Robot Arm Sim** · Estimated time: 55 min

## Objective
Build a Ground Control Station (GCS) in **PySide6** that flies RobotOS Studio's 3D simulated drone using either on-screen waypoint controls or **live `ws28p` IMU tilt-to-fly**:
- **Tilt Forward/Back (`pitch`)** → `vx`, **Tilt Left/Right (`roll`)** → `vy` (with configurable deadband & max speed)
- **Button 1**: Arm & Takeoff to `1.5 m`
- **Button 2**: Immediate Land / E-Stop + warning card on the `ws28p` TFT

## Run Instructions

### macOS / Linux
```bash
# Open RobotOS Studio -> 3D Robotics workspace, then run:
.venv/bin/python labs/07-gui-drone-flight-console/solution/main.py
# Or run standalone without RobotOS Studio:
.venv/bin/python labs/07-gui-drone-flight-console/solution/main.py --demo
```

### Windows (PowerShell)
```powershell
.venv\Scripts\python.exe labs\07-gui-drone-flight-console\solution\main.py
.venv\Scripts\python.exe labs\07-gui-drone-flight-console\solution\main.py --demo
```

## Starter Tasks
1. Open `starter/controller.py` and complete `DroneFlightController.tilt_to_velocity()` with a `5.0°` deadband and velocity clamping to `[-1.5, +1.5] m/s`.
2. Complete `DroneFlightController.on_button()` so **Button 1** calls `self.takeoff()` and **Button 2** calls `self.land()`.
