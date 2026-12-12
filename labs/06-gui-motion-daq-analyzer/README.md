# Lab 06 — PySide6 Live FFT Spectrum & Motion DAQ Analyzer (`ws28p`)

**Track 2: PySide6 + pyqtgraph GUI & Board HMI** · Estimated time: 55 min

## Objective
Build a dual-pane **Time-Domain + Live FFT Spectrum** Data Acquisition (DAQ) workbench in **PySide6 + pyqtgraph**:
- Top plot: real-time X/Y/Z acceleration (`m/s²`)
- Bottom plot: live Hanning-windowed FFT spectrum (`0..25 Hz`) with dominant frequency readout
- **Button 1**: Start / Stop session recording into memory
- **Button 2**: Export captured session to a timestamped CSV file and show confirmation on the `ws28p` TFT

## Run Instructions

### macOS / Linux
```bash
.venv/bin/python labs/06-gui-motion-daq-analyzer/solution/main.py --demo
```

### Windows (PowerShell)
```powershell
.venv\Scripts\python.exe labs\06-gui-motion-daq-analyzer\solution\main.py --demo
```

## Starter Tasks
1. Open `starter/controller.py` and complete `DaqController.compute_spectrum()` using `compute_fft_spectrum()` from `common.dsp`.
2. Complete `DaqController.export_csv()` to write recorded `ImuSample` rows to `exports/daq_<timestamp>.csv`.
