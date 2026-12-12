#!/usr/bin/env python3
"""Cross-platform pre-flight diagnostics for RobotOS Motion Workshop (macOS & Windows)."""

from __future__ import annotations

import importlib
import platform
import shutil
import sys

import requests


def check(label: str, ok: bool, detail: str) -> bool:
    badge = "OK  " if ok else "WARN"
    print(f"[{badge}] {label:<26} {detail}")
    return ok


def main() -> int:
    print(f"RobotOS Motion Workshop Doctor — {platform.system()} {platform.machine()}")
    print("=" * 68)
    all_ok = True

    py_ok = sys.version_info >= (3, 10)
    all_ok &= check("Python >= 3.10", py_ok, sys.version.split()[0])

    for pkg in ("numpy", "requests", "websocket", "serial", "rich", "PySide6", "pyqtgraph", "mcp"):
        try:
            importlib.import_module(pkg)
            check(f"Package: {pkg}", True, "installed")
        except Exception as exc:
            all_ok = False
            check(f"Package: {pkg}", False, f"missing ({exc})")

    cli = shutil.which("robotos")
    check("Unified `robotos` CLI", cli is not None, cli or "optional — add via RobotOS Studio -> Environment")

    host_url = "http://127.0.0.1:7421"
    http = requests.Session()
    http.trust_env = False
    host_ok = False
    try:
        r = http.get(f"{host_url}/health", timeout=1.5)
        host_ok = r.status_code == 200
        check("studio-host (:7421)", host_ok, "running" if host_ok else f"HTTP {r.status_code}")
    except Exception:
        check("studio-host (:7421)", False, "not running — open RobotOS Studio first (or use --demo)")

    if host_ok:
        try:
            r = http.post(
                f"{host_url}/invoke",
                json={"cmd": "list_ports", "args": {}},
                timeout=2.0,
            )
            ports = [p for p in r.json().get("result", []) if p.get("kind") == "usb"]
            check(
                "USB Board (ws28p)",
                len(ports) > 0,
                ", ".join(p["name"] for p in ports) if ports else "none plugged in (demo mode still works)",
            )
        except Exception as exc:
            check("USB Board (ws28p)", False, str(exc))

        try:
            r = http.get(f"{host_url}/robotics/state", timeout=1.5)
            check("3D Robotics Bridge", r.status_code == 200, "ready (/robotics/scene, /cmd, /state)")
        except Exception as exc:
            check("3D Robotics Bridge", False, str(exc))

    print("=" * 68)
    if all_ok:
        print("Environment packages look ready! Run `./run.sh` (macOS) or `.\\run.ps1` (Windows).")
    else:
        print("Some Python packages are missing. Run `./setup.sh` (macOS) or `.\\setup.ps1` (Windows).")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
