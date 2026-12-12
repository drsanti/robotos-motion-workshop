"""Lab 05 (Starter) — Pure Python controller for ws28p TFT, Speaker, and Button 1/2 ACK."""

from __future__ import annotations

from dataclasses import dataclass, field
import time

from common.board_client import Ws28pBoardClient
from common.models import ButtonEvent


@dataclass
class HmiState:
    active_alarm: bool = False
    last_title: str = "READY"
    last_color: str = "#22c55e"
    audit_log: list[str] = field(default_factory=list)


class HmiController:
    def __init__(self, board: Ws28pBoardClient) -> None:
        self.board = board
        self.state = HmiState()

    def _log(self, message: str) -> None:
        ts = time.strftime("%H:%M:%S")
        self.state.audit_log.append(f"[{ts}] {message}")
        if len(self.state.audit_log) > 100:
            self.state.audit_log.pop(0)

    def send_card(self, title: str, line1: str, line2: str, color_hex: str) -> dict:
        """Push a formatted status card to the ws28p TFT and log it."""
        # TODO 1: Update self.state.last_title/last_color, call self.board.tft_status(...), and self._log(...)
        return {"ok": False, "todo": True}

    def play_tone(self, freq_hz: int, duration_ms: int = 180) -> dict:
        res = self.board.speaker_beep(freq_hz=freq_hz, duration_ms=duration_ms)
        self._log(f"Speaker tone {freq_hz} Hz ({duration_ms} ms)")
        return res

    def trigger_alarm(self, level: str) -> dict:
        self.state.active_alarm = level in ("warn", "estop")
        res = self.board.speaker_alarm(level)
        self._log(f"Alarm pattern: {level.upper()}")
        return res

    def handle_button(self, event: ButtonEvent) -> None:
        if not event.pressed:
            return
        # TODO 2: Button 1 -> acknowledge alarm + send "OPERATOR ACK" card; Button 2 -> clear TFT
        self._log(f"Hardware BTN{event.button_id} pressed")
