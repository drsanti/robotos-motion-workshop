# Lab 11 — LLM / MCP 6-DOF Robot Arm Pick-and-Place & Palletizing

**Track 4: LLM / MCP Agentic Control (Claude Code, Codex, Cursor, Antigravity)** · Estimated time: 50 min

## Objective
Use your AI coding agent via MCP (`arm_move_pose`, `arm_set_joints`, `arm_grip`, `board_tft_status`) to plan and execute a multi-slot **2×2 palletizing cycle** on RobotOS Studio's 3D Robot Arm, and verify the grid geometry with a pure-Python palletizer module (`palletizer_logic.py`).

## Run Local Verification

### macOS / Linux
```bash
.venv/bin/python labs/11-mcp-robot-arm-automation/solution/palletizer_logic.py --demo
```

### Windows (PowerShell)
```powershell
.venv\Scripts\python.exe labs\11-mcp-robot-arm-automation\solution\palletizer_logic.py --demo
```

## Prompt Your AI Agent
See [`prompts.md`](prompts.md) for guided pick-and-place and fault-recovery prompts.
