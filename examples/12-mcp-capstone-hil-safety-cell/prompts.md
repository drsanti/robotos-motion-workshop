# Lab 12 (Capstone) — Agent Prompts with Live HIL Safety Cell

## Prompt 1 — Coordinated Drone + Robot Arm Cell Cycle
> Check `get_sim_state` first. If `estop_latched` is false, command the 3D Robot Arm to pick a part at `(0.35, -0.25, 0.14)` and place it at `(0.35, 0.25, 0.16)`, then fly the 3D Drone to `(1.5, 0.0, 1.8)` to visually inspect the pallet, land safely, and update the `ws28p` TFT with `"INSPECTION PASS"`.

## Prompt 2 — Fault Recovery After Hardware E-STOP
> Trigger a physical **Button 2** E-STOP (or tilt the `ws28p` board > 45°) mid-mission. Then ask your AI agent:
> "Read `get_sim_state` and `board_read_imu`. Explain why the cell stopped, verify the board is level (< 10° tilt), clear E-STOP only when safe, and return both the drone and robot arm to home."
