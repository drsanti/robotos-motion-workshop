# RobotOS Motion & Automation Workshop (2-Day Hands-On)

Ready-to-run Python CLI, PySide6 Desktop GUI, 3D Robotics Simulation, and LLM/MCP Agentic Control examples for automation engineers on **macOS** and **Windows**.

- **Target Hardware:** `ws28p` ESP32-S3 IMU board (**6-axis IMU**, **2 physical buttons**, **TFT display**, **speaker**)
- **3D Simulation & Host:** RobotOS Studio **3D Drone** & **6-DOF Robot Arm** (`robotos-host :7421`, `v0.2.0+`, firmware `v0.4.1-rc2+`)
- **AI Agents (MCP):** **Claude Code**, **OpenAI Codex CLI**, **Cursor**, and **Antigravity** (supports drone/arm control plus `boards_list`, `board_tft_draw`, `board_tft_clear`, and `board_tft_status`)
- **Auto-Demo Support:** Every example auto-detects RobotOS Studio on `:7421` and seamlessly falls back to `--demo` (synthetic 50 Hz IMU + Button 1/2) when hardware or Studio is not running.

---

## Quick Start (macOS & Windows)

### macOS / Linux
```bash
git clone https://github.com/drsanti/robotos-motion-workshop.git
cd robotos-motion-workshop
./setup.sh

# Open the interactive launcher menu:
./run.sh

# Or launch any example directly:
./run.sh 4          # Example 04: Real-Time IMU Oscilloscope
./run.sh 7          # Example 07: 3D Drone Flight Console
./run.sh doctor     # Pre-flight hardware & environment check
```

### Windows (PowerShell)
```powershell
git clone https://github.com/drsanti/robotos-motion-workshop.git
cd robotos-motion-workshop
.\setup.ps1

# Open the interactive launcher menu:
.\run.ps1

# Or launch any example directly:
.\run.ps1 4         # Example 04: Real-Time IMU Oscilloscope
.\run.ps1 7         # Example 07: 3D Drone Flight Console
.\run.ps1 doctor    # Pre-flight hardware & environment check
```

> Pass `--demo` to force synthetic demo mode (`./run.sh 7 --demo`), or `--live` to require a live RobotOS Studio connection.
> Full OS-specific setup (RobotOS Studio installation, `ws28p` USB flashing, troubleshooting): [docs/SETUP-MACOS-WINDOWS.md](docs/SETUP-MACOS-WINDOWS.md).

---

## 12 Ready-to-Run Examples (4 Tracks × 3 Projects)

Every project cleanly separates **logic/control** (`logic.py` / `controller.py` / `safety_cell.py`) from **UI** (`cli.py` or `ui/main_window.py`) across multiple files.

### Track 1 — Python CLI & `ws28p` Hardware I/O
| # | Project | Launch (macOS / Windows) | Hardware / Skills |
| :-: | :--- | :--- | :--- |
| **01** | [examples/01-cli-imu-button-monitor](examples/01-cli-imu-button-monitor/README.md) | `./run.sh 1` / `.\run.ps1 1` | 50 Hz 6-axis IMU, tilt, BTN 1 CSV log, BTN 2 markers |
| **02** | [examples/02-cli-tft-speaker-control](examples/02-cli-tft-speaker-control/README.md) | `./run.sh 2` / `.\run.ps1 2` | `ws28p` TFT status cards & speaker tones/alarms |
| **03** | [examples/03-cli-vibration-fft-diagnostics](examples/03-cli-vibration-fft-diagnostics/README.md) | `./run.sh 3` / `.\run.ps1 3` | Rolling RMS & FFT vibration alerts, BTN 1 zero, BTN 2 mute |

