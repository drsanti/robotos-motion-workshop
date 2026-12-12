# Example 07 — PySide6 3D Drone Flight Console & IMU Tilt-to-Fly

**Track 3 · PySide6 GUIs for RobotOS Studio 3D Simulation** · Level: Intermediate · Estimated time: 55 min

## 1. Why This Matters in Automation
Teleoperation and Ground Control Stations (GCS) bridge physical human-input hardware (joysticks, IMU wands, pendant buttons) with 3D digital twins and real autonomous vehicles. This example builds a PySide6 Drone GCS that flies **RobotOS Studio's 3D Drone** using either Cartesian waypoints or **live `ws28p` IMU tilt-to-fly**, while enforcing workspace safety limits and syncing live 3D pose telemetry.

## 2. System Block Diagram (ASCII)
```text
+------------------+    /events WS    +-------------------------------------+
|  ws28p Hardware  | ---------------> |   DroneFlightController             |
|  - 6-Axis IMU    |                  |   (controller.py — zero Qt)         |
|  - BTN 1 Takeoff |                  |  - Tilt deadband (5°) -> (vx, vy)   |
|  - BTN 2 Land    | <--------------- |  - 15 Hz rate-limited velocity TX   |
+------------------+   TFT + Beep     +---------+-----------------+---------+
                                                |                 ^
                                     StudioSimClient       UI Actions / Poll
                                                |                 |
                                                v                 v
+-----------------------------------+  +--------+-------------------------+
|  studio-host (:7421 /robotics/*)  |  |  DroneConsoleWindow (PySide6)    |
|  -> RobotOS Studio 3D Drone Sim   |  |  Takeoff | Land | E-STOP | Tilt  |
+-----------------------------------+  +----------------------------------+
```

## 3. Sequence Diagram (ASCII)
```text
ws28p / Operator        DroneConsoleWindow       DroneFlightController       StudioSimClient / 3D Drone
       |                        |                         |                              |
       |-- Check Tilt-to-Fly -->|--- set_tilt_mode(True)->|-- tilt_mode = True           |
       |-- Tilt board (15°) --->|                         |-- tilt_to_velocity() -> vx,vy|
       |                        |                         |-- POST /robotics/cmd (15Hz)->| (Drone flies!)
       |                        |<-- QTimer _refresh() ---|<-- GET /robotics/telemetry --| (live X/Y/Z)
       |                        |                         |                              |
       |-- Click Waypoint ----->|--- goto(1.5, 0, 1.5) -->|-- _fly_worker() closed-loop->| (fly & hover)
       |-- BTN 2 pressed ------>|                         |-- land() -> fly to Z=0.0 --->| (Drone lands)
       |<-- TFT "DRONE LANDED" -|                         |                              |
```

| File | Responsibility |
| :--- | :--- |
| `controller.py` | `DroneFlightController`: tilt-to-velocity mapping with 5° deadband and `±1.5 m/s` clamping, 15 Hz rate-limited command transmission, waypoint & E-STOP logic. |
| `ui/main_window.py` | PySide6 GCS window with Takeoff/Land/E-STOP buttons, Tilt-to-Fly toggle, Cartesian waypoint inputs, and live pose readout polled from `/robotics/telemetry`. |
| `main.py` | Wires `Ws28pBoardClient`, `StudioSimClient`, `DroneFlightController`, and `DroneConsoleWindow`. |

## 3. Engineering Concepts
- **Deadband & Proportional Velocity Scaling (`tilt_to_velocity`):**
  - Tilts smaller than `±5.0°` output `0.0 m/s` (prevents drift while holding the board level).
  - Tilts from `5°` to `30°` scale linearly up to `±1.5 m/s` (`v = clamp((deg / 30) * 1.5, -1.5, +1.5)`).
- **Y-Up vs. Z-Up Coordinate Translation (`common/sim_client.py`):**
  - RobotOS Studio's 3D scene uses **Y-up** (`x_m` = right, `y_m` = altitude, `z_m` = forward/back).
  - `StudioSimClient` transparently translates workshop `(x, y, z_alt)` and `(vx, vy, vz)` into Studio's `vx_mps`, `vy_mps` (vertical), and `vz_mps` (forward/back) commands.
- **Closed-Loop Waypoint Flight:** `drone_move_to(x, y, z)` runs a non-blocking proportional controller reading `/robotics/telemetry` until the 3D Drone converges within `8 cm` of target and hovers.

## 4. Controls & Hardware Mapping
| Control / Button | Action |
| :--- | :--- |
| **Takeoff 1.5m** or **ws28p Button 1** | Smoothly lifts the 3D Drone to `1.5 m` altitude + updates `ws28p` TFT |
| **Land** or **ws28p Button 2** | Lands the 3D Drone smoothly to `0.0 m` + updates `ws28p` TFT |
| **E-STOP** (Red button) | Immediately latches stop (`{"stop": true}`), disables Tilt-to-Fly, and sounds `ws28p` siren |
| **Enable ws28p IMU Tilt-to-Fly** | Immediately flies the 3D Drone by tilting the physical `ws28p` board; unchecking hovers (`0, 0, 0`) |
| **Fly to Waypoint (X, Y, Z)** | Flies the 3D Drone to the target Cartesian coordinates using closed-loop velocity control |

## 5. Quick Run (macOS & Windows)
Open **RobotOS Studio** (`http://localhost:1420/` or desktop app) → **Robotics** workspace → **Drone** scene, then run:

### macOS / Linux
```bash
./run.sh 7
# Standalone without RobotOS Studio:
./run.sh 7 --demo
```

### Windows (PowerShell)
```powershell
.\run.ps1 7
.\run.ps1 7 --demo
```

## 6. Hands-On Experiments
1. **Waypoint Precision Test:** Enter `(1.5, 0.5, 2.0)` and click **Fly to Waypoint**. Watch the 3D Drone in RobotOS Studio fly smoothly to the target while the console's live `Pose` converges.
2. **IMU Tilt-to-Fly:** Check **Enable ws28p IMU Tilt-to-Fly** and gently tilt the `ws28p` board forward, backward, left, and right. Uncheck to hover instantly.
3. **Hardware Button Flight:** Press **Button 2** on the board to land, then **Button 1** to take off again — notice there is zero serial port conflict between RobotOS Studio and Python because both share `studio-host :7421`.
