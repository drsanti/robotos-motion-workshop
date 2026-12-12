#!/usr/bin/env python3
"""Lab 11 (Starter) — 2x2 Palletizing Trajectory Generator & Runner."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from common.sim_client import StudioSimClient


def generate_pallet_slots(
    origin_x: float = 0.30,
    origin_y: float = 0.15,
    z_place: float = 0.16,
    rows: int = 2,
    cols: int = 2,
    pitch_m: float = 0.08,
) -> list[tuple[float, float, float]]:
    """Return a list of (x, y, z) target coordinates for a rows x cols pallet."""
    # TODO 1: Generate all (origin_x + r*pitch_m, origin_y + c*pitch_m, z_place)
    return []


def run_palletizing(sim: StudioSimClient, pickup: tuple[float, float, float]) -> int:
    slots = generate_pallet_slots()
    for idx, (px, py, pz) in enumerate(slots, start=1):
        sim.arm_grip(1.0)
        sim.arm_move_pose(pickup[0], pickup[1], pickup[2] + 0.18, gripper=1.0)
        sim.arm_move_pose(pickup[0], pickup[1], pickup[2], gripper=1.0)
        sim.arm_grip(0.1)
        sim.arm_move_pose(px, py, pz + 0.18, gripper=0.1)
        sim.arm_move_pose(px, py, pz, gripper=0.1)
        sim.arm_grip(1.0)
        print(f"Placed part #{idx} at ({px:.2f}, {py:.2f}, {pz:.2f})")
    return len(slots)


def main() -> None:
    parser = argparse.ArgumentParser(description="Lab 11 (Starter): Robot Arm Palletizer")
    parser.add_argument("--host", default="http://127.0.0.1:7421")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    sim = StudioSimClient(host_url=args.host, demo=args.demo)
    placed = run_palletizing(sim, pickup=(0.35, -0.25, 0.14))
    print(f"Total parts placed: {placed}")


if __name__ == "__main__":
    main()
