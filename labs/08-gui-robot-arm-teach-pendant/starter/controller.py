"""Lab 08 (Starter) — Pure Python 6-DOF Robot Arm Teach Pendant Controller."""

from __future__ import annotations

import json
from pathlib import Path

from common.board_client import Ws28pBoardClient
from common.models import ArmJoints, ButtonEvent
from common.sim_client import StudioSimClient


class TeachPendantController:
    def __init__(self, board: Ws28pBoardClient, sim: StudioSimClient) -> None:
        self.board = board
        self.sim = sim
        self.current = ArmJoints()
        self.waypoints: list[ArmJoints] = []
        self.active_index: int = -1
        self.status: str = "Ready — Jog joints and press BTN 1 to teach waypoint"

    def set_joint(self, index: int, value_deg: float) -> None:
        clamped = max(-135.0, min(135.0, float(value_deg)))
        setattr(self.current, f"j{index}", clamped)
        self.sim.arm_set_joints(self.current)

    def set_gripper(self, openness: float) -> None:
        self.current.gripper = max(0.0, min(1.0, float(openness)))
        self.sim.arm_grip(self.current.gripper)

    def record_waypoint(self) -> int:
        """Append a snapshot of self.current to self.waypoints and return count."""
        # TODO 1: Append a fresh ArmJoints copy of self.current, beep speaker, update status
        return len(self.waypoints)

    def step_next(self) -> int:
        """Advance to the next taught waypoint and send it to RobotOS Studio."""
        if not self.waypoints:
            self.status = "No waypoints taught yet"
            return -1
        # TODO 2: Advance self.active_index modulo len(self.waypoints), copy joints to self.current,
        # call self.sim.arm_set_joints(self.current), and update self.board.tft_status(...)
        return self.active_index

    def save_program(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        data = [wp.__dict__ for wp in self.waypoints]
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        self.status = f"Saved {len(data)} waypoints → {path}"

    def on_button(self, event: ButtonEvent) -> None:
        if not event.pressed:
            return
        if event.button_id == 1:
            self.record_waypoint()
        elif event.button_id == 2:
            self.step_next()
