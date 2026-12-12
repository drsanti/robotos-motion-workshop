# Example 05 — PySide6 Board HMI & Actuator Control Panel (`ws28p`)

**Track 2 · PySide6 + pyqtgraph Desktop HMI** · Level: Intermediate · Estimated time: 40 min

## 1. Why This Matters in Automation
Bidirectional **Human-Machine Interfaces (HMIs)** let control-room operators push status messages and audible cues down to field devices while receiving physical operator acknowledgements back from the machine. This example pairs a PySide6 desktop HMI with the `ws28p`'s **TFT display**, **speaker**, and **two physical buttons** — complete with a live timestamped audit trail.

## 2. System Block Diagram (ASCII)
```text
+------------------------------------------+
|     BoardHmiWindow (ui/main_window.py)   |
|  - TFT Card Composer (Title/Lines/Color) |
|  - Speaker Slider + OK/Warn/E-STOP       |
|  - Live Audit Log (QListWidget)          |
+--------------------+---------------------+
                     | method calls / QTimer poll
                     v
+--------------------+---------------------+
|      HmiController (controller.py)       |
|  - HmiState (active_alarm, audit_log)    |
|  - BTN 1 ACK / BTN 2 Clear handlers      |
+--------------------+---------------------+
                     | HTTP /invoke + WS /events
                     v
+--------------------+---------------------+      USB Serial      +-----------------------+
|          studio-host (:7421)             | <=================>  |    ws28p Hardware     |
|  0x90 DrawCmd | 0x8D+0x84 Sfx | 0x2C Key |                      |  TFT + Speaker + BTN  |
+------------------------------------------+                      +-----------------------+
```

## 3. Sequence Diagram (ASCII)
```text
Operator (GUI)        BoardHmiWindow         HmiController         studio-host (:7421)       ws28p Board
      |                     |                      |                        |                     |
      |-- Click Send TFT -->|--- send_card() ----->|-- POST board_tft_text >|-- DrawCmd (0x90) -->| (card)
      |-- Click E-STOP ---->|--- trigger_alarm() ->|-- POST speaker_tone -->|--- SfxProg+SfxCmd ->| (siren)
      |                     |                      |                        |                     |
      |   [Operator walks to board and presses physical Button 1]           |                     |
      |                     |                      |<-- button-edge (BTN1) -|<-- KeyEvent (0x2C) -|
      |                     |                      |-- active_alarm = False |                     |
      |                     |                      |-- TFT "OPERATOR ACK" ->|-- DrawCmd (0x90) -->| (green)
      |                     |<-- QTimer _sync_log -|-- audit_log updated    |                     |
      |                     |                      |                        |                     |
      |   [Operator presses physical Button 2]     |<-- button-edge (BTN2) -|<-- KeyEvent (0x2C) -|
      |                     |                      |-- POST board_tft_clear>|-- DrawCmd CLEAR --->| (blank)
```

| File | Responsibility |
| :--- | :--- |
| `controller.py` | `HmiController`: manages `HmiState` (`active_alarm`, `audit_log`), sends TFT/speaker commands, and handles physical Button 1/2 callbacks. |
| `ui/main_window.py` | PySide6 operator panel with TFT form, frequency slider, alarm buttons, and live audit log view. |
| `main.py` | Wires `Ws28pBoardClient`, `HmiController`, and `BoardHmiWindow`. |

## 3. Controls & Hardware Mapping
| Control / Button | Effect on `ws28p` & Desktop GUI |
| :--- | :--- |
| **Send to ws28p TFT** | Draws a pure-black status card with a 6px color-coded left severity strip, colored title, and white body lines on the board TFT |
| **Frequency Slider + Play Tone** | Plays a custom sine tone (`220–2400 Hz`, 180 ms) on the `ws28p` speaker |
| **OK Chime / Warning Beep / E-STOP Siren** | Plays predefined multi-tone industrial alert patterns and sets `active_alarm` |
| **ws28p Button 1 (Physical)** | Operator **ACK**: clears `active_alarm`, displays green `OPERATOR ACK` on TFT, plays 1046 Hz chime, and logs to GUI |
| **ws28p Button 2 (Physical)** | Clears the `ws28p` TFT screen to black and logs `BTN 2 → TFT Cleared` |

## 4. Quick Run (macOS & Windows)

### macOS / Linux
```bash
./run.sh 5
./run.sh 5 --demo
```

### Windows (PowerShell)
```powershell
.\run.ps1 5
.\run.ps1 5 --demo
```

## 5. Code Walkthrough
- `controller.py` → `HmiController.send_card()`: trims text to 26 chars, calls `board.tft_status()`, and appends a timestamped line to `state.audit_log`.
- `controller.py` → `HmiController.handle_button()`: demonstrates closed-loop physical acknowledgement (`button_id == 1` → ACK card + beep; `button_id == 2` → clear TFT).
- `ui/main_window.py` → `_sync_log()`: polls `controller.state.audit_log` safely on the Qt main thread so hardware button presses from the background WebSocket thread appear instantly in the UI.

## 6. Hands-On Experiments
1. **Alarm → Operator ACK Loop:** Click **E-STOP Siren** in the GUI, send a Red `E-STOP` card to the TFT, then physically press **Button 1** on the `ws28p` board to acknowledge and clear it.
2. **Frequency Sweep:** Drag the speaker slider from `300 Hz` up to `2000 Hz` and click **Play Tone** to hear the `ws28p` speaker's acoustic response.
3. **Add a Quick Preset Button:** Add a `"MAINTENANCE"` button in `ui/main_window.py` that sends a blue TFT card and logs the technician shift start.
