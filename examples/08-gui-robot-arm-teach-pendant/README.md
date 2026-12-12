# Example 08 — PySide6 6-DOF Robot Arm Teach Pendant & Waypoint Sequencer

**Track 3 · PySide6 GUIs for RobotOS Studio 3D Simulation** · Level: Intermediate · Estimated time: 55 min

## 1. Why This Matters in Automation
Every industrial robot arm (Fanuc, KUKA, ABB, UR) is programmed via a **Teach Pendant**: operators jog individual joints (`J1–J6`) and the end-effector gripper into target poses, save them as named waypoints, and play back or export the program as a repeatable recipe. This example builds a clean PySide6 Teach Pendant connected to RobotOS Studio's 3D 6-DOF Robot Arm with physical `ws28p` button triggers.

## 2. System Block Diagram (ASCII)
```text
+-------------------------------------+       +-------------------------+
|  TeachPendantWindow (PySide6 UI)    |       |  ws28p Hardware Board   |
|  - J1..J6 Sliders (-135°..+135°)    |       |  - BTN 1: Record WP     |
|  - Gripper Slider (0%..100%)        |       |  - BTN 2: Step Next WP  |
|  - Waypoint List + Save JSON        |       |  - TFT + Speaker Beep   |
+------------------+------------------+       +------------+------------+
                   |                                       |
                   +-------------------+-------------------+
                                       v
                     +-----------------+-----------------+      +--------------------+
                     |  TeachPendantController           | ---> | exports/           |
                     |  (controller.py — zero Qt)        |      | arm_program.json   |
                     +-----------------+-----------------+      +--------------------+
                                       | POST /robotics/scene (armTargetRad)
                                       v
                     +-----------------+-----------------+
                     |  RobotOS Studio 3D 6-DOF Arm Sim  |
                     +-----------------------------------+
```

## 3. Sequence Diagram (ASCII)
```text
Operator / ws28p        TeachPendantWindow      TeachPendantController       RobotOS Studio 3D Arm
       |                        |                         |                            |
       |-- Drag J1..J6 slider ->|--- set_joint(j, deg) -->|-- clamp [-135°, +135°]     |
       |                        |                         |-- POST armTargetRad ------>| (Arm jogs live)
       |                        |                         |                            |
       |-- BTN 1 pressed ------>|                         |-- record_waypoint()        |
       |                        |<-- QTimer refresh ------|-- waypoints.append(copy)   |
       |<-- TFT "WP SAVED"+Beep-|                         |                            |
       |                        |                         |                            |
       |-- BTN 2 pressed ------>|                         |-- step_next() (mod N)      |
       |                        |                         |-- POST armTargetRad ------>| (Arm moves to WP)
       |<-- TFT "ARM PLAYBACK" -|                         |                            |
```

| File | Responsibility |
| :--- | :--- |
| `controller.py` | `TeachPendantController`: enforces joint angle limits (`±135°`), stores taught `ArmJoints` snapshots, steps through sequences, exports JSON programs, and updates the `ws28p` TFT/speaker. |
| `ui/main_window.py` | PySide6 Teach Pendant UI with 6 joint jog sliders, gripper slider, waypoint list, and program controls. |
| `main.py` | Wires `Ws28pBoardClient`, `StudioSimClient`, `TeachPendantController`, and `TeachPendantWindow`. |

## 3. Engineering Concepts
- **Joint-Space Control & Software Limits:** Every joint command is clamped to `[-135°, +135°]` in `controller.py` before converting to radians (`armTargetRad`) for RobotOS Studio's 3D arm kinematics.
- **Immutable Waypoint Snapshots:** `record_waypoint()` copies the current `ArmJoints` dataclass rather than storing a mutable reference, so subsequent jogging never mutates already-taught waypoints.
- **Portable JSON Recipes:** Programs export to `exports/arm_program.json` as standard JSON arrays of `{j1..j6, gripper}` dictionaries.

## 4. Controls & Hardware Mapping
| Control / Button | Action |
| :--- | :--- |
| **J1–J6 Sliders** | Jog each robot arm joint live in RobotOS Studio's 3D viewport |
| **Grip Slider** | Open (`100%`) / close (`0%`) the end-effector gripper |
| **Record Waypoint** or **ws28p Button 1** | Save current arm pose as `WP #N`, display on `ws28p` TFT, and play 988 Hz beep |
| **Step Next** or **ws28p Button 2** | Move the 3D Arm to the next taught waypoint (loops back to `WP #1`) |
| **Save JSON Program** | Export all taught waypoints to `exports/arm_program.json` |

## 5. Quick Run (macOS & Windows)
Open **RobotOS Studio** (`http://localhost:1420/`) → **Robotics** workspace → **Robot Arm** scene, then run:

### macOS / Linux
```bash
./run.sh 8
./run.sh 8 --demo
```

### Windows (PowerShell)
```powershell
.\run.ps1 8
.\run.ps1 8 --demo
```

## 6. Hands-On Experiments
1. **Teach a 4-Step Pick & Place:** Jog `J1–J5` to a *Home* pose and press **Button 1** (`WP #1`), jog to *Pick* and press **Button 1** (`WP #2`), jog to *Lift* (`WP #3`), and jog to *Place* (`WP #4`).
2. **Step Playback:** Press **Button 2** repeatedly to step the 3D Robot Arm smoothly through `WP #1 → #2 → #3 → #4` while watching the active step number on your `ws28p` TFT.
3. **Export Recipe:** Click **Save JSON Program** and inspect `exports/arm_program.json`.
