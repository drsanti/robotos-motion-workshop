# Lab 10 — LLM / MCP Setup & Natural-Language 3D Drone Inspection Mission

**Track 4: LLM / MCP Agentic Control (Claude Code, Codex, Cursor, Antigravity)** · Estimated time: 50 min

## Objective
Connect your AI coding agent (**Claude Code**, **OpenAI Codex CLI**, **Cursor**, or **Antigravity**) to `mcp/workshop_mcp_server.py` and command RobotOS Studio's 3D Drone through a multi-waypoint warehouse inspection mission while enforcing workspace safety limits and updating the `ws28p` TFT display.

## Step 1 — Register the MCP Server (macOS & Windows)
Follow [mcp/README.md](../../mcp/README.md) and copy the config template for your agent:
- **Claude Code:** `mcp/configs/claude_code.json`
- **Codex CLI:** `mcp/configs/codex.toml`
- **Cursor:** `mcp/configs/cursor.json`
- **Antigravity:** `mcp/configs/antigravity.json`

## Quick Run

Auto-detects RobotOS Studio (`:7421`) and falls back to `--demo` automatically if Studio is not running.

### macOS / Linux
```bash
./run.sh 10
# Force demo mode:
./run.sh 10 --demo
```

### Windows (PowerShell)
```powershell
.un.ps1 10
# Force demo mode:
.un.ps1 10 --demo
```


## Step 3 — Prompt Your AI Agent
Open [`prompts.md`](prompts.md) and run Prompts 1–3 in Claude Code, Codex, Cursor, or Antigravity while watching RobotOS Studio's 3D Drone and your `ws28p` TFT screen.
