#!/usr/bin/env python3
"""Lab 06 (Starter) — PySide6 Entrypoint."""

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
from controller import DaqController
from ui.main_window import DaqAnalyzerWindow


def main() -> None:
    parser = argparse.ArgumentParser(description="Lab 06 (Starter): Motion DAQ & FFT Analyzer")
    parser.add_argument("--host", default="http://127.0.0.1:7421")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()

    app = QApplication(sys.argv)
    board = Ws28pBoardClient(host_url=args.host, demo=args.demo)
    controller = DaqController(board)
    board.on_imu(controller.on_imu)
    board.on_button(controller.on_button)
    board.start()

    win = DaqAnalyzerWindow(controller, demo=args.demo)
    win.show()
    code = app.exec()
    board.stop()
    sys.exit(code)


if __name__ == "__main__":
    main()
