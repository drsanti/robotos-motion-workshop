"""Lab 02 (Starter) — Business logic for ws28p TFT display cards & speaker alerts."""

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
        """Render a color-coded status card on TFT and optionally sound the speaker."""
        title, color_hex, pattern = STATE_PALETTE.get(state.lower(), STATE_PALETTE["warn"])
        lines = [line1[:26]] + ([line2[:26]] if line2 else [])

        # TODO 1: Call self.board.tft_status(title, lines, color_hex)
        tft_res: dict = {"ok": False, "todo": True}

        # TODO 2: If audible is True, call self.board.speaker_alarm(pattern)
        spk_res: dict = {"ok": True, "skipped": True}
        return HmiResult(title=title, color_hex=color_hex, tft_response=tft_res, speaker_response=spk_res)

    def play_custom_tone(self, freq_hz: int, duration_ms: int, volume: float = 0.6) -> dict:
        """Clamp tone parameters to safe hardware bounds and trigger speaker_beep."""
        # TODO 3: Clamp freq_hz to [200, 4000], duration_ms to [30, 2000], volume to [0.05, 1.0]
        return self.board.speaker_beep(freq_hz=freq_hz, duration_ms=duration_ms, volume=volume)

    def clear_screen(self) -> dict:
        return self.board.tft_clear()
