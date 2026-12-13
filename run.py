#!/usr/bin/env python3
"""Cross-platform interactive & direct launcher for RobotOS Motion & Automation Workshop.

Usage (macOS / Linux):
  ./run.sh                  # Interactive menu
  ./run.sh 4                # Run Example 04 (auto-detects live studio-host :7421 or falls back to --demo)
  ./run.sh 7 --demo         # Force synthetic demo mode
  ./run.sh 7 --live         # Force live RobotOS Studio connection
  ./run.sh doctor           # Run environment & hardware diagnostics

Usage (Windows PowerShell):
  .\\run.ps1
  .\\run.ps1 4
  .\\run.ps1 7 --demo
  .\\run.ps1 doctor
"""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time
import urllib.request

ROOT = Path(__file__).resolve().parent
DEFAULT_HOST = os.environ.get("ROBOTOS_HOST_URL", "http://127.0.0.1:7421")


@dataclass(frozen=True)
class ExampleEntry:
    num: str
    track: str
    title: str
    script: str
    default_args: tuple[str, ...] = ()


EXAMPLES: list[ExampleEntry] = [
    ExampleEntry("01", "Track 1 · CLI & ws28p I/O", "IMU & Dual-Button Telemetry Monitor", "examples/01-cli-imu-button-monitor/cli.py"),
    ExampleEntry("02", "Track 1 · CLI & ws28p I/O", "TFT Display & Speaker Alert Controller", "examples/02-cli-tft-speaker-control/cli.py", ("status", "--state", "ok", "--line1", "WORKSHOP READY", "--line2", "WS28P HMI OK")),
    ExampleEntry("03", "Track 1 · CLI & ws28p I/O", "Vibration RMS & FFT Condition Monitor", "examples/03-cli-vibration-fft-diagnostics/cli.py"),
    ExampleEntry("04", "Track 2 · PySide6 Board HMI", "Real-Time 6-Axis IMU Oscilloscope", "examples/04-gui-realtime-imu-scope/main.py"),
    ExampleEntry("05", "Track 2 · PySide6 Board HMI", "Board HMI & Actuator Control Panel", "examples/05-gui-board-hmi-controller/main.py"),
    ExampleEntry("06", "Track 2 · PySide6 Board HMI", "Motion DAQ & Live FFT Spectrum Analyzer", "examples/06-gui-motion-daq-analyzer/main.py"),
    ExampleEntry("07", "Track 3 · PySide6 3D Sim GUIs", "3D Drone Flight Console & IMU Tilt-to-Fly", "examples/07-gui-drone-flight-console/main.py"),
    ExampleEntry("08", "Track 3 · PySide6 3D Sim GUIs", "6-DOF Robot Arm Teach Pendant", "examples/08-gui-robot-arm-teach-pendant/main.py"),
    ExampleEntry("09", "Track 3 · PySide6 3D Sim GUIs", "Closed-Loop PID Altitude Tuner", "examples/09-gui-closed-loop-pid-controller/main.py"),
    ExampleEntry("10", "Track 4 · LLM / MCP Control", "Drone Mission Validator (MCP Track)", "examples/10-mcp-setup-and-drone-mission/mission_validator.py"),
    ExampleEntry("11", "Track 4 · LLM / MCP Control", "6-DOF Arm 2x2 Palletizer (MCP Track)", "examples/11-mcp-robot-arm-automation/palletizer_logic.py"),
    ExampleEntry("12", "Track 4 · LLM / MCP Control", "Capstone: HIL Safety Cell Supervisor", "examples/12-mcp-capstone-hil-safety-cell/main.py"),
    ExampleEntry("13", "Track 4 · LLM / MCP Control", "Multi-Board Fleet, Zenoh & MCP TFT", "examples/13-multi-board-fleet-and-mcp-tft/cli.py"),
]


def find_studio_host_binary() -> Path | None:
    """Locate an installed robotos-host (v0.2+) or studio-host (v0.1) binary on Windows, macOS, or Linux."""
    candidates: list[Path] = []
    if platform.system() == "Windows":
        local_app = os.environ.get("LOCALAPPDATA", "")
        prog_files = os.environ.get("ProgramFiles", r"C:\Program Files")
        prog_x86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
        for name in ("robotos-host.exe", "studio-host.exe"):
            if local_app:
                candidates.append(Path(local_app) / "RobotOS Studio" / name)
            candidates.append(Path(prog_files) / "RobotOS Studio" / name)
            candidates.append(Path(prog_x86) / "RobotOS Studio" / name)
            which = shutil.which(name)
            if which:
                candidates.append(Path(which))
    elif platform.system() == "Darwin":
        for name in ("robotos-host", "studio-host"):
            candidates.append(Path("/Applications/RobotOS Studio.app/Contents/MacOS") / name)
            candidates.append(Path.home() / "Applications" / "RobotOS Studio.app" / "Contents" / "MacOS" / name)
            which = shutil.which(name)
            if which:
                candidates.append(Path(which))
    else:
        for name in ("robotos-host", "studio-host"):
            which = shutil.which(name)
            if which:
                candidates.append(Path(which))

    for p in candidates:
        if p.is_file():
            return p
    return None


