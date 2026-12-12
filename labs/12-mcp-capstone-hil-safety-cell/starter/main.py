#!/usr/bin/env python3
"""Lab 12 (Starter) — PySide6 HIL Safety Cell Entrypoint."""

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
from common.sim_client import StudioSimClient
from safety_cell import SafetyCellSupervisor
from ui.main_window import SafetyCellWindow


def main() -> None:
    parser = argparse.ArgumentParser(description="Lab 12 (Starter): HIL Safety Cell Supervisor")
    parser.add_argument("--host", default="http://127.0.0.1:7421")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()

    app = QApplication(sys.argv)
    board = Ws28pBoardClient(host_url=args.host, demo=args.demo)
    sim = StudioSimClient(host_url=args.host, demo=args.demo)
    supervisor = SafetyCellSupervisor(board, sim)
    board.on_imu(supervisor.on_imu)
    board.on_button(supervisor.on_button)
    board.start()

    win = SafetyCellWindow(supervisor, demo=args.demo)
    win.show()
    code = app.exec()
    board.stop()
    sys.exit(code)


if __name__ == "__main__":
    main()
