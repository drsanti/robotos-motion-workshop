# Example 10 — LLM / MCP Setup & Natural-Language 3D Drone Inspection Mission

**Track 4 · LLM / MCP Agentic Control (Claude Code · Codex · Cursor · Antigravity)** · Level: Intermediate · Estimated time: 50 min

## 1. Why This Matters in Automation
Modern automation engineers increasingly pair **LLM coding agents** with **deterministic safety-bounded MCP tool servers**. The LLM handles high-level mission planning, natural-language task decomposition, and anomaly explanation, while **RobotOS Studio's Built-in 3D Scene MCP Server** (`http://127.0.0.1:7421/robotos/mcp`) enforces hard physical guardrails (workspace radius, ceiling altitude, Read-Only Safe Mode, and E-STOP latch) that the AI can never bypass.

## 2. System Block Diagram (ASCII)
```text
+--------------------------------------------------+
|  AI Agent (Claude Code / Codex / Cursor / AGY)   |
|  Natural-language mission planning & reasoning   |
+------------------------+-------------------------+
                         | MCP (HTTP :7421/robotos/mcp or stdio)
                         v
+------------------------+-------------------------+
|  RobotOS Studio Built-in MCP (Safety Guardrails) |
|  - Max altitude <= 4.0 m  |  Max radius <= 6.0 m |
|  - Read-Only Safe Mode & E-STOP latch            |
+-----------+-------------------------+------------+
            | HTTP /invoke            | HTTP /robotics/cmd & /state
            v                         v
+-----------------------+   +----------------------+
| ws28p Board (IMU/TFT) |   | RobotOS Studio 3D Sim|
|  - TFT mission status |   |  - 3D Drone viewport |
|  - Speaker chimes     |   |  - Closed-loop flight|
+-----------------------+   +----------------------+
```

## 3. Agentic Mission Sequence Diagram (ASCII)
```text
Engineer          AI Agent (LLM)       RobotOS Studio Built-in MCP        3D Drone & ws28p Board
   |                    |                            |                                   |
   |-- "Fly 4-point --->|                            |                                   |
   |   perimeter"       |-- get_sim_state() -------->|--- GET /robotics/state ---------->|
   |                    |<-- pose + limits + IMU ----|<-- JSON snapshot -----------------|
   |                    |                            |                                   |
   |                    |-- drone_takeoff(1.8) ----->|-- check E-STOP & altitude <= 4m   |
   |                    |                            |--- fly_to(0,0,1.8) + TFT + beep ->|
   |                    |<-- {ok: true} -------------|                                   |
   |                    |                            |                                   |
   |                    |-- drone_move_to(12,0,8) -->|                                   |
   |                    |                            |-- [BLOCKED: radius > 6m, z > 4m]  |
   |                    |<-- ValueError (rejected) --|                                   |
   |                    |                            |                                   |
   |                    |-- drone_move_to(2,0,1.8) ->|--- fly_to(2,0,1.8) + TFT -------->|
   |                    |-- drone_land() ----------->|--- land + TFT "LANDED" ---------->|
   |<-- Mission report -|                            |                                   |
```

## 4. Files in This Example
| File | Purpose |
| :--- | :--- |
| `mission_validator.py` | Standalone Python pre-flight waypoint validator & mission executor (`validate_waypoints` enforces `SafetyLimits` before commanding the 3D Drone). |
| `prompts.md` | Ready-to-paste engineering prompts for **Claude Code**, **Codex**, **Cursor**, and **Antigravity** (Pre-Flight, 4-Corner Perimeter, Safety Guardrail Stress Test). |
| `../../mcp/README.md` | Built-in RobotOS Studio MCP setup (`http://127.0.0.1:7421/robotos/mcp`, 17 tools). |

## 5. Step 1 — Register the MCP Server (macOS & Windows)
Copy the config template for your AI client from [`mcp/README.md`](../../mcp/README.md):
- **Claude Code:** `mcp/configs/claude_code.json`
- **Codex CLI:** `mcp/configs/codex.toml`
- **Cursor:** `mcp/configs/cursor.json`
- **Antigravity:** `mcp/configs/antigravity.json`

## 6. Step 2 — Run the Local Mission Validator

### macOS / Linux
```bash
./run.sh 10
./run.sh 10 --demo
```

### Windows (PowerShell)
```powershell
.\run.ps1 10
.\run.ps1 10 --demo
```

## 7. Step 3 — Run the AI Agent Prompts
Open [`prompts.md`](prompts.md) and run Prompts 1–3 in Claude Code, Codex, Cursor, or Antigravity while watching RobotOS Studio's 3D Drone and your `ws28p` TFT screen.
