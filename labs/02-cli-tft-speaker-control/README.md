# Lab 02 — CLI TFT Display & Speaker Alert Controller (`ws28p`)

**Track 1: Python CLI & `ws28p` Hardware I/O** · Estimated time: 45 min

## Objective
Build a command-line HMI utility to write structured operator status cards to the `ws28p` **TFT display** and play industrial audio cues (`ok`, `warn`, `estop`, or custom frequency tones) on the onboard **speaker** — with clean separation between alert policy (`logic.py`) and CLI argument parsing (`cli.py`).

## Run Instructions

### macOS / Linux
```bash
# Send an industrial status card + audio cue (demo mode or live board)
.venv/bin/python labs/02-cli-tft-speaker-control/solution/cli.py --demo status --state ok --line1 "LINE A RUNNING" --line2 "RPM: 1450"
.venv/bin/python labs/02-cli-tft-speaker-control/solution/cli.py --demo alarm --level estop
.venv/bin/python labs/02-cli-tft-speaker-control/solution/cli.py --demo tone --freq 1000 --ms 200
```

### Windows (PowerShell)
```powershell
.venv\Scripts\python.exe labs\02-cli-tft-speaker-control\solution\cli.py --demo status --state ok --line1 "LINE A RUNNING" --line2 "RPM: 1450"
.venv\Scripts\python.exe labs\02-cli-tft-speaker-control\solution\cli.py --demo alarm --level estop
.venv\Scripts\python.exe labs\02-cli-tft-speaker-control\solution\cli.py --demo tone --freq 1000 --ms 200
```

## Starter Tasks
1. Open `starter/logic.py` and complete `BoardHmiLogic.publish_status()` to map `ok | warn | fault | estop` to TFT colors (`#22c55e`, `#f59e0b`, `#ef4444`) and trigger the matching speaker cue.
2. Complete `BoardHmiLogic.play_custom_tone()` with frequency clamping (`200..4000 Hz`) and duration clamping (`30..2000 ms`).
