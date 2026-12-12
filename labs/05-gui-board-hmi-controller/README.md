# Lab 05 — PySide6 Board HMI & Actuator Control Panel (`ws28p`)

**Track 2: PySide6 + pyqtgraph GUI & Board HMI** · Estimated time: 45 min

## Objective
Build a desktop industrial HMI operator panel in **PySide6** to:
- Compose and push color-coded status cards (`OK / WARN / FAULT / E-STOP`) to the `ws28p` **TFT display**
- Trigger speaker tone presets (`440 Hz`, `880 Hz`, `1320 Hz`) and industrial alarm patterns (`ok`, `warn`, `estop`)
- Monitor real-time **Button 1** (Operator ACK) and **Button 2** (Reset Alarm) events with an audit log

## Run Instructions

### macOS / Linux
```bash
.venv/bin/python labs/05-gui-board-hmi-controller/solution/main.py --demo
```

### Windows (PowerShell)
```powershell
.venv\Scripts\python.exe labs\05-gui-board-hmi-controller\solution\main.py --demo
```

## Starter Tasks
1. Open `starter/controller.py` and complete `HmiController.send_card()` to invoke `board.tft_status()` and append an entry to `self.audit_log`.
2. Complete `HmiController.handle_button()` so **Button 1** acknowledges an active alarm and updates the TFT to `"ACK RECEIVED"`, while **Button 2** clears the TFT screen.
