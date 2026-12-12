"""Lab 02 (Solution) — Business logic for ws28p TFT display cards & speaker alerts."""

from __future__ import annotations

from dataclasses import dataclass

from common.board_client import Ws28pBoardClient

STATE_PALETTE = {
    "ok": ("CELL NORMAL", "#22c55e", "ok"),
    "warn": ("WARNING", "#f59e0b", "warn"),
    "fault": ("LINE FAULT", "#ef4444", "warn"),
    "estop": ("E-STOP ACTIVE", "#ef4444", "estop"),
}


@dataclass(frozen=True)
class HmiResult:
    title: str
    color_hex: str
    tft_response: dict
    speaker_response: dict


class BoardHmiLogic:
    """Separates industrial alert policy from CLI/GUI presentation."""

    def __init__(self, board: Ws28pBoardClient) -> None:
        self.board = board

    def publish_status(
        self,
        state: str,
        line1: str,
        line2: str = "",
        audible: bool = True,
    ) -> HmiResult:
        title, color_hex, pattern = STATE_PALETTE.get(state.lower(), STATE_PALETTE["warn"])
        lines = [line1[:26]] + ([line2[:26]] if line2 else [])
        tft_res = self.board.tft_status(title=title, lines=lines, color_hex=color_hex)
        spk_res = self.board.speaker_alarm(pattern) if audible else {"ok": True, "skipped": True}
        return HmiResult(title=title, color_hex=color_hex, tft_response=tft_res, speaker_response=spk_res)

    def play_custom_tone(self, freq_hz: int, duration_ms: int, volume: float = 0.6) -> dict:
        safe_freq = max(200, min(4000, int(freq_hz)))
        safe_ms = max(30, min(2000, int(duration_ms)))
        safe_vol = max(0.05, min(1.0, float(volume)))
        return self.board.speaker_beep(freq_hz=safe_freq, duration_ms=safe_ms, volume=safe_vol)

    def clear_screen(self) -> dict:
        return self.board.tft_clear()
