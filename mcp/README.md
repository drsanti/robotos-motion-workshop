# MCP Setup — Claude Code, Codex, Cursor & Antigravity

**RobotOS Studio** includes a **Built-in 3D Scene MCP Server** inside `studio-host` — **no Python MCP server or extra setup is required**.

It exposes **17 guardrail-enforced tools** across four providers:
- **3D Scene & Safety (6):** `get_sim_state`, `scene_list_entities`, `scene_set_camera`, `scene_set_lighting`, `emergency_stop`, `clear_emergency_stop`
- **3D Quadrotor Drone (4):** `drone_takeoff`, `drone_move_to`, `drone_velocity`, `drone_land`
- **6-DOF Robot Arm (4):** `arm_set_joints`, `arm_move_pose`, `arm_grip`, `arm_preset_pose`
- **Connected Board (`ws28p`) (3):** `board_read_imu`, `board_tft_status`, `board_speaker_alarm`

---

## Step 1 — Enable Built-in MCP in RobotOS Studio

1. Open **RobotOS Studio** and switch to **Robotics & Sim**.
2. Open **Menu (☰) → Built-in MCP Server**.
3. Ensure **Server Enabled** is ON and **Read-Only Safe Mode** is OFF (so the AI can command drone/arm motion).
4. Click **Copy HTTP MCP Config** (or **Stdio** / **Codex TOML**) directly from the Built-in MCP panel, or use the templates below.

---

## Client Configuration Templates

| AI Client | Config File Location | Endpoint / Template |
| :--- | :--- | :--- |
| **Cursor** | `~/.cursor/mcp.json` or `.cursor/mcp.json` | [configs/cursor.json](configs/cursor.json) (`http://127.0.0.1:7421/robotos/mcp`) |
| **Antigravity** | `~/.gemini/antigravity/mcp_config.json` | [configs/antigravity.json](configs/antigravity.json) (`http://127.0.0.1:7421/robotos/mcp`) |
| **Claude Code** | `~/.claude.json` or project `.mcp.json` | [configs/claude_code.json](configs/claude_code.json) (`http://127.0.0.1:7421/robotos/mcp`) |
| **OpenAI Codex CLI** | `~/.codex/config.toml` | [configs/codex.toml](configs/codex.toml) (`http://127.0.0.1:7421/robotos/mcp`) |

### Quick CLI Registration (Claude Code)

```bash
claude mcp add --transport http robotos-studio http://127.0.0.1:7421/robotos/mcp
```
