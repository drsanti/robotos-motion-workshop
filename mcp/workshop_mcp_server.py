#!/usr/bin/env python3
"""RobotOS Motion Workshop MCP Server (stdio) for Claude Code, Codex, Cursor, and Antigravity.

Exposes safe, workspace-guarded tools to control:
  - 3D Drone simulation (takeoff, move_to, velocity, land)
  - 3D 6-DOF Robot Arm simulation (set_joints, move_pose, grip)
  - ws28p hardware board (read IMU + Button 1/2 state, TFT status, speaker alarm)
  - Industrial Safety Guardrails (workspace limits + Emergency Stop latch)

Run (macOS / Linux):
  .venv/bin/python mcp/workshop_mcp_server.py
  .venv/bin/python mcp/workshop_mcp_server.py --demo

Run (Windows PowerShell):
  .venv\\Scripts\\python.exe mcp\\workshop_mcp_server.py
  .venv\\Scripts\\python.exe mcp\\workshop_mcp_server.py --demo
"""

from __future__ import annotations

import argparse
import math
import os
from pathlib import Path
import sys
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

try:
    from mcp.server.mcpserver import MCPServer as _McpApp  # type: ignore  # mcp >= 2.0
except ImportError:
    from mcp.server.fastmcp import FastMCP as _McpApp  # type: ignore  # mcp 1.x

from common.board_client import Ws28pBoardClient
from common.dsp import compute_tilt_deg
from common.models import ArmJoints, SafetyLimits
from common.sim_client import StudioSimClient

HOST_URL = os.environ.get("ROBOTOS_HOST_URL", "http://127.0.0.1:7421")
DEMO_MODE = os.environ.get("ROBOTOS_DEMO", "0").lower() in ("1", "true", "yes") or "--demo" in sys.argv

mcp = _McpApp("robotos-motion-workshop")

_limits = SafetyLimits()
_estop_latched = False
_board = Ws28pBoardClient(host_url=HOST_URL, demo=DEMO_MODE)
_sim = StudioSimClient(host_url=HOST_URL, demo=DEMO_MODE)
_board.start()


def _check_estop() -> None:
    if _estop_latched:
        raise RuntimeError(
            "E-STOP is latched. Clear E-STOP with `clear_emergency_stop` after inspecting the cell."
        )


@mcp.tool()
def get_sim_state() -> dict[str, Any]:
    """Read current 3D Drone & Robot Arm simulation state, ws28p IMU/buttons, and E-STOP status."""
    imu = _board.latest_imu
    imu_summary = None
    if imu is not None:
        pitch, roll = compute_tilt_deg(imu)
        imu_summary = {
            "ax": round(imu.ax, 3),
            "ay": round(imu.ay, 3),
            "az": round(imu.az, 3),
            "pitch_deg": round(pitch, 2),
            "roll_deg": round(roll, 2),
            "accel_mag": round(imu.accel_mag, 3),
        }
    return {
        "host_url": HOST_URL,
        "demo": DEMO_MODE,
        "estop_latched": _estop_latched,
        "safety_limits": {
            "max_drone_alt_m": _limits.max_drone_alt_m,
            "max_drone_radius_m": _limits.max_drone_radius_m,
            "max_joint_deg": _limits.max_joint_deg,
        },
        "sim": _sim.get_state(),
        "board_imu": imu_summary,
        "board_buttons": _board.button_states,
    }


@mcp.tool()
def drone_takeoff(altitude_m: float = 1.5, drone_id: str = "drone-1") -> dict[str, Any]:
    """Arm and take off the 3D simulated drone to a safe altitude (0.2m .. max_drone_alt_m)."""
    _check_estop()
    if not (0.2 <= altitude_m <= _limits.max_drone_alt_m):
        raise ValueError(f"altitude_m must be in [0.2, {_limits.max_drone_alt_m}]")
    res = _sim.drone_takeoff(altitude_m=altitude_m, drone_id=drone_id)
    _board.tft_status("DRONE TAKEOFF", [f"ID: {drone_id}", f"ALT: {altitude_m:.2f} m"], "#22c55e")
    _board.speaker_beep(880, 120)
    return {"ok": True, "altitude_m": altitude_m, "result": res}


@mcp.tool()
def drone_move_to(
    x: float,
    y: float,
    z: float,
    yaw_deg: float = 0.0,
    drone_id: str = "drone-1",
) -> dict[str, Any]:
    """Fly the 3D drone to Cartesian coordinates (x, y, z) within workspace safety bounds."""
    _check_estop()
    radius = math.hypot(x, y)
    if radius > _limits.max_drone_radius_m:
        raise ValueError(
            f"Target radius {radius:.2f}m exceeds safety limit {_limits.max_drone_radius_m}m"
        )
    if not (0.2 <= z <= _limits.max_drone_alt_m):
        raise ValueError(f"z={z:.2f}m outside safe altitude [0.2, {_limits.max_drone_alt_m}]")
    res = _sim.drone_move_to(x=x, y=y, z=z, yaw_deg=yaw_deg, drone_id=drone_id)
    _board.tft_status("DRONE WAYPOINT", [f"X:{x:.1f} Y:{y:.1f} Z:{z:.1f}", f"YAW:{yaw_deg:.0f} deg"], "#3b82f6")
    return {"ok": True, "target": [x, y, z], "yaw_deg": yaw_deg, "result": res}


