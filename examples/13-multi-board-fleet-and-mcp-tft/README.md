# Example 13 — Multi-Board Fleet Role Binding, Zenoh Topic Bus & MCP TFT

Learn how to orchestrate **two physical ESP32-S3 boards simultaneously** (`es3c28p` Mic+LED and `ws28p` IMU+TFT), assign logical fleet roles, publish telemetry onto the live **Zenoh Topic Bus**, and render targeted TFT status cards from Python or MCP AI agents.

## Architecture Block Diagram

```text
+---------------------------+        HTTP /invoke (:7421)        +---------------------------+
|  Example 13 / MCP Agent   | ---------------------------------> |       robotos-host        |
|  (cli.py / AI Assistant)  | <--------------------------------- |  MultiBoardRegistry       |
+---------------------------+     JSON (boards, topics, ack)     |  ZenohBridgeManager       |
                                                                 +-------------+-------------+
                                                                               |
                                                 +-----------------------------+-----------------------------+
                                                 | USB Serial (COBS)                                         | USB Serial (COBS)
                                                 v                                                           v
                                  +-----------------------------+                             +-----------------------------+
                                  |   ES3C28P (Mic + LED)       |                             |   WS28P (IMU + TFT)         |
                                  |   role: voice_command       |                             |   role: imu_controller      |
                                  |   TFT: 320x240 DrawCmd      |                             |   TFT: 320x240 DrawCmd      |
                                  +-----------------------------+                             +-----------------------------+
```

## Execution Sequence Diagram

```text
Student / Agent             robotos-host (:7421)           ES3C28P / WS28P            Studio Fleet UI
      |                              |                            |                          |
      |-- POST boards_list --------->|                            |                          |
      |<-- [es3c28p, ws28p] ---------|                            |                          |
      |                              |                            |                          |
      |-- POST board_set_role ------>|                            |                          |
      |                              |-- event: board-role-changed ------------------------->|
      |                              |                            |                          |
      |-- POST board_tft_draw ------>|-- DrawCmd (0x90) --------->| (renders status card)    |
      |                              |-- record robotos/boards/*/tft ----------------------->|
      |                              |                            |                          |
      |-- POST zenoh_publish ------->|-- event: zenoh-topic-msg ---------------------------->|
      |-- POST zenoh_topics_list --->|                            |                          |
      |<-- active topics + rates ----|                            |                          |
```

## How to Run

```bash
# macOS / Linux (auto-detects live robotos-host :7421, or falls back to --demo)
./run.sh 13

# Full-screen 320x240 takeover (double-tap touchscreen to toggle back to Firmware UI)
./run.sh 13 --fullscreen

# Windows PowerShell
.\run.ps1 13
```

## Inspect Live in RobotOS Studio
1. Open **RobotOS Studio** and click the **`Host :7421`** chip in the centered footer status bar.
2. Select **`Fleet Roles & Zenoh Topics…`**.
3. Switch between **Board Roles** (reassign `Voice & Alert` / `IMU Controller` / `TFT HUD`) and **Zenoh Topics** (watch `robotos/fleet/mission` and `robotos/boards/*/tft` update live).
