#!/usr/bin/env python3
"""Lab 02 (Solution) — CLI entrypoint for ws28p TFT display & speaker control."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from rich.console import Console

from common.board_client import Ws28pBoardClient
from logic import BoardHmiLogic


def main() -> None:
    parser = argparse.ArgumentParser(description="Lab 02: ws28p TFT & Speaker CLI")
    parser.add_argument("--host", default="http://127.0.0.1:7421")
    parser.add_argument("--demo", action="store_true")
    sub = parser.add_subparsers(dest="command", required=True)

    p_status = sub.add_parser("status", help="Display a color-coded status card on the TFT")
    p_status.add_argument("--state", choices=["ok", "warn", "fault", "estop"], default="ok")
    p_status.add_argument("--line1", required=True)
    p_status.add_argument("--line2", default="")
    p_status.add_argument("--silent", action="store_true")

    p_alarm = sub.add_parser("alarm", help="Play an industrial alarm pattern")
    p_alarm.add_argument("--level", choices=["ok", "warn", "estop"], default="warn")

    p_tone = sub.add_parser("tone", help="Play a custom speaker tone")
    p_tone.add_argument("--freq", type=int, default=880)
    p_tone.add_argument("--ms", type=int, default=180)
    p_tone.add_argument("--vol", type=float, default=0.6)

    sub.add_parser("clear", help="Clear the TFT display")

    args = parser.parse_args()
    console = Console()
    board = Ws28pBoardClient(host_url=args.host, demo=args.demo)
    hmi = BoardHmiLogic(board)

    if args.command == "status":
        res = hmi.publish_status(args.state, args.line1, args.line2, audible=not args.silent)
        console.print(f"[bold green]TFT Updated:[/bold green] {res.title} ({res.color_hex}) -> {res.tft_response}")
    elif args.command == "alarm":
        res = board.speaker_alarm(args.level)
        console.print(f"[bold yellow]Alarm Played:[/bold yellow] {res}")
    elif args.command == "tone":
        res = hmi.play_custom_tone(args.freq, args.ms, args.vol)
        console.print(f"[bold cyan]Tone Played:[/bold cyan] {res}")
    elif args.command == "clear":
        res = hmi.clear_screen()
        console.print(f"[dim]TFT Cleared:[/dim] {res}")


if __name__ == "__main__":
    main()
