# Example 06 — PySide6 Live FFT Spectrum & Motion DAQ Analyzer (`ws28p`)

**Track 2 · PySide6 + pyqtgraph Desktop HMI** · Level: Intermediate · Estimated time: 50 min

## 1. Why This Matters in Automation
Data Acquisition (DAQ) workbenches combine **time-domain waveforms**, **frequency-domain FFT spectra**, and **one-click session export (CSV)** so test engineers can diagnose resonances, log qualification runs, and feed clean datasets into MATLAB, Excel, or Python/ML pipelines.

## 2. System Block Diagram (ASCII)
```text
+------------------+    50 Hz IMU + BTN 1/2    +----------------------------------------+
|  ws28p Hardware  | ------------------------> |      DaqController (controller.py)     |
|  - 6-Axis IMU    |                           |  - 128-sample sliding deque (ax/ay/az) |
|  - BTN 1 / BTN 2 |                           |  - Hann-windowed FFT (0..25 Hz)        |
|  - TFT + Speaker | <------------------------ |  - Session recorder + CSV exporter     |
+------------------+   TFT "CSV EXPORTED"+Beep +-------------------+--------------------+
                                                                   | 20 FPS QTimer
                                                                   v
                                               +-------------------+--------------------+
                                               |   DaqAnalyzerWindow (ui/main_window.py)|
                                               |  Top:    ScaledPlotWidget (Time X/Y/Z) |
                                               |  Bottom: ScaledPlotWidget (Live FFT)   |
                                               +----------------------------------------+
```

## 3. Sequence Diagram (ASCII)
```text
ws28p Board          DaqController (controller.py)     DaqAnalyzerWindow (UI)       Filesystem (exports/)
     |                            |                              |                           |
     |-- IMU sample (50Hz) ------>|-- append sliding window      |                           |
     |                            |<-- QTimer._refresh() (50ms) -|                           |
     |                            |--- ax/ay/az + FFT spectrum ->|-- update both ScaledPlots |
     |                            |                              |                           |
     |-- BTN 1 pressed ---------->|-- recording = True           |                           |
     |<-- TFT "DAQ RECORDING" ----|-- append samples to recorded |                           |
     |-- BTN 1 pressed ---------->|-- recording = False          |                           |
     |                            |                              |                           |
     |-- BTN 2 pressed ---------->|-- export_csv() ----------------------------------------->| daq_<ts>.csv
     |<-- TFT "CSV EXPORTED" -----|                              |                           |
     |<-- Speaker OK Chime -------|                              |                           |
```

| File | Responsibility |
| :--- | :--- |
| `controller.py` | `DaqController`: manages the 128-sample sliding window, real-time FFT computation, session recording list, CSV file export, and Button 1/2 hardware triggers. |
| `ui/main_window.py` | Dual-pane PySide6 + `pyqtgraph` workbench with independent **Auto Scale** and **Min / Max** controls on both plots. |
| `main.py` | Application entrypoint wiring `Ws28pBoardClient`, `DaqController`, and `DaqAnalyzerWindow`. |

## 3. Engineering Concepts
- **Dual-Domain Analysis:** Time-domain traces reveal shock peaks and orientation; the live FFT reveals periodic harmonics (e.g., motor RPM `f = RPM / 60` Hz) hidden inside noisy time waveforms.
- **Windowing & Spectral Resolution:** With `N = 128` samples at `fs = 50 Hz`, each FFT bin spans `0.39 Hz` up to `25 Hz` (Nyquist). Hann windowing suppresses side-lobe leakage.
- **Hands-Free Field Capture:** Engineers holding a sensor against a machine can start/stop recording with **Button 1** and export the CSV with **Button 2** without touching the laptop keyboard.

## 4. Controls & Hardware Mapping
| Control / Button | Action |
| :--- | :--- |
| **Start/Stop Capture** or **ws28p Button 1** | Toggle session recording (`ws28p` TFT displays `DAQ RECORDING`) |
| **Export CSV** or **ws28p Button 2** | Write captured samples to `exports/daq_<timestamp>.csv`, show `CSV EXPORTED` on TFT, and sound OK chime |
| **Auto Scale + Min / Max** | Independently lock or auto-scale the Y-axis on both the Time-Domain and FFT plots |

## 5. Quick Run (macOS & Windows)

### macOS / Linux
```bash
./run.sh 6
./run.sh 6 --demo
```

### Windows (PowerShell)
```powershell
.\run.ps1 6
.\run.ps1 6 --demo
```

## 6. Code Walkthrough
- `controller.py` → `DaqController.compute_spectrum()`: delegates to `common.dsp.compute_fft_spectrum(list(self.ax), 50.0)` once `>= 16` samples are buffered.
- `controller.py` → `DaqController.export_csv()`: writes `[timestamp, ax, ay, az, gx, gy, gz]` to `exports/daq_<ts>.csv` and sends visual + audio confirmation back to the `ws28p` board.

## 7. Hands-On Experiments
1. **Lock FFT Y-Axis Scale:** Uncheck **Auto Scale** on the bottom FFT plot and set `Min = 0.0`, `Max = 3.0`. Shake the board at slow (~2 Hz) vs. fast (~6 Hz) rhythms and watch the spectral peak shift right across the frequency axis.
2. **Hands-Free Capture & Export:** Press **Button 1** on the board, perform a 3-second motion gesture, press **Button 1** again to stop, then press **Button 2** to export and hear the confirmation chime. Open the generated `exports/daq_*.csv` file to inspect the raw data.