### Track 2 — PySide6 + pyqtgraph Desktop HMI
| # | Project | Launch (macOS / Windows) | Hardware / Skills |
| :-: | :--- | :--- | :--- |
| **04** | [examples/04-gui-realtime-imu-scope](examples/04-gui-realtime-imu-scope/README.md) | `./run.sh 4` / `.\run.ps1 4` | Live 6-axis RGB oscilloscope, BTN 1 pause, BTN 2 reset |
| **05** | [examples/05-gui-board-hmi-controller](examples/05-gui-board-hmi-controller/README.md) | `./run.sh 5` / `.\run.ps1 5` | TFT card composer, speaker synth, BTN 1 ACK / BTN 2 clear |
| **06** | [examples/06-gui-motion-daq-analyzer](examples/06-gui-motion-daq-analyzer/README.md) | `./run.sh 6` / `.\run.ps1 6` | Dual-pane Time + Live FFT DAQ, BTN 1 capture, BTN 2 CSV export |

### Track 3 — PySide6 GUIs for RobotOS Studio 3D Drone & Robot Arm
| # | Project | Launch (macOS / Windows) | Hardware / Skills |
| :-: | :--- | :--- | :--- |
| **07** | [examples/07-gui-drone-flight-console](examples/07-gui-drone-flight-console/README.md) | `./run.sh 7` / `.\run.ps1 7` | 3D Drone GCS, IMU tilt-to-fly, BTN 1 takeoff, BTN 2 land |
| **08** | [examples/08-gui-robot-arm-teach-pendant](examples/08-gui-robot-arm-teach-pendant/README.md) | `./run.sh 8` / `.\run.ps1 8` | 6-DOF Arm jog sliders, BTN 1 record WP, BTN 2 step playback |
| **09** | [examples/09-gui-closed-loop-pid-controller](examples/09-gui-closed-loop-pid-controller/README.md) | `./run.sh 9` / `.\run.ps1 9` | Live `Kp/Ki/Kd` PID tuner, IMU disturbance, BTN 1 step, BTN 2 reset |

### Track 4 — LLM / MCP Agentic Control (Claude Code · Codex · Cursor · Antigravity)
| # | Project | Launch (macOS / Windows) | Hardware / Skills |
| :-: | :--- | :--- | :--- |
| **10** | [examples/10-mcp-setup-and-drone-mission](examples/10-mcp-setup-and-drone-mission/README.md) | `./run.sh 10` / `.\run.ps1 10` | MCP server setup + safe 4-point Drone inspection mission |
| **11** | [examples/11-mcp-robot-arm-automation](examples/11-mcp-robot-arm-automation/README.md) | `./run.sh 11` / `.\run.ps1 11` | Agentic 6-DOF Robot Arm pick-and-place & 2×2 palletizing |
| **12** | [examples/12-mcp-capstone-hil-safety-cell](examples/12-mcp-capstone-hil-safety-cell/README.md) | `./run.sh 12` / `.\run.ps1 12` | Capstone HIL Safety Cell: IMU watchdog, BTN 1 start, BTN 2 E-STOP |

---

## v0.2.0 + Firmware `v0.4.1-rc2` Highlights
- **Official Python SDK (`robotos-studio/sdk/python`):** `pip install -e ../robotos-studio/sdk/python` provides `TftCanvas(fullscreen=True/False)`, interactive `TouchButton` callbacks, `draw_image_file()` (`DRAW_BLIT` RGB565), multi-board sessions, and Zenoh bridge controls.
- **Full-Screen `320×240` TFT & Two-Way Double-Tap (`mode = 3`):** Host widgets and RGB565 images can take over the full screen with transparent text, and double-tapping the board touchscreen toggles instantaneously between the Firmware UI and the saved PSRAM Host snapshot.
- **Offline Classroom Install:** Run `./setup-offline.sh --export` / `.\setup-offline.ps1 -Export` once with internet, then `--install` offline on student laptops.

---

## Repository Layout
```text
robotos-motion-workshop/
├── run.sh / run.ps1 / run.py   # Cross-platform interactive & direct launcher
├── setup.sh / setup.ps1        # One-command macOS & Windows virtualenv setup
├── doctor.py                   # Environment, Python & studio-host pre-flight checker
├── common/                     # Shared ws28p client, 3D sim client, DSP & domain models
├── mcp/                        # Built-in RobotOS Studio MCP configs (Claude/Codex/Cursor/Antigravity)
├── docs/SETUP-MACOS-WINDOWS.md # Detailed macOS & Windows installation guide
└── examples/01..12/            # 12 ready-to-run multi-file projects (UI + logic separated)
```
