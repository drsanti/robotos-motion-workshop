# Lab 08 — PySide6 6-DOF Robot Arm Teach Pendant & Waypoint Sequencer

**Track 3: PySide6 GUI for 3D Drone & Robot Arm Sim** · Estimated time: 55 min

## Objective
Build an industrial **6-DOF Robot Arm Teach Pendant** in **PySide6** connected to RobotOS Studio's 3D Robot Arm:
- Jog joints `J1..J6` (`-135°..+135°`) and Gripper (`0..100%`) in real time
- Record, reorder, and play back multi-step pick-and-place waypoint sequences (JSON export/import)
- **Button 1**: Record current arm pose as a waypoint (`WP #N`) + beep confirmation
- **Button 2**: Step to the next waypoint in the taught program

## Quick Run

Auto-detects RobotOS Studio (`:7421`) and falls back to `--demo` automatically if Studio is not running.

### macOS / Linux
```bash
./run.sh 8
# Force demo mode:
./run.sh 8 --demo
```

### Windows (PowerShell)
```powershell
.un.ps1 8
# Force demo mode:
.un.ps1 8 --demo
```
