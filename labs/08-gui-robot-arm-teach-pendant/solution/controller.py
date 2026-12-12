"""Lab 08 (Solution) — Pure Python 6-DOF Robot Arm Teach Pendant Controller."""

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
        snap = ArmJoints(
            j1=self.current.j1,
            j2=self.current.j2,
            j3=self.current.j3,
            j4=self.current.j4,
            j5=self.current.j5,
            j6=self.current.j6,
            gripper=self.current.gripper,
        )
        self.waypoints.append(snap)
        n = len(self.waypoints)
        self.status = f"Recorded Waypoint #{n}"
        self.board.tft_status("WAYPOINT SAVED", [f"WP #{n}", f"J1:{snap.j1:.0f} J2:{snap.j2:.0f}"], "#22c55e")
        self.board.speaker_beep(988, 90)
        return n

    def step_next(self) -> int:
        if not self.waypoints:
            self.status = "No waypoints taught yet"
            return -1
        self.active_index = (self.active_index + 1) % len(self.waypoints)
        wp = self.waypoints[self.active_index]
        self.current = ArmJoints(**wp.__dict__)
        self.sim.arm_set_joints(self.current)
        self.status = f"Executing Waypoint #{self.active_index + 1} / {len(self.waypoints)}"
        self.board.tft_status(
            "ARM PLAYBACK",
            [f"STEP {self.active_index + 1}/{len(self.waypoints)}", f"GRIP: {wp.gripper:.2f}"],
            "#a855f7",
        )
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
