# Example 03 — CLI Vibration RMS & FFT Condition Monitoring (`ws28p`)

**Track 1 · Python CLI & `ws28p` Hardware I/O** · Level: Intermediate · Estimated time: 45 min

## 1. Why This Matters in Automation
Rotating machinery (motors, pumps, spindles, conveyors) reveals bearing wear, shaft misalignment, and looseness in its **vibration spectrum** long before catastrophic failure. This example turns the `ws28p` 6-axis IMU into a real-time **predictive maintenance monitor** that computes sliding-window RMS vibration and FFT dominant frequency, automatically alerting the operator on the board's TFT and speaker when vibration exceeds an ISO-style threshold.

## 2. System Block Diagram (ASCII)
```text
+------------------+    50 Hz IMU + BTN 1/2    +----------------------------------------+
|  ws28p Hardware  | ------------------------> |    VibrationAnalyzer (logic.py)        |
|  - 6-Axis IMU    |                           |  - Baseline subtraction (BTN 1 zero)   |
|  - TFT + Speaker | <---+                     |  - 128-sample sliding deque (2.56 s)   |
+------------------+     |                     |  - AC-coupled RMS + Hann-windowed FFT  |
                         |                     +-------------------+--------------------+
                         |                                         | VibrationReport
                         | TFT "VIBRATION WARN" + Beep             v
                         | (if RMS >= warn_rms & !muted)  +--------+--------------------+
                         +------------------------------- |   cli.py (Rich Live Table)  |
                                                          +-----------------------------+
```

## 3. Sequence Diagram (ASCII)
```text
ws28p Board          studio-host (:7421)       VibrationAnalyzer (logic.py)        cli.py
     |                        |                             |                         |
     |-- BTN 1 pressed ------>|-- button-edge (key=0) ----->|-- baseline = latest IMU |
     |-- IMU sample (50Hz) -->|-- imu-sample -------------->|-- push_sample()         |
     |                        |                             |-- RMS + Hann FFT        |
     |                        |                             |-- alarm_active = True ->|
     |                        |<-- POST board_tft_text -----|<-- (if cooldown > 4s) --|
     |<-- DrawCmd (WARN) -----|                             |                         |
     |                        |<-- POST board_speaker_tone -|<------------------------|
     |<-- SfxCmd (warn beep) -|                             |                         |
     |-- BTN 2 pressed ------>|-- button-edge (key=1) ----->|-- alarm_muted = True    |
```

| File | Responsibility |
| :--- | :--- |
| `logic.py` | `VibrationAnalyzer`: ring buffers, baseline calibration, AC-coupled RMS, Hann-windowed FFT peak extraction, alarm & mute state machine. |
| `cli.py` | Renders live condition table, throttles hardware TFT/speaker alarms (max once every 4 s), and wires Button 1/2 callbacks. |

## 3. Engineering Concepts
- **AC-Coupled RMS (`common/dsp.py:compute_rms`):** Subtracts the window mean (removing static gravity/tilt DC bias) before computing `sqrt(mean(ac²))`, so tilting the sensor slowly does not create a false vibration alarm.
- **Hann-Windowed Real FFT (`common/dsp.py:compute_fft_spectrum`):** Applies a Hann taper to reduce spectral leakage, then computes `np.fft.rfft` with frequency resolution `Δf = fs / N = 50 / 128 ≈ 0.39 Hz` and Nyquist limit `fs / 2 = 25 Hz`.
- **Total Vibration Magnitude:** `RMS_total = sqrt(RMS_x² + RMS_y² + RMS_z²)`.

## 4. Controls & Hardware Mapping
| Input | Action |
| :--- | :--- |
| **ws28p Button 1** | Calibrate/zero baseline to the board's current resting orientation & flush window |
| **ws28p Button 2** | Toggle alarm mute (`MUTED` ↔ active) |
| **`--warn-rms <float>`** | Set total RMS alarm threshold in `m/s²` (default `2.0`) |

## 5. Quick Run (macOS & Windows)

### macOS / Linux
```bash
./run.sh 3
# Lower threshold to easily trigger alerts by shaking the board:
./run.sh 3 --warn-rms 1.2
```

### Windows (PowerShell)
```powershell
.\run.ps1 3
.\run.ps1 3 --warn-rms 1.2
```

## 6. Code Walkthrough
- `logic.py` → `VibrationAnalyzer.push_sample()`: subtracts `self._baseline` and triggers `analyze()`.
- `logic.py` → `VibrationAnalyzer.analyze()`: computes per-axis RMS and dominant frequency once `>= 16` samples fill the buffer.
- `cli.py` → `on_imu()`: checks `rep.alarm_active and not rep.alarm_muted` with a 4-second cooldown before updating the `ws28p` TFT & speaker.

## 7. Hands-On Experiments
1. **Baseline Calibration:** Place the `ws28p` on a desk at an angle and press **Button 1**. Watch `Total RMS` drop to `~0.01–0.03 m/s²`.
2. **Measure Hand Shake Frequency:** Shake the board rhythmically (~3–6 shakes/sec) and watch `Dominant Freq (FFT)` lock onto your exact shake frequency while `Machine Health` trips to `ALARM` and updates the board's TFT + speaker.
3. **Operator Mute:** While shaking, press **Button 2** to mute the audible/TFT alert while keeping live RMS monitoring active.