@mcp.tool()
def drone_land(drone_id: str = "drone-1") -> dict[str, Any]:
    """Land the 3D simulated drone safely."""
    res = _sim.drone_land(drone_id=drone_id)
    _board.tft_status("DRONE LANDED", [f"ID: {drone_id}", "MOTORS IDLE"], "#22c55e")
    _board.speaker_beep(523, 160)
    return {"ok": True, "result": res}


@mcp.tool()
def arm_set_joints(
    j1: float,
    j2: float,
    j3: float,
    j4: float = 0.0,
    j5: float = 0.0,
    j6: float = 0.0,
    gripper: float = 1.0,
    arm_id: str = "arm-1",
) -> dict[str, Any]:
    """Move the 6-DOF simulated robot arm to target joint angles (degrees) + gripper (0..1)."""
    _check_estop()
    vals = [j1, j2, j3, j4, j5, j6]
    for idx, angle in enumerate(vals, start=1):
        if abs(angle) > _limits.max_joint_deg:
            raise ValueError(f"J{idx}={angle} deg exceeds limit +/-{_limits.max_joint_deg} deg")
    joints = ArmJoints(j1=j1, j2=j2, j3=j3, j4=j4, j5=j5, j6=j6, gripper=max(0.0, min(1.0, gripper)))
    res = _sim.arm_set_joints(joints, arm_id=arm_id)
    _board.tft_status("ARM JOINTS", [f"J1:{j1:.0f} J2:{j2:.0f} J3:{j3:.0f}", f"GRIP:{joints.gripper:.2f}"], "#a855f7")
    return {"ok": True, "joints_deg": vals, "gripper": joints.gripper, "result": res}


@mcp.tool()
def arm_move_pose(
    x: float,
    y: float,
    z: float,
    gripper: float = 1.0,
    arm_id: str = "arm-1",
) -> dict[str, Any]:
    """Move the 6-DOF robot arm end-effector to Cartesian pose (x, y, z) in meters."""
    _check_estop()
    if z < 0.02 or z > 1.2 or math.hypot(x, y) > 1.1:
        raise ValueError("Requested end-effector pose is outside safe arm reach envelope")
    res = _sim.arm_move_pose(x=x, y=y, z=z, gripper=gripper, arm_id=arm_id)
    _board.tft_status("ARM POSE", [f"X:{x:.2f} Y:{y:.2f} Z:{z:.2f}", f"GRIP:{gripper:.2f}"], "#a855f7")
    return {"ok": True, "pose": [x, y, z], "gripper": gripper, "result": res}


@mcp.tool()
def arm_grip(open_amount: float, arm_id: str = "arm-1") -> dict[str, Any]:
    """Control the robot arm gripper (0.0 = closed, 1.0 = fully open)."""
    _check_estop()
    clamped = max(0.0, min(1.0, float(open_amount)))
    res = _sim.arm_grip(clamped, arm_id=arm_id)
    _board.speaker_beep(1046 if clamped < 0.3 else 660, 80)
    return {"ok": True, "gripper": clamped, "result": res}


@mcp.tool()
def board_read_imu() -> dict[str, Any]:
    """Read the latest 6-axis IMU sample and Button 1 / Button 2 states from the ws28p board."""
    imu = _board.latest_imu
    if imu is None:
        return {"ok": False, "error": "No IMU sample received yet"}
    pitch, roll = compute_tilt_deg(imu)
    return {
        "ok": True,
        "ax": round(imu.ax, 3),
        "ay": round(imu.ay, 3),
        "az": round(imu.az, 3),
        "gx": round(imu.gx, 2),
        "gy": round(imu.gy, 2),
        "gz": round(imu.gz, 2),
        "pitch_deg": round(pitch, 2),
        "roll_deg": round(roll, 2),
        "buttons": _board.button_states,
    }


@mcp.tool()
def board_tft_status(title: str, line1: str, line2: str = "", color_hex: str = "#22c55e") -> dict[str, Any]:
    """Display an operator status card on the ws28p board's TFT screen."""
    lines = [line1] + ([line2] if line2 else [])
    return _board.tft_status(title=title, lines=lines, color_hex=color_hex)


@mcp.tool()
def board_speaker_alarm(pattern: str = "ok") -> dict[str, Any]:
    """Play an audio pattern ('ok', 'warn', or 'estop') on the ws28p board's speaker."""
    return _board.speaker_alarm(pattern=pattern)


@mcp.tool()
def emergency_stop(reason: str = "Operator or AI safety trigger") -> dict[str, Any]:
    """Immediately halt all simulated motion, latch E-STOP, and alert the ws28p TFT & speaker."""
    global _estop_latched
    _estop_latched = True
    res = _sim.emergency_stop()
    _board.tft_status("E-STOP ACTIVE", [reason[:24], "MOTION HALTED"], "#ef4444")
    _board.speaker_alarm("estop")
    return {"ok": True, "estop_latched": True, "reason": reason, "result": res}


@mcp.tool()
def clear_emergency_stop() -> dict[str, Any]:
    """Clear the software E-STOP latch after verifying the workspace is safe."""
    global _estop_latched
    _estop_latched = False
    _board.tft_status("CELL READY", ["E-STOP CLEARED", "AUTO ENABLED"], "#22c55e")
    _board.speaker_alarm("ok")
    return {"ok": True, "estop_latched": False}


def main() -> None:
    parser = argparse.ArgumentParser(description="RobotOS Motion Workshop MCP Server")
    parser.add_argument("--demo", action="store_true", help="Run in synthetic demo mode without studio-host")
    parser.parse_args()
    mcp.run()


if __name__ == "__main__":
    main()
