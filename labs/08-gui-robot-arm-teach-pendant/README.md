# Lab 08 — PySide6 6-DOF Robot Arm Teach Pendant & Waypoint Sequencer

**Track 3: PySide6 GUI for 3D Drone & Robot Arm Sim** · Estimated time: 55 min

## Objective
Build an industrial **6-DOF Robot Arm Teach Pendant** in **PySide6** connected to RobotOS Studio's 3D Robot Arm:
- Jog joints `J1..J6` (`-135°..+135°`) and Gripper (`0..100%`) in real time
- Record, reorder, and play back multi-step pick-and-place waypoint sequences (JSON export/import)
- **Button 1**: Record current arm pose as a waypoint (`WP #N`) + beep confirmation
- **Button 2**: Step to the next waypoint in the taught program

## Run Instructions

### macOS / Linux
```bash
.venv/bin/python labs/08-gui-robot-arm-teach-pendant/solution/main.py --demo
```

### Windows (PowerShell)
```powershell
.venv\Scripts\python.exe labs\08-gui-robot-arm-teach-pendant\solution\main.py --demo
```

## Starter Tasks
1. Open `starter/controller.py` and complete `TeachPendantController.record_waypoint()` to append a copy of `self.current` into `self.waypoints`.
2. Complete `TeachPendantController.step_next()` to cycle through `self.waypoints`, command `self.sim.arm_set_joints()`, and display the active waypoint on the `ws28p` TFT.
