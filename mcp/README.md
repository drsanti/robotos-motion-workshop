# MCP Server Setup — Claude Code, Codex, Cursor & Antigravity

This directory contains `workshop_mcp_server.py`, a Python **Model Context Protocol (MCP)** server that gives AI coding agents safe, guardrail-enforced tools to control:

- **RobotOS Studio 3D Drone** (`drone_takeoff`, `drone_move_to`, `drone_land`)
- **RobotOS Studio 3D 6-DOF Robot Arm** (`arm_set_joints`, `arm_move_pose`, `arm_grip`)
- **`ws28p` Hardware Board** (`board_read_imu`, `board_tft_status`, `board_speaker_alarm`)
- **Industrial Safety Interlock** (`get_sim_state`, `emergency_stop`, `clear_emergency_stop`)

---

## Prerequisites (macOS & Windows)

1. Run the workshop setup script (`./setup.sh` on macOS or `.\setup.ps1` on Windows PowerShell).
2. Open **RobotOS Studio** and switch to the **3D Robotics** workspace (with `studio-host` running on `http://127.0.0.1:7421`).
   - *No RobotOS Studio running yet?* Set `"ROBOTOS_DEMO": "1"` in the MCP server `env` block to test every tool in synthetic demo mode.

---

## Client Configuration Templates

Replace `<WORKSHOP_DIR>` with the absolute path to your cloned `robotos-motion-workshop` folder:
- **macOS example:** `/Users/<you>/robotos-motion-workshop`
- **Windows example:** `C:\\Users\\<you>\\robotos-motion-workshop`

| AI Client | Config File Location | Template |
| :--- | :--- | :--- |
| **Claude Code** | `~/.claude.json` or project `.mcp.json` | [configs/claude_code.json](configs/claude_code.json) |
| **OpenAI Codex CLI** | `~/.codex/config.toml` | [configs/codex.toml](configs/codex.toml) |
| **Cursor** | `~/.cursor/mcp.json` or `.cursor/mcp.json` | [configs/cursor.json](configs/cursor.json) |
| **Antigravity** | `~/.gemini/antigravity/mcp_config.json` | [configs/antigravity.json](configs/antigravity.json) |

### Quick CLI Registration (Claude Code)

**macOS:**
```bash
claude mcp add robotos-workshop -- /ABS/PATH/TO/robotos-motion-workshop/.venv/bin/python /ABS/PATH/TO/robotos-motion-workshop/mcp/workshop_mcp_server.py
```

**Windows (PowerShell):**
```powershell
claude mcp add robotos-workshop -- C:\ABS\PATH\TO\robotos-motion-workshop\.venv\Scripts\python.exe C:\ABS\PATH\TO\robotos-motion-workshop\mcp\workshop_mcp_server.py
```
