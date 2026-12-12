#!/usr/bin/env python3
"""Lab 10 (Starter) — Drone Mission Plan Validator & Executor."""

from __future__ import annotations

import argparse
import math
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from common.models import SafetyLimits
from common.sim_client import StudioSimClient

DEFAULT_MISSION = [
    (2.0, 0.0, 1.8),
    (2.0, 2.0, 1.8),
    (0.0, 2.0, 1.8),
    (0.0, 0.0, 1.8),
]


def validate_waypoints(waypoints: list[tuple[float, float, float]], limits: SafetyLimits) -> list[str]:
    """Return a list of safety violation messages (empty list = safe mission)."""
    errors: list[str] = []
    # TODO 1: Check each (x, y, z):
    # - math.hypot(x, y) <= limits.max_drone_radius_m
    # - 0.2 <= z <= limits.max_drone_alt_m
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description="Lab 10 (Starter): Drone Mission Validator")
    parser.add_argument("--host", default="http://127.0.0.1:7421")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()

    limits = SafetyLimits()
    errs = validate_waypoints(DEFAULT_MISSION, limits)
    if errs:
        raise SystemExit("Mission rejected:\n- " + "\n- ".join(errs))

    sim = StudioSimClient(host_url=args.host, demo=args.demo)
    sim.drone_takeoff(1.8)
    for idx, (x, y, z) in enumerate(DEFAULT_MISSION, start=1):
        sim.drone_move_to(x, y, z)
        print(f"WP #{idx} -> ({x}, {y}, {z}) OK")
    sim.drone_land()
    print("Mission complete.")


if __name__ == "__main__":
    main()
