#!/usr/bin/env python3
"""Example 13 — Multi-Board Fleet Role Binding, Zenoh Topic Bus & MCP TFT Demo.

Demonstrates RobotOS Studio v0.3.0 features end-to-end:
  1. Discover all attached ESP32-S3 boards (`boards_list`).
  2. Assign logical roles (`board_set_role`: es3c28p -> voice_command, ws28p -> imu_controller).
  3. Publish fleet telemetry onto the Zenoh Topic Bus (`zenoh_publish` + `zenoh_topics_list`).
  4. Render live TFT status cards (`board_tft_draw`) on every connected board.

Usage:
  ./run.sh 13            # Auto-detect live robotos-host :7421 (or fall back to --demo)
  ./run.sh 13 --demo     # Offline synthetic simulation
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_HOST = os.environ.get("ROBOTOS_HOST_URL", "http://127.0.0.1:7421")


def invoke(host: str, cmd: str, args: dict | None = None) -> dict:
    payload = json.dumps({"cmd": cmd, "args": args or {}}).encode("utf-8")
    req = urllib.request.Request(
        f"{host.rstrip('/')}/invoke",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(req, timeout=5) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    if not body.get("ok"):
        raise RuntimeError(body.get("error") or f"invoke {cmd} failed")
    return body.get("result", {})


def run_demo() -> int:
    print("[DEMO] Simulated 2-board fleet (robotos-host offline or --demo requested)")
    boards = [
        {"boardId": "es3c28p@usb1", "board": "es3c28p", "assignedRole": "voice_command", "fw": "0.4.1-rc2"},
        {"boardId": "ws28p@usb2", "board": "ws28p", "assignedRole": "imu_controller", "fw": "0.4.1-rc2"},
    ]
    for b in boards:
        print(f"  - {b['boardId']} ({b['board']}) -> role={b['assignedRole']} fw={b['fw']}")
    print("[DEMO] Published robotos/fleet/mission -> {'state': 'READY', 'boards': 2}")
    print("[DEMO] Rendered TFT status card on both boards (simulated).")
    return 0


def run_live(host: str, fullscreen: bool) -> int:
    fleet = invoke(host, "boards_list")
    boards = fleet.get("boards", [])
    print(f"[LIVE] Connected boards: {len(boards)}")
    if not boards:
        print("  No physical boards connected. Connect es3c28p / ws28p in RobotOS Studio and retry.")
    for b in boards:
        bid = b.get("boardId", "")
        kind = str(b.get("board", "")).lower()
        target_role = "voice_command" if "es3c28" in kind else ("imu_controller" if "ws28" in kind else "sensor_node")
        invoke(host, "board_set_role", {"target": bid, "role": target_role})
        print(f"  - {bid}: assignedRole={target_role}")
        ops = [
            {"op": "fill_rect", "x": 0, "y": 0, "w": 320, "h": 240 if fullscreen else 176, "color": "#0b1220"},
            {"op": "fill_rect", "x": 0, "y": 0, "w": 320, "h": 34, "color": "#1d4ed8"},
            {"op": "text", "x": 14, "y": 9, "color": "#ffffff", "text": f"FLEET: {kind.upper()}"},
            {"op": "text", "x": 14, "y": 54, "color": "#38bdf8", "text": f"ROLE: {target_role}"},
            {"op": "text", "x": 14, "y": 86, "color": "#e2e8f0", "text": f"ID: {bid}"},
            {"op": "text", "x": 14, "y": 118, "color": "#4ade80", "text": "ZENOH BUS: ONLINE"},
        ]
        try:
            invoke(
                host,
                "board_tft_draw",
                {
                    "boardId": bid,
                    "fullscreen": fullscreen,
                    "canvasLocal": not fullscreen,
                    "clear": True,
                    "ops": ops,
                },
            )
            print(f"    -> TFT card rendered ({'fullscreen' if fullscreen else 'canvasLocal'})")
        except Exception as exc:
            print(f"    -> TFT draw skipped: {exc}")

    invoke(
        host,
        "zenoh_publish",
        {
            "topic": "robotos/fleet/mission",
            "source": "example-13",
            "payload": {"state": "READY", "boards": len(boards)},
        },
    )
    topics = invoke(host, "zenoh_topics_list")
    print(f"[LIVE] Active Zenoh topics ({topics.get('count', 0)}):")
    for t in topics.get("topics", []):
        print(f"  - {t['topic']} (msgs={t['msgCount']}, source={t['source']}) -> {t['lastPayload']}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Multi-Board Fleet, Zenoh & MCP TFT Demo")
    parser.add_argument("--host", default=DEFAULT_HOST, help="robotos-host base URL")
    parser.add_argument("--demo", action="store_true", help="Run in offline demo mode")
    parser.add_argument("--live", action="store_true", help="Force live robotos-host mode")
    parser.add_argument("--fullscreen", action="store_true", help="Use full-screen 320x240 TFT takeover (mode=3)")
    args = parser.parse_args()

    if args.demo:
        return run_demo()
    try:
        return run_live(args.host, args.fullscreen)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        if args.live:
            print(f"[ERROR] Could not reach robotos-host at {args.host}: {exc}", file=sys.stderr)
            return 1
        return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
