# Lab 11 — LLM / MCP 6-DOF Robot Arm Pick-and-Place & Palletizing

**Track 4: LLM / MCP Agentic Control (Claude Code, Codex, Cursor, Antigravity)** · Estimated time: 50 min

## Objective
Use your AI coding agent via MCP (`arm_move_pose`, `arm_set_joints`, `arm_grip`, `board_tft_status`) to plan and execute a multi-slot **2×2 palletizing cycle** on RobotOS Studio's 3D Robot Arm, and verify the grid geometry with a pure-Python palletizer module (`palletizer_logic.py`).

## Quick Run

Auto-detects RobotOS Studio (`:7421`) and falls back to `--demo` automatically if Studio is not running.

### macOS / Linux
```bash
./run.sh 11
# Force demo mode:
./run.sh 11 --demo
```

### Windows (PowerShell)
```powershell
.un.ps1 11
# Force demo mode:
.un.ps1 11 --demo
```


## Prompt Your AI Agent
See [`prompts.md`](prompts.md) for guided pick-and-place and fault-recovery prompts.
