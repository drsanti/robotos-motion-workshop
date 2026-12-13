# Example 11 — LLM / MCP 6-DOF Robot Arm Pick-and-Place & Palletizing

**Track 4 · LLM / MCP Agentic Control (Claude Code · Codex · Cursor · Antigravity)** · Level: Intermediate · Estimated time: 50 min

## 1. Why This Matters in Automation
Palletizing (picking parts from an infeed conveyor and placing them in an `M × N` grid) is one of the most common industrial robot applications. Instead of hardcoding every coordinate by hand, this example demonstrates combining **parametric grid generation** (`palletizer_logic.py`) with **MCP-driven AI orchestration** (`arm_move_pose`, `arm_set_joints`, `arm_grip`, `board_tft_status`) while enforcing joint and reach limits.

## 2. System Block Diagram (ASCII)
```text
+-------------------------------------+       +-----------------------------------+
|  AI Agent (MCP) or palletizer_logic |       |  Safety Envelope (MCP Server)     |
|  - generate_pallet_slots(2x2)       | ----> |  - |J1..J6| <= 135 deg            |
|  - Pick -> Lift -> Transit -> Place |       |  - Reach <= 1.1 m, Z in [0.02,1.2]|
+-------------------------------------+       +-----------------+-----------------+
                                                                |
                                              +-----------------+-----------------+
                                              | POST /robotics/scene (armTargetRad)|
                                              v                                   v
                                    +--------------------+              +------------------+
                                    | RobotOS Studio 3D  |              | ws28p Board      |
                                    | 6-DOF Robot Arm    |              | TFT + OK Chime   |
                                    +--------------------+              +------------------+
```

## 3. Pick-and-Place Cycle Sequence Diagram (ASCII)
```text
Controller / AI Agent          StudioSimClient / MCP           RobotOS Studio 3D Arm         ws28p Board
         |                              |                                |                        |
         |-- arm_grip(1.0) [OPEN] ----->|--- /robotics/scene ----------->| (open gripper)         |
         |-- arm_move_pose(pick+0.18) ->|--- armTargetRad (approach) --->| (move above pickup)    |
         |-- arm_move_pose(pick) ------>|--- armTargetRad (descend) ---->| (descend to part)      |
         |-- arm_grip(0.1) [CLOSE] ---->|--- /robotics/scene ----------->| (grasp part)           |
         |-- arm_move_pose(slot+0.18) ->|--- armTargetRad (transit) ---->| (move above pallet)    |
         |-- arm_move_pose(slot) ------>|--- armTargetRad (place) ------>| (place in slot r,c)    |
         |-- arm_grip(1.0) [RELEASE] -->|--- /robotics/scene ----------->| (release part)         |
         |-- board_tft_status("DONE") ->|--- /invoke board_tft_text ----------------------------->|
         |-- board_speaker_alarm("ok")->|--- /invoke board_speaker_tone ------------------------->|
```

## 4. Engineering Concepts
- **Approach / Retreat Clearance (`+0.18 m` Z offset):** Industrial pick-and-place never moves diagonally across a workcell at table height; it always approaches vertically from above, descends, grasps, retracts vertically, transits, and descends to place.
- **Parametric Grid Generation (`generate_pallet_slots`):** Computes `(origin_x + r * pitch_m, origin_y + c * pitch_m, z_place)` for any `rows × cols` pattern.
- **Reach & Joint Guardrails:** Both `StudioSimClient` and RobotOS Studio's **Built-in 3D Scene MCP** enforce joint limits (`±135°`) and end-effector reach bounds before sending commands.

## 5. Quick Run (macOS & Windows)
Open **RobotOS Studio** → **Robotics** workspace → **Robot Arm** scene, then run:

### macOS / Linux
```bash
./run.sh 11
./run.sh 11 --demo
```

### Windows (PowerShell)
```powershell
.\run.ps1 11
.\run.ps1 11 --demo
```

## 6. Prompt Your AI Agent
Open [`prompts.md`](prompts.md) and run Prompts 1–2 in Claude Code, Codex, Cursor, or Antigravity to execute natural-language pick-and-place and 2×2 palletizing via MCP.