def try_autostart_studio_host(host_url: str = DEFAULT_HOST) -> bool:
    """If studio-host is installed locally, start it detached and wait up to 3s for /health."""
    if not host_url.startswith(("http://127.0.0.1", "http://localhost")):
        return False
    bin_path = find_studio_host_binary()
    if bin_path is None:
        return False
    print(f"[launcher] Auto-starting installed studio-host: {bin_path}")
    try:
        kwargs: dict = {
            "stdin": subprocess.DEVNULL,
            "stdout": subprocess.DEVNULL,
            "stderr": subprocess.DEVNULL,
            "cwd": str(bin_path.parent),
        }
        if platform.system() == "Windows":
            # CREATE_NO_WINDOW | DETACHED_PROCESS
            kwargs["creationflags"] = 0x08000000 | 0x00000008
        else:
            kwargs["start_new_session"] = True
        subprocess.Popen([str(bin_path)], **kwargs)
    except Exception as exc:
        print(f"[launcher] Could not auto-start studio-host: {exc}")
        return False

    deadline = time.monotonic() + 3.5
    while time.monotonic() < deadline:
        if is_studio_host_reachable(host_url):
            print("[launcher] studio-host is now online on :7421!")
            return True
        time.sleep(0.25)
    return False


def is_studio_host_reachable(host_url: str = DEFAULT_HOST) -> bool:
    """Check if RobotOS Studio's local studio-host (:7421) is alive (bypassing system proxies)."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    url = f"{host_url.rstrip('/')}/health"
    for _ in range(2):
        try:
            with opener.open(url, timeout=1.5) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            pass
    return False


def print_menu(host_online: bool) -> None:
    mode_badge = "LIVE (RobotOS Studio detected on :7421)" if host_online else "AUTO-DEMO (RobotOS Studio not detected — will run with --demo)"
    print("\n============================================================")
    print("  RobotOS Motion & Automation Workshop — Ready-to-Run Menu")
    print("============================================================")
    print(f"  Status: {mode_badge}\n")
    last_track = ""
    for ex in EXAMPLES:
        if ex.track != last_track:
            print(f"  {ex.track}")
            last_track = ex.track
        print(f"    [{ex.num}] {ex.title}")
    print("\n  Utilities")
    print("    [doctor] Run environment & hardware pre-flight check")
    print("    [q]      Quit\n")


def find_example(token: str) -> ExampleEntry | None:
    clean = token.strip().lstrip("0") or "0"
    for ex in EXAMPLES:
        if ex.num.lstrip("0") == clean or ex.num == token.strip():
            return ex
    return None


def launch_target(target: str, extra_args: list[str]) -> int:
    key = target.strip().lower()
    if key == "doctor":
        return subprocess.call([sys.executable, str(ROOT / "doctor.py"), *extra_args])

    force_demo = "--demo" in extra_args
    force_live = "--live" in extra_args
    pass_args = [a for a in extra_args if a != "--live"]

    host_online = is_studio_host_reachable()
    if not host_online and not force_demo:
        host_online = try_autostart_studio_host()
    if not force_demo and not force_live and not host_online:
        print(f"[launcher] RobotOS Studio ({DEFAULT_HOST}) not detected -> auto-enabling --demo mode.")
        print("[launcher] Note: In --demo mode nothing is sent to the physical ws28p TFT/speaker.")
        print("[launcher] To run LIVE: open RobotOS Studio first, then re-run (or run `doctor` to diagnose).")
        pass_args = ["--demo", *pass_args]
    elif force_live and not host_online:
        print("[launcher] Warning: --live forced, but http://127.0.0.1:7421 is not responding.")

    if key == "mcp":
        print("[launcher] Python MCP server has been replaced by RobotOS Studio's Built-in 3D Scene MCP Server.")
        print("[launcher] Enable it in RobotOS Studio (Menu -> Built-in MCP Server):")
        print("           http://127.0.0.1:7421/robotos/mcp")
        return 0

    ex = find_example(key)
    if ex is None:
        print(f"[launcher] Unknown target '{target}'. Use 1..12, 'doctor', or '--list'.")
        return 2

    # For Example 02 (subcommand CLI), supply a sensible default status card if user didn't specify a subcommand
    has_positional = any(not a.startswith("-") for a in pass_args)
    if ex.default_args and not has_positional:
        pass_args = [*pass_args, *ex.default_args]

    script_path = ROOT / ex.script
    print(f"[launcher] Running Example {ex.num}: {ex.title}")
    print(f"[launcher] Command: {script_path.relative_to(ROOT)} {' '.join(pass_args)}\n")
    return subprocess.call([sys.executable, str(script_path), *pass_args])


def main() -> None:
    args = sys.argv[1:]
    if args and args[0] in ("-h", "--help", "--list", "list"):
        print_menu(is_studio_host_reachable())
        sys.exit(0)

    if args:
        sys.exit(launch_target(args[0], args[1:]))

    # Interactive mode
    while True:
        print_menu(is_studio_host_reachable())
        try:
            choice = input("Select example [01-12, doctor, q]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not choice or choice.lower() in ("q", "quit", "exit"):
            break
        parts = choice.split()
        launch_target(parts[0], parts[1:])


if __name__ == "__main__":
    main()
