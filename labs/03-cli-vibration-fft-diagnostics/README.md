# Lab 03 — CLI Vibration RMS & FFT Condition Monitoring (`ws28p`)

**Track 1: Python CLI & `ws28p` Hardware I/O** · Estimated time: 50 min

## Objective
Turn the `ws28p` IMU into a predictive-maintenance vibration analyzer:
- Compute rolling **RMS vibration** (`m/s²`) and **dominant FFT frequency** (`Hz`) over a sliding window (default 128 samples @ 50 Hz).
- Trigger an automatic **TFT Warning + Speaker Alarm** whenever RMS exceeds the configurable threshold (`--warn-rms`).
- **Button 1**: Re-zero / calibrate baseline offset.
- **Button 2**: Acknowledge and mute the active vibration alarm.

## Run Instructions

### macOS / Linux
```bash
.venv/bin/python labs/03-cli-vibration-fft-diagnostics/solution/cli.py --demo --warn-rms 1.8
```

### Windows (PowerShell)
```powershell
.venv\Scripts\python.exe labs\03-cli-vibration-fft-diagnostics\solution\cli.py --demo --warn-rms 1.8
```

## Starter Tasks
1. Open `starter/logic.py` and complete `VibrationAnalyzer.analyze()` using `compute_rms()` and `dominant_frequency_hz()` from `common.dsp`.
2. Complete `VibrationAnalyzer.handle_button()` so **Button 1** captures the current acceleration vector as a baseline offset and **Button 2** sets `alarm_muted = True`.
