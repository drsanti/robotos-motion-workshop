# Cross-Platform Setup Guide (macOS & Windows)

This guide gets both **macOS** and **Windows** laptops ready for all 12 labs in ~5 minutes.

---

## 1. Install RobotOS Studio

### macOS (Apple Silicon)
Run the 1-line installer in Terminal:
```bash
curl -fsSL https://raw.githubusercontent.com/drsanti/robotos-studio/main/scripts/install-macos.sh | sh
```
Or download `RobotOS.Studio_0.1.0_aarch64.dmg` from [Releases](https://github.com/drsanti/robotos-studio-releases/releases/latest), drag to `/Applications`, and run:
```bash
xattr -cr "/Applications/RobotOS Studio.app"
```

### Windows 10 / 11 (x64)
Download and run `RobotOS.Studio_0.1.0_x64-setup.exe` (or `.msi`) from [Releases](https://github.com/drsanti/robotos-studio-releases/releases/latest).

---

## 2. Flash & Connect the `ws28p` IMU Board

1. Plug the `ws28p` board into USB (use a data-capable USB-C cable).
2. Open **RobotOS Studio** → click **Flash Firmware**:
   - Select the USB port (macOS: `usbmodemXXXX`, Windows: `COMx`).
   - Select **Board SKU**: `WS28P (IMU · No mic)`.
   - Click **Flash Firmware** (works 100% offline using bundled `espflash`!).
3. Close Flash Firmware and click **Connect** in the top-right header.
4. *(Optional)* Open **Main Menu → AI & Tools Environment → Add to Terminal** to add the unified `robotos` CLI to your `PATH`.

---

## 3. Set Up the Workshop Python Environment

### macOS / Linux
```bash
cd robotos-motion-workshop
chmod +x setup.sh && ./setup.sh
source .venv/bin/activate
python doctor.py
```

### Windows (PowerShell)
```powershell
cd robotos-motion-workshop
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\setup.ps1
.\.venv\Scripts\Activate.ps1
python doctor.py
```

---

## 4. Verify with `doctor.py`

`python doctor.py` checks:
- Python version (3.10+)
- `PySide6`, `pyqtgraph`, `numpy`, `requests`, `websocket-client`, `rich`, `mcp`
- `studio-host` health (`http://127.0.0.1:7421/health`)
- Connected `ws28p` board on USB (`list_ports`)
- 3D Robotics bridge (`/state`)

If `studio-host` is not running, simply open **RobotOS Studio** — it starts `studio-host` automatically on port `7421`.

---

## 5. Troubleshooting

| Symptom | macOS Fix | Windows Fix |
|---|---|---|
| `studio-host` unreachable on `:7421` | Open **RobotOS Studio.app** | Open **RobotOS Studio** from Start Menu |
| USB board not detected | Check `ls /dev/cu.usbmodem*`; try another USB-C data cable | Check **Device Manager → Ports (COM & LPT)** for `USB Serial Device (COMx)` |
| PySide6 Qt plugin error | Re-run `./setup.sh` inside `.venv` | Re-run `.\setup.ps1` and verify Visual C++ Redistributable is installed |
| Port busy when running direct serial | Disconnect the board in RobotOS Studio or use the default `--host http://127.0.0.1:7421` mode | Same — default `studio-host` mode shares the board cleanly across Studio + Python |
