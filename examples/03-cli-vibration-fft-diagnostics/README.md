# Lab 03 — CLI Vibration RMS & FFT Condition Monitoring (`ws28p`)

**Track 1: Python CLI & `ws28p` Hardware I/O** · Estimated time: 50 min

## Objective
Turn the `ws28p` IMU into a predictive-maintenance vibration analyzer:
- Compute rolling **RMS vibration** (`m/s²`) and **dominant FFT frequency** (`Hz`) over a sliding window (default 128 samples @ 50 Hz).
- Trigger an automatic **TFT Warning + Speaker Alarm** whenever RMS exceeds the configurable threshold (`--warn-rms`).
- **Button 1**: Re-zero / calibrate baseline offset.
- **Button 2**: Acknowledge and mute the active vibration alarm.

## Quick Run

Auto-detects RobotOS Studio (`:7421`) and falls back to `--demo` automatically if Studio is not running.

### macOS / Linux
```bash
./run.sh 3
# Force demo mode:
./run.sh 3 --demo
```

### Windows (PowerShell)
```powershell
.un.ps1 3
# Force demo mode:
.un.ps1 3 --demo
```
