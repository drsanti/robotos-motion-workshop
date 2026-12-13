# Example 12 (Capstone) — Hardware-in-the-Loop (HIL) Safety Cell & Agentic Supervisor

**Track 4 · Capstone Project (Hardware + PySide6 + 3D Sim + LLM/MCP)** · Level: Advanced · Estimated time: 75 min

## 1. Why This Matters in Automation
In real robotic workcells, **safety is never delegated solely to an AI agent or high-level planner**. An independent **Hardware-in-the-Loop (HIL) Safety Supervisor** continuously monitors physical E-STOP buttons and tilt/shock sensors, capable of halting all motion in milliseconds regardless of what the AI agent or operator UI is commanding. This capstone unites all four workshop tracks into one complete industrial cell.

## 2. System Block Diagram (ASCII)
```text
+---------------------------+          +-----------------------------------------+
|   AI Agent (Claude/Codex/ |   MCP    |  RobotOS Studio Built-in 3D Scene MCP   |
|   Cursor/Antigravity)     | -------> |  Drone + Arm tools + E-STOP interlock   |
+---------------------------+          +--------------------+--------------------+
                                                            |
                                                            v
+---------------------------+          +--------------------+--------------------+
|   ws28p Hardware Board    |  /events |           studio-host (:7421)           |
|  - 6-Axis IMU (50 Hz)     | -------> |   USB Serial Bridge + Robotics Bridge   |
|  - BTN 1 (Start / Reset)  | <------- |   TFT (0x90) + Speaker (0x8D / 0x84)    |
|  - BTN 2 (HARD E-STOP)    |  /invoke +----------+--------------------+---------+
+---------------------------+                     |                    |
                                                  v                    v
                                    +-----------------------+  +-----------------------+
                                    | SafetyCellSupervisor  |  | RobotOS Studio 3D Sim |
                                    | (safety_cell.py)      |  | Drone + 6-DOF Arm     |
                                    |  READY→RUNNING→ESTOP  |  +-----------------------+
                                    +-----------+-----------+
                                                |
                                                v
                                    +-----------------------+
                                    | SafetyCellWindow      |
                                    | (ui/main_window.py)   |
                                    +-----------------------+
```

## 3. Hardware E-STOP & Fault Recovery Sequence Diagram (ASCII)
```text
ws28p Hardware          SafetyCellSupervisor       SafetyCellWindow (UI)       studio-host / 3D Sim
      |                          |                           |                           |
      |-- BTN 1 (Cycle Start) -->|                           |                           |
      |                          |-- mode = RUNNING -------->| (Green Banner)            |
      |<-- TFT "CELL RUNNING" ---|                           |                           |
      |                          |                           |                           |
      |-- IMU shock (>2.5g)  OR  |                           |                           |
      |-- BTN 2 (HARD E-STOP) -->|                           |                           |
      |                          |-- mode = ESTOP ---------->| (Red Banner + Log)        |
      |                          |-- emergency_stop() ------------------------------->   |
      |                          |                           |         (ALL MOTION HALT) |
      |<-- TFT "E-STOP LATCHED" -|                           |                           |
      |<-- Speaker E-STOP Siren -|                           |                           |
      |                          |                           |                           |
      |   [Operator inspects cell & levels ws28p board]      |                           |
      |-- BTN 1 (Reset Fault) -->|                           |                           |
      |                          |-- mode = RUNNING -------->| (Green Banner)            |
      |<-- TFT "CELL RUNNING" ---|                           |                           |
```

## 4. State Machine & Safety Thresholds (`safety_cell.py`)
| State | Banner Color | Watchdog Active? | Transitions |
| :--- | :---: | :---: | :--- |
| **`READY`** | Slate | No | **BTN 1** or UI **Cycle Start** → `RUNNING` |
| **`RUNNING`** | Green | **Yes** | Tilt `> 45°`, Shock `> 2.5 g (24.5 m/s²)`, or **BTN 2** → `ESTOP` |
| **`ESTOP`** | Red | Latched | Halts 3D Drone & Arm (`{"stop": true}`), red TFT + siren. **BTN 1** or UI **Reset** → `RUNNING` |

## 5. Quick Run (macOS & Windows)
```bash
# macOS / Linux
./run.sh 12
./run.sh 12 --demo
```
```powershell
# Windows (PowerShell)
.\run.ps1 12
.\run.ps1 12 --demo
```

## 6. Capstone Challenge (With AI Agent)
1. Launch **RobotOS Studio** (Robotics workspace) and **`./run.sh 12`**.
2. Press **Button 1** on the `ws28p` board so the cell enters **`RUNNING`** (Green banner + green TFT).
3. Run **Prompt 1** from [`prompts.md`](prompts.md) in Claude Code, Codex, Cursor, or Antigravity to execute a coordinated Drone + Arm cycle.
4. Mid-mission, trip a real hardware fault by pressing **Button 2** (or tilting the `ws28p` board past `45°`) — watch motion halt immediately and the board sound the E-STOP siren.
5. Run **Prompt 2** from [`prompts.md`](prompts.md) so the AI agent diagnoses the fault via `get_sim_state` + `board_read_imu` and safely recovers the cell.
