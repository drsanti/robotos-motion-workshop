# Example 09 — PySide6 Closed-Loop PID Altitude & Disturbance Tuner

**Track 3 · PySide6 GUIs for RobotOS Studio 3D Simulation** · Level: Intermediate/Advanced · Estimated time: 60 min

## 1. Why This Matters in Automation
Proportional-Integral-Derivative (**PID**) control is the backbone of industrial motion, temperature, pressure, and flight loops. This workbench lets you tune `Kp`, `Ki`, and `Kd` live while injecting real **physical disturbances** by tilting your `ws28p` board — visualizing **Setpoint (Green)**, **Measured Altitude (Blue)**, and **Control Effort (Red)** in real time as the 3D Drone responds in RobotOS Studio.

## 2. System Block Diagram (ASCII)
```text
                    +-------------------------------------------------------+
                    |              PidTunerWindow (PySide6 UI)              |
                    |  [Kp] [Ki] [Kd] [Setpoint] [Reset]  +  ScaledPlot     |
                    +--------------------------+----------------------------+
                                               | live gains & setpoint
                                               v
+------------------+   pitch (wind)    +-------+----------------------------+
|  ws28p Hardware  | ----------------> | PidWorkbenchController             |
|  - 6-Axis IMU    |   BTN 1 (Step)    |  e = SP - PV                       |
|  - BTN 1 / BTN 2 | ----------------> |  u = Kp*e + Ki*∫e dt + Kd*de/dt    |
+------------------+   BTN 2 (Reset)   |  2nd-order plant + anti-windup     |
                                       +-------+----------------------------+
                                               | POST /robotics/cmd
                                               v
                                       +------------------------------------+
                                       | studio-host (:7421) → 3D Drone Sim |
                                       +------------------------------------+
```

## 3. Control Loop Sequence Diagram (ASCII)
```text
Operator / ws28p        PidTunerWindow (UI)      PidWorkbenchController       studio-host / 3D Drone
       |                        |                          |                            |
       |--- BTN 1 pressed ----->|                          |                            |
       |                        |                          |-- toggle SP (1.0↔2.5m) --->|
       |                        |                          |-- TFT "PID STEP" --------->|
       |                        |                          |                            |
       |--- IMU tilt (pitch) -->|                          |-- update wind disturbance  |
       |                        |                          |                            |
       |                        |--- QTimer tick (50ms) -->|                            |
       |                        |                          |-- e = SP - altitude        |
       |                        |                          |-- u = pid.update(e, dt)    |
       |                        |                          |-- integrate plant physics  |
       |                        |                          |-- drone_move_to(0,0,alt) ->|
       |                        |<-- sp/pv/u histories ----|                            |
       |                        |-- redraw ScaledPlot      |                            |
```

## 4. Engineering Concepts
- **Discrete PID with Anti-Windup (`common/dsp.py:PidController`):**
  - `P = Kp * error` (fast response; too high causes oscillation)
  - `I = Ki * clamp(∫error dt, ±integral_limit)` (eliminates steady-state error from wind/gravity bias without integrator windup)
  - `D = Kd * (error - prev_error) / dt` (damps overshoot; sensitive to noise)
  - Output effort `u` is clamped to `[-2.0, +2.0]`.
- **Live Disturbance Injection:** Tilting the `ws28p` board maps `pitch` into a vertical updraft/downdraft disturbance (`±0.6 m/s²`). Observe how `Ki > 0` rejects sustained tilt disturbance while `Ki = 0` leaves steady-state droop!
- **Plot Y-Axis Scaling:** Uncheck **Auto Scale** on the plot to lock `Min = -2.0`, `Max = 4.5` so you can compare overshoot across different `(Kp, Ki, Kd)` settings without the axis jumping.

## 5. Controls & Hardware Mapping
| Control / Button | Action |
| :--- | :--- |
| **`Kp`, `Ki`, `Kd` Spinboxes** | Tune PID gains live while the loop is running at 20 Hz |
| **`Setpoint (m)`** or **ws28p Button 1** | Apply a step change (`1.0 m` ↔ `2.5 m`) to measure rise time & overshoot |
| **`Reset`** or **ws28p Button 2** | Reset PID integrator, plant altitude (`0.0 m`), and plot history |
| **`ws28p` Tilt (Pitch)** | Inject continuous vertical wind disturbance into the plant |
| **Auto Scale + Min / Max** | Lock or auto-scale the Altitude/Effort Y-axis |

## 6. Quick Run (macOS & Windows)
```bash
# macOS / Linux
./run.sh 9
./run.sh 9 --demo
```
```powershell
# Windows (PowerShell)
.\run.ps1 9
.\run.ps1 9 --demo
```

## 7. Hands-On Experiments
1. **P-Only Droop:** Set `Ki = 0.0`, `Kd = 0.0`, `Kp = 1.5`. Tilt the `ws28p` board 30° and observe the permanent steady-state error between Green (Setpoint) and Blue (Altitude).
2. **Eliminate Droop with Integral:** Increase `Ki` to `0.40` while holding the board tilted — watch Blue climb back onto Green.
3. **Damp Overshoot with Derivative:** Press **Button 1** to step `1.0 m → 2.5 m` with `Kp = 4.0, Kd = 0.0`, then raise `Kd` to `0.8` and compare the step response.
