#!/usr/bin/env python3
"""Lab 04 (Starter) — PySide6 Application Entrypoint."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from PySide6.QtWidgets import QApplication

from common.board_client import Ws28pBoardClient
from controller import ScopeController
from ui.main_window import ImuScopeWindow


def main() -> None:
    parser = argparse.ArgumentParser(description="Lab 04 (Starter): Real-Time IMU Oscilloscope")
    parser.add_argument("--host", default="http://127.0.0.1:7421")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()

    app = QApplication(sys.argv)
    controller = ScopeController(history_len=250)
    board = Ws28pBoardClient(host_url=args.host, demo=args.demo)
    board.on_imu(controller.on_imu)
    board.on_button(controller.on_button)
    board.start()

    win = ImuScopeWindow(controller, demo=args.demo)
    win.show()
    exit_code = app.exec()
    board.stop()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
