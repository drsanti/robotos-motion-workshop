# Lab 12 (Capstone) — Hardware-in-the-Loop (HIL) Safety Cell & Agentic Supervisor

**Track 4: LLM / MCP Agentic Control (Capstone)** · Estimated time: 75 min

## Objective
Unite all 4 workshop tracks into an industrial **Hardware-in-the-Loop (HIL) Safety Cell**:
1. **Real-Time Sensor Watchdog (`ws28p` IMU)**: Automatically trips **E-STOP** if board tilt exceeds `45°` or impact magnitude exceeds `24.5 m/s²` (~2.5 g).
2. **Physical Hardware Interlocks (`ws28p` 2 Buttons)**:
   - **Button 1**: Cycle Start / Reset cleared E-STOP (`CELL RUNNING`)
   - **Button 2**: Hardwired **Emergency Stop** — immediately sends `stop` to RobotOS Studio's 3D Drone & Robot Arm, renders a red TFT alert, and sounds the speaker siren.
3. **PySide6 Supervisor GUI**: Displays live cell state (`READY / RUNNING / ESTOP`), IMU tilt/shock meters, and an operator audit log (strictly separated into `safety_cell.py`, `ui/main_window.py`, `main.py`).
4. **LLM / MCP Agent**: Run an autonomous Drone + Arm inspection mission via Claude Code, Codex, Cursor, or Antigravity while this HIL supervisor monitors hardware safety in parallel.

## Run Instructions

### macOS / Linux
```bash
.venv/bin/python labs/12-mcp-capstone-hil-safety-cell/solution/main.py --demo
```

### Windows (PowerShell)
```powershell
.venv\Scripts\python.exe labs\12-mcp-capstone-hil-safety-cell\solution\main.py --demo
```

## Starter Tasks
1. Open `starter/safety_cell.py` and complete `SafetyCellSupervisor.on_imu()` to trip `trigger_estop()` whenever `abs(pitch) > max_tilt_deg`, `abs(roll) > max_tilt_deg`, or `sample.accel_mag > max_shock_ms2`.
2. Complete `SafetyCellSupervisor.on_button()` so **Button 1** calls `start_or_reset()` and **Button 2** calls `trigger_estop("Hardware BTN2 E-STOP")`.
