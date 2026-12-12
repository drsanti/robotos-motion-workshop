# Lab 11 — Agent Prompts (6-DOF Robot Arm Palletizing)

## Prompt 1 — Single Pick-and-Place Cycle
> Using `robotos-workshop` MCP tools, open the gripper (`arm_grip(1.0)`), move above the pickup station `(0.35, -0.25, 0.35)`, descend to `z=0.14`, close the gripper (`0.1`), lift to `z=0.35`, move to drop station `(0.35, 0.25, 0.35)`, descend to `z=0.16`, open the gripper, and display `"CYCLE 1 DONE"` on the `ws28p` TFT.

## Prompt 2 — 2×2 Palletizing Pattern
> Execute a 2×2 palletizing pattern starting at `(0.30, 0.15, 0.16)` with `0.08 m` X/Y spacing. Keep every move inside the safe arm reach envelope and sound `board_speaker_alarm("ok")` when all 4 parts are placed.
