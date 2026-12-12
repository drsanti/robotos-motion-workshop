# Example 02 — CLI TFT Display & Speaker Alert Controller (`ws28p`)

**Track 1 · Python CLI & `ws28p` Hardware I/O** · Level: Beginner · Estimated time: 30 min

## 1. Why This Matters in Automation
Industrial edge nodes need immediate local operator feedback—status lights, text alerts, and audible alarms—so technicians on the factory floor know machine state without staring at a PC monitor. This example turns the `ws28p` board's **TFT display** and **onboard speaker** into a scriptable CLI annunciator suitable for shell scripts, cron jobs, PLC bridges, and CI/CD alerts.

## 2. System Block Diagram (ASCII)
```text
+-------------------------+      +-----------------------------+      +-------------------------+
|  cli.py (Subcommands)   | ---> |  BoardHmiLogic (logic.py)   | ---> |   Ws28pBoardClient      |
|  status|alarm|tone|clear|      |  Severity Palette + Clamp   |      |   POST /invoke (:7421)  |
+-------------------------+      +-----------------------------+      +------------+------------+
                                                                                   |
                                                                                   v
+-------------------------+      0x90 DrawCmd (TFT)                   +------------+------------+
|  ws28p Hardware Board   | <---------------------------------------- |   studio-host (:7421)   |
|  - 240x320 TFT Display  |      0x8D SfxProg + 0x84 SfxCmd (Speaker) |   Protobuf/COBS Bridge  |
|  - Onboard Speaker      | <---------------------------------------- +-------------------------+
+-------------------------+
```

## 3. Sequence Diagram (ASCII)
```text
Operator (CLI)        BoardHmiLogic (logic.py)     studio-host (:7421)           ws28p Firmware
      |                         |                           |                          |
      |-- ./run.sh 2 status --->|                           |                          |
      |                         |-- map state -> color/cue  |                          |
      |                         |-- POST board_tft_text --->|-- DrawCmd (0x90) ------->| (render card)
      |                         |                           |<-- CmdAck (rc=0) --------|
      |                         |<-- {board: true} ---------|                          |
      |                         |                           |                          |
      |                         |-- POST board_speaker_tone>|-- SfxProg (0x8D) ------->| (load tone)
      |                         |                           |-- SfxCmd preset=3 (0x84)>| (play audio)
      |                         |<-- {board: true} ---------|<-- CmdAck (rc=0) --------|
      |<-- Rich status summary -|                           |                          |
```

| File | Responsibility |
| :--- | :--- |
| `logic.py` | Maps industrial severity levels (`ok`, `warn`, `fault`, `estop`) to color palettes & alarm patterns, and clamps tone frequency (`200–4000 Hz`) and duration (`30–2000 ms`) to safe speaker limits. |
| `cli.py` | `argparse` subcommand interface (`status`, `alarm`, `tone`, `clear`) with `rich` console feedback. |

## 3. Engineering Concepts
- **Severity Palette (`STATE_PALETTE`):**
  - `ok` → `#22c55e` (Green) + ascending dual-tone chime (`880 Hz → 1320 Hz`)
  - `warn` → `#f59e0b` (Amber) + double-beep (`660 Hz × 2`)
  - `fault` → `#ef4444` (Red) + warning beep
  - `estop` → `#ef4444` (Red) + high-low-high siren (`1046 → 523 → 1046 Hz`)
- **Clean TFT Card Rendering (`studio-host`):** Renders a pure-black canvas with a 6px color-coded vertical left severity strip, colored title, and white body lines (matching the firmware's `DRAW_TEXT` black glyph background so zero boxes appear behind characters).

## 4. Quick Run (macOS & Windows)

### macOS / Linux
```bash
# Default OK status card (WORKSHOP READY):
./run.sh 2

# Custom industrial status cards:
./run.sh 2 status --state ok    --line1 "LINE A RUNNING" --line2 "RPM: 1450"
./run.sh 2 status --state warn  --line1 "TEMP HIGH"      --line2 "MOTOR 78 C"
./run.sh 2 status --state estop --line1 "SAFETY TRIPPED" --line2 "CHECK GUARD"

# Audible alarms & custom tones:
./run.sh 2 alarm --level estop
./run.sh 2 tone --freq 1046 --ms 220 --vol 0.8

# Clear the TFT screen:
./run.sh 2 clear
```

### Windows (PowerShell)
```powershell
.\run.ps1 2
.\run.ps1 2 status --state warn --line1 "TEMP HIGH" --line2 "MOTOR 78 C"
.\run.ps1 2 alarm --level estop
.\run.ps1 2 tone --freq 1046 --ms 220
.\run.ps1 2 clear
```

## 5. Code Walkthrough
- `logic.py` → `BoardHmiLogic.publish_status()`: enforces line truncation (`<= 26` chars for legible TFT fit), pushes the color-coded card, and optionally triggers the matching audible pattern (`--silent` disables audio).
- `logic.py` → `BoardHmiLogic.play_custom_tone()`: clamps `freq_hz`, `duration_ms`, and `volume` before invoking `board_speaker_tone`.

## 6. Hands-On Experiments
1. **Cycle All 4 Severities:** Run `status` with `--state ok`, `warn`, `fault`, and `estop` and watch the left accent strip and title color change on the `ws28p` TFT.
2. **Silent Dashboard Mode:** Add `--silent` to a `status` command to update the TFT screen without sounding the speaker.
3. **Add a New Severity State:** Edit `STATE_PALETTE` in `logic.py` to add `"maint": ("MAINTENANCE", "#3b82f6", "ok")` and add `"maint"` to `cli.py`'s `--state` choices.
