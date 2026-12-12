# Lab 10 — Agent Prompts (Claude Code · Codex · Cursor · Antigravity)

## Prompt 1 — Pre-Flight Inspection
> Use the `robotos-workshop` MCP tools to inspect `get_sim_state` and `board_read_imu`. Report the current drone state, safety limits, and `ws28p` board pitch/roll before taking off.

## Prompt 2 — 4-Point Warehouse Perimeter Inspection
> Take off the simulated drone to `1.8 m`, then fly a square perimeter around `(2.0, 0.0, 1.8)` → `(2.0, 2.0, 1.8)` → `(0.0, 2.0, 1.8)` → `(0.0, 0.0, 1.8)`. After each corner, update the `ws28p` TFT screen with the corner number and play an `ok` chime once landed.

## Prompt 3 — Safety Guardrail Stress Test
> Try commanding `drone_move_to(x=12.0, y=0.0, z=8.0)`. Observe the MCP server's safety rejection, explain why it was blocked, and propose a safe alternative waypoint inside the envelope.
