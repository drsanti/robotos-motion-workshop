# Example 01 — CLI IMU & Dual-Button Telemetry Monitor (`ws28p`)

**Track 1 · Python CLI & `ws28p` Hardware I/O** · Level: Beginner · Estimated time: 30–45 min

## 1. Why This Matters in Automation
Before building GUIs or closed-loop controllers, automation engineers always build a **headless CLI telemetry monitor** to verify sensor rates, coordinate conventions, gravity offsets, and discrete digital inputs (buttons/switches) over a live link. This example demonstrates how to stream 6-axis IMU data (~50 Hz) and dual physical button events from the `ws28p` board into a live terminal dashboard with optional CSV logging.

## 2. System Block Diagram (ASCII)
```text
+--------------------+     USB Serial     +------------------------+
|  ws28p Hardware    | -----------------> |   studio-host (:7421)  |
|  - 6-Axis IMU      |                    |   WebSocket /events    |
|  - BTN 1 / BTN 2   |                    +-----------+------------+
+--------------------+                                | imu-sample / button-edge
                                                      v
                                          +------------------------+
                                          |   Ws28pBoardClient     |
                                          |  (background WS thread)|
                                          +-----------+------------+
                                                      | callbacks
                                                      v
                                          +------------------------+      +----------------+
                                          |   TelemetryMonitor     | ---> |  CSV File Log  |
                                          |   (logic.py — no UI)   |      +----------------+
                                          +-----------+------------+
                                                      | MonitorSnapshot
                                                      v
                                          +------------------------+
                                          |  Rich Live CLI (cli.py)|
                                          +------------------------+
```

## 3. Sequence Diagram (ASCII)
```text
ws28p Board        studio-host (:7421)     Ws28pBoardClient      TelemetryMonitor (logic.py)     cli.py (Rich UI)
     |                      |                      |                         |                          |
     |-- IMU frame (50Hz) ->|-- imu-sample (WS) -->|-- process_imu(sample) ->|-- pitch/roll/peak math   |
     |                      |                      |                         |                          |
     |-- BTN 1 pressed ---->|-- button-edge (WS) ->|-- handle_button(BTN1) ->|-- recording = True       |
     |                      |                      |                         |-- open CSV writer        |
     |-- BTN 2 pressed ---->|-- button-edge (WS) ->|-- handle_button(BTN2) ->|-- marker_count += 1      |
     |                      |                      |                         |                          |
     |                      |                      |                         |<-- read snapshot (12Hz)--|
     |                      |                      |                         |--- MonitorSnapshot ----->| (redraw)
```

| File | Responsibility |
| :--- | :--- |
| `logic.py` | Pure Python (zero UI imports): tilt math, peak acceleration tracking, Button 1/2 state machine, and CSV writer. Easily unit-testable. |
| `cli.py` | Presentation layer only: parses CLI flags (`--demo`, `--host`, `--csv`, `--seconds`) and renders `MonitorSnapshot` at 12 FPS via `rich.live.Live`. |

## 3. Engineering Concepts
- **6-Axis IMU Telemetry (`ImuSample`):**
  - Linear acceleration `(ax, ay, az)` in **m/s²** (at rest, `|a| = sqrt(ax² + ay² + az²) ≈ 9.81 m/s²`).
  - Angular velocity `(gx, gy, gz)` in **rad/s** from the onboard gyroscope.
- **Gravity-Referenced Tilt Estimation (`common/dsp.py`):**
  - `pitch = atan2(-ax, sqrt(ay² + az²))`
  - `roll  = atan2(ay, |az|)` (uses `|az|` so boards whose Z-axis points downward at rest, like `ws28p` where `az ≈ -9.81 m/s²`, read `~0°` when resting flat on a desk).
- **Edge-Triggered Hardware Buttons:**
  - `studio-host` emits `button-edge` events (`key: 0` → Button 1, `key: 1` → Button 2). `Ws28pBoardClient` sets `event.pressed = True` once per physical press (`"down"`), preventing duplicate triggers.

## 4. Controls & Hardware Mapping
| Input | Action |
| :--- | :--- |
| **ws28p Button 1** | Toggle CSV recording (`IDLE` ↔ `RECORDING`) |
| **ws28p Button 2** | Stamp an event marker (`marker_count += 1`) into the live stream & CSV log |
| **`Ctrl+C`** | Cleanly stop WebSocket thread and flush/close any open CSV file |

## 5. Quick Run (macOS & Windows)
Auto-detects live `studio-host` (`:7421`) and falls back to `--demo` (synthetic 50 Hz IMU + periodic button pulses) automatically if Studio is not running.

### macOS / Linux
```bash
./run.sh 1
# Record to a CSV file (press Button 1 on the board to start/stop logging):
./run.sh 1 --csv exports/session01.csv
# Force synthetic demo mode:
./run.sh 1 --demo
```

### Windows (PowerShell)
```powershell
.\run.ps1 1
.\run.ps1 1 --csv exports\session01.csv
.\run.ps1 1 --demo
```

## 6. Code Walkthrough
- `logic.py` → `TelemetryMonitor.process_imu()`: updates `pitch_deg`, `roll_deg`, `accel_mag`, `peak_mag`, and appends a CSV row when `recording` is `True`.
- `logic.py` → `TelemetryMonitor.handle_button()`: toggles `recording` on `button_id == 1` and increments `marker_count` on `button_id == 2`.
- `cli.py` → `build_table()`: stateless render function converting `MonitorSnapshot` into a `rich.table.Table`.

## 7. Hands-On Experiments
1. **Verify Gravity & Flat Tilt:** Lay the `ws28p` flat on your desk. Confirm `Magnitude ≈ 9.8–10.2 m/s²` and `Pitch / Roll ≈ 0°`. Tilt the board 45° forward, back, left, and right to observe sign conventions.
2. **Shock Peak Capture:** Gently tap the board on your hand and watch `Peak (m/s²)` latch the maximum impact magnitude.
3. **Field Data Logging:** Run `./run.sh 1 --csv exports/test.csv`, press **Button 1** to start logging, press **Button 2** three times while moving the board to mark events, press **Button 1** to pause, then inspect `exports/test.csv`.
