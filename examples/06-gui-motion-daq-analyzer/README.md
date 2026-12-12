# Lab 06 — PySide6 Live FFT Spectrum & Motion DAQ Analyzer (`ws28p`)

**Track 2: PySide6 + pyqtgraph GUI & Board HMI** · Estimated time: 55 min

## Objective
Build a dual-pane **Time-Domain + Live FFT Spectrum** Data Acquisition (DAQ) workbench in **PySide6 + pyqtgraph**:
- Top plot: real-time X/Y/Z acceleration (`m/s²`)
- Bottom plot: live Hanning-windowed FFT spectrum (`0..25 Hz`) with dominant frequency readout
- **Button 1**: Start / Stop session recording into memory
- **Button 2**: Export captured session to a timestamped CSV file and show confirmation on the `ws28p` TFT

## Quick Run

Auto-detects RobotOS Studio (`:7421`) and falls back to `--demo` automatically if Studio is not running.

### macOS / Linux
```bash
./run.sh 6
# Force demo mode:
./run.sh 6 --demo
```

### Windows (PowerShell)
```powershell
.un.ps1 6
# Force demo mode:
.un.ps1 6 --demo
```
