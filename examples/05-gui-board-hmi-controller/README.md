# Lab 05 — PySide6 Board HMI & Actuator Control Panel (`ws28p`)

**Track 2: PySide6 + pyqtgraph GUI & Board HMI** · Estimated time: 45 min

## Objective
Build a desktop industrial HMI operator panel in **PySide6** to:
- Compose and push color-coded status cards (`OK / WARN / FAULT / E-STOP`) to the `ws28p` **TFT display**
- Trigger speaker tone presets (`440 Hz`, `880 Hz`, `1320 Hz`) and industrial alarm patterns (`ok`, `warn`, `estop`)
- Monitor real-time **Button 1** (Operator ACK) and **Button 2** (Reset Alarm) events with an audit log

## Quick Run

Auto-detects RobotOS Studio (`:7421`) and falls back to `--demo` automatically if Studio is not running.

### macOS / Linux
```bash
./run.sh 5
# Force demo mode:
./run.sh 5 --demo
```

### Windows (PowerShell)
```powershell
.un.ps1 5
# Force demo mode:
.un.ps1 5 --demo
```
