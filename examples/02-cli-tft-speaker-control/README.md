# Lab 02 — CLI TFT Display & Speaker Alert Controller (`ws28p`)

**Track 1: Python CLI & `ws28p` Hardware I/O** · Estimated time: 45 min

## Objective
Build a command-line HMI utility to write structured operator status cards to the `ws28p` **TFT display** and play industrial audio cues (`ok`, `warn`, `estop`, or custom frequency tones) on the onboard **speaker** — with clean separation between alert policy (`logic.py`) and CLI argument parsing (`cli.py`).

## Quick Run

Auto-detects RobotOS Studio (`:7421`) and falls back to `--demo` automatically if Studio is not running.

### macOS / Linux
```bash
./run.sh 2
# Force demo mode:
./run.sh 2 --demo
```

### Windows (PowerShell)
```powershell
.un.ps1 2
# Force demo mode:
.un.ps1 2 --demo
```
