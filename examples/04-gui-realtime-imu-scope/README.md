# Example 04 — PySide6 Real-Time 6-Axis IMU Oscilloscope (`ws28p`)

**Track 2 · PySide6 + pyqtgraph Desktop HMI** · Level: Intermediate · Estimated time: 45 min

## 1. Why This Matters in Automation
Commissioning engineers rely on real-time strip-chart oscilloscopes to inspect transient spikes, sensor noise floors, axis orientation, and mechanical damping. This example demonstrates how to build a **smooth, flicker-free Qt6 (`PySide6`) + `pyqtgraph` oscilloscope** where high-rate WebSocket ingestion runs cleanly in a background thread while the GUI refreshes at 30 FPS on Qt's main thread.

## 2. System Block Diagram (ASCII)
```text
+------------------+    /events WS    +------------------------+    callbacks    +------------------------+
|  ws28p Hardware  | ---------------> |   Ws28pBoardClient     | --------------> |   ScopeController      |
|  - 6-Axis IMU    |                  | (background WS thread) |                 | (controller.py, no Qt) |
|  - BTN 1 / BTN 2 |                  +------------------------+                 |  6× deque(maxlen=250)  |
+------------------+                                                             +-----------+------------+
                                                                                             | 30 FPS QTimer
                                                                                             v
                                                                                 +-----------+------------+
                                                                                 |    ImuScopeWindow      |
                                                                                 |  (ui/main_window.py)   |
                                                                                 |  2× ScaledPlotWidget   |
                                                                                 |  [Auto Scale|Min|Max]  |
                                                                                 +------------------------+
```

## 3. Sequence Diagram (ASCII)
```text
ws28p Board        Ws28pBoardClient (Thread)       ScopeController          ImuScopeWindow (Qt Main Thread)
     |                        |                           |                                |
     |-- IMU sample (50Hz) -->|-- on_imu(sample) -------->|-- append ax..gz (if !paused)   |
     |                        |                           |-- update pitch/roll/peak_mag   |
     |                        |                           |                                |
     |                        |                           |<-- QTimer._refresh() (33ms) ---|
     |                        |                           |--- ring buffers + metrics ---->|
     |                        |                           |                                |-- update RGB curves
     |                        |                           |                                |
     |-- BTN 1 pressed ------>|-- on_button(BTN1) ------->|-- paused = !paused             |
     |-- BTN 2 pressed ------>|-- on_button(BTN2) ------->|-- reset_buffers() & peak=0     |
```

| File | Responsibility |
| :--- | :--- |
| `controller.py` | Pure Python data model & rolling ring buffers (`ax/ay/az`, `gx/gy/gz`), tilt & peak-hold calculation, and Button 1/2 handlers. |
| `ui/main_window.py` | PySide6 window hosting live pitch/roll/peak readouts, Pause/Reset buttons, and two `ScaledPlotWidget` charts (Accelerometer + Gyroscope). |
| `main.py` | Entrypoint that wires `Ws28pBoardClient` + `ScopeController` + `ImuScopeWindow` and handles clean shutdown. |

## 3. Engineering Concepts
- **Thread-Safe Producer/Consumer Pattern:** Never touch Qt widgets from a WebSocket background thread. Instead, `Ws28pBoardClient` writes into `ScopeController`'s bounded `collections.deque` ring buffers, and `ImuScopeWindow` pulls snapshots on a 33 ms `QTimer`.
- **Standard RGB Axis Color Convention:** Solid lines (no dashes) with **X = Red (`#f87171`)**, **Y = Green (`#4ade80`)**, **Z = Blue (`#60a5fa`)**.
- **Interactive Y-Axis Scaling (`common/plot_widget.py`):** Each plot includes an **Auto Scale** checkbox and **Min / Max** spinboxes so you can either auto-fit live signals or lock a fixed engineering range (e.g., `-20` to `+20 m/s²`) to compare amplitude consistently.

## 4. Controls & Hardware Mapping
| Control | Action |
| :--- | :--- |
| **ws28p Button 1** or **Pause** | Freeze / resume oscilloscope trace acquisition for visual inspection |
| **ws28p Button 2** or **Reset Peak** | Clear trace buffers and reset Peak Magnitude hold |
| **Auto Scale** + **Min / Max** | Toggle per-plot Y-axis auto-ranging or set fixed Y bounds |

## 5. Quick Run (macOS & Windows)

### macOS / Linux
```bash
./run.sh 4
# Force synthetic demo mode:
./run.sh 4 --demo
```

### Windows (PowerShell)
```powershell
.\run.ps1 4
.\run.ps1 4 --demo
```

## 6. Code Walkthrough
- `controller.py` → `ScopeController.on_imu()`: short-circuits immediately when `paused=True`, appends all 6 channels, and latches `peak_mag`.
- `ui/main_window.py` → `ImuScopeWindow`: embeds two `ScaledPlotWidget` instances (`self.accel_widget`, `self.gyro_widget`) and updates curves inside `_refresh()`.

## 7. Hands-On Experiments
1. **Fixed-Range Calibration:** Uncheck **Auto Scale** on the Accelerometer plot and set `Min = -15`, `Max = +15`. Rotate the `ws28p` board 90° onto each face and watch gravity (`~9.81 m/s²`) transfer cleanly between X (Red), Y (Green), and Z (Blue).
2. **Freeze a Transient:** Tap the board sharply, then immediately press **Button 1** on the board to freeze the ringing waveform on screen and inspect the peak.
3. **Reset & Zoom:** Press **Button 2** to clear the buffers, then scroll/drag inside the `pyqtgraph` canvas to inspect individual samples.
