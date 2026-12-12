# RobotOS Motion & Automation Workshop (Python + PySide6 + 3D Sim + MCP)

A **2-day hands-on engineering workshop (12 labs across 4 tracks)** designed for **automation engineers** using **RobotOS Studio**, the **`ws28p` ESP32-S3 IMU board** (6-axis IMU, **2 physical buttons**, TFT display, speaker), **Python CLI**, **PySide6 (Qt6) + pyqtgraph**, and **LLM/MCP agentic control** (Claude Code, Codex, Cursor, Antigravity).

Works seamlessly on **both macOS (Apple Silicon / Intel) and Windows 10/11**.

---

## Hardware & Software Prerequisites

| Requirement | Details |
|---|---|
| **Target Board** | `ws28p` ESP32-S3 IMU board (6-axis IMU, 2 physical buttons, TFT screen, speaker) running `robotos_board` `v0.4.1-rc1`+ |
| **Desktop App** | **RobotOS Studio** ([Download latest for macOS & Windows](https://github.com/drsanti/robotos-studio-releases/releases/latest)) |
| **Python** | Python 3.10–3.12 (or `uv`) |
| **GUI Stack** | `PySide6` (Qt6) + `pyqtgraph` + `numpy` |
| **AI Coding Agent (Track 4)** | Any MCP-compatible client: **Claude Code**, **Codex**, **Cursor**, or **Antigravity** |

---

## Quick Start (macOS & Windows)

### macOS
```bash
git clone https://github.com/drsanti/robotos-motion-workshop.git
cd robotos-motion-workshop
chmod +x setup.sh && ./setup.sh
source .venv/bin/activate
python doctor.py
```

### Windows (PowerShell)
```powershell
git clone https://github.com/drsanti/robotos-motion-workshop.git
cd robotos-motion-workshop
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\setup.ps1
.\.venv\Scripts\Activate.ps1
python doctor.py
```

> See [docs/SETUP-MACOS-WINDOWS.md](docs/SETUP-MACOS-WINDOWS.md) for USB driver checks, offline classroom setup, and RobotOS Studio connection tips.

---

## Workshop Architecture

Every lab enforces **clean separation of UI and logic** across multiple files, and includes both `starter/` (with guided `# TODO:` tasks) and `solution/` (complete working reference):

```text
robotos-motion-workshop/
├── common/                     # Shared cross-platform clients & DSP utilities
│   ├── models.py               # ImuSample, ButtonEvent, DroneState, ArmState
│   ├── board_client.py         # ws28p IMU, 2 buttons, TFT screen, speaker (studio-host / mock)
│   ├── sim_client.py           # RobotOS Studio 3D Drone & Robot Arm HTTP/WS client (:7421)
│   └── dsp.py                  # Tilt angles, RMS vibration, FFT spectrum, PID controller
├── mcp/                        # Track 4 MCP server + configs (Claude Code, Codex, Cursor, Antigravity)
├── labs/                       # 12 structured labs (starter/ + solution/ + README.md)
├── doctor.py                   # Cross-platform environment & hardware pre-flight check
├── setup.sh / setup.ps1        # One-command macOS & Windows setup
└── docs/SETUP-MACOS-WINDOWS.md # Detailed OS setup & troubleshooting guide
```

> **No board plugged in yet?** Every lab supports `--demo` (synthetic 50 Hz IMU + simulated Button 1/2 events) so students can develop and test logic even before plugging in hardware.

---

## 2-Day Curriculum (12 Labs × 4 Tracks)

### Day 1 — Hardware I/O & Industrial HMI

#### Track 1: Python CLI & `ws28p` Hardware I/O
| Lab | Project | Key Engineering Skills |
|---|---|---|
| **01** | [01-cli-imu-button-monitor](labs/01-cli-imu-button-monitor/README.md) | 50 Hz 6-axis IMU streaming, pitch/roll calculation, **Button 1 & 2** event detection, CSV logging |
| **02** | [02-cli-tft-speaker-control](labs/02-cli-tft-speaker-control/README.md) | Writing live status layouts to the **TFT screen**, playing **speaker** alert tones, button-triggered modes |
| **03** | [03-cli-vibration-fft-diagnostics](labs/03-cli-vibration-fft-diagnostics/README.md) | Real-time FFT vibration analysis, RMS threshold alarms on TFT + speaker, Button 1 = Tare, Button 2 = Snapshot |

#### Track 2: Python GUI (`PySide6` + `pyqtgraph`) & Board HMI
| Lab | Project | Key Engineering Skills |
|---|---|---|
| **04** | [04-gui-realtime-imu-scope](labs/04-gui-realtime-imu-scope/README.md) | 60 FPS `pyqtgraph` 6-axis oscilloscope, attitude readout, live **Button 1 & 2** indicators, MVC separation |
| **05** | [05-gui-board-hmi-controller](labs/05-gui-board-hmi-controller/README.md) | Industrial HMI to push messages/gauges to **TFT**, trigger **speaker** tones, bind physical buttons to HMI actions |
| **06** | [06-gui-motion-daq-analyzer](labs/06-gui-motion-daq-analyzer/README.md) | Multi-channel DAQ recorder, live FFT plot, alarm thresholds driving TFT + speaker, CSV export & replay |

---

### Day 2 — 3D Robotics Simulation & LLM/MCP Agentic Control

#### Track 3: Python GUI for RobotOS Studio 3D Drone & Robot Arm Simulation
| Lab | Project | Key Engineering Skills |
|---|---|---|
| **07** | [07-gui-drone-flight-console](labs/07-gui-drone-flight-console/README.md) | 3D Drone Mission Console (takeoff, waypoints, E-Stop) + **IMU Tilt-to-Fly** (Btn 1 = Arm/Takeoff, Btn 2 = Land/E-Stop) |
| **08** | [08-gui-robot-arm-teach-pendant](labs/08-gui-robot-arm-teach-pendant/README.md) | 6-DOF Robot Arm Teach Pendant (joint jog, waypoint capture, pick-and-place) + Btn 1 = Teach, Btn 2 = Run/Pause |
| **09** | [09-gui-closed-loop-pid-controller](labs/09-gui-closed-loop-pid-controller/README.md) | Live tunable PID controller (`Kp/Ki/Kd` sliders + setpoint vs. response chart) with `ws28p` tilt disturbance injection |

#### Track 4: LLM & MCP Agentic Control (Claude Code, Codex, Cursor, Antigravity)
| Lab | Project | Key Engineering Skills |
|---|---|---|
| **10** | [10-mcp-setup-and-drone-mission](labs/10-mcp-setup-and-drone-mission/README.md) | Configure MCP across Claude Code / Codex / Cursor / Antigravity and fly natural-language 3D drone inspection missions |
| **11** | [11-mcp-robot-arm-automation](labs/11-mcp-robot-arm-automation/README.md) | Agentic 3D robot arm pick-and-place choreography, palletizing sequences, and automated inspection workflows |
| **12** | [12-mcp-capstone-hil-safety-cell](labs/12-mcp-capstone-hil-safety-cell/README.md) | **Capstone HIL Safety Cell**: LLM/MCP coordinates 3D drone + robot arm + real `ws28p` IMU/TFT/speaker with **Button 1 = Cycle Start** & **Button 2 = Hardware E-Stop** |
