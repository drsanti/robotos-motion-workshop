"""Cross-platform ws28p IMU + 2-Button + TFT + Speaker client (studio-host HTTP/WS + demo mode)."""

from __future__ import annotations

import json
import math
import os
import queue
import threading
import time
from typing import Callable, Optional
from urllib.parse import urlparse

import requests

from .models import ButtonEvent, ImuSample

try:
    import websocket  # type: ignore
except ImportError:
    websocket = None


class Ws28pBoardClient:
    """Connects to the ws28p board through RobotOS Studio's local `studio-host` (:7421)
    or runs a realistic 50 Hz synthetic simulator when `demo=True`.
    """

    def __init__(
        self,
        host_url: str = "http://127.0.0.1:7421",
        demo: bool = False,
        timeout: float = 2.5,
    ) -> None:
        self.host_url = host_url.rstrip("/")
        self.ws_url = self.host_url.replace("http://", "ws://").replace("https://", "wss://") + "/events"
        self.demo = demo
        self.timeout = timeout
        self._http = requests.Session()
        self._http.trust_env = False

        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._imu_queue: "queue.Queue[ImuSample]" = queue.Queue(maxsize=256)
        self._btn_queue: "queue.Queue[ButtonEvent]" = queue.Queue(maxsize=64)
        self._latest_imu: Optional[ImuSample] = None
        self._btn_state: dict[int, bool] = {1: False, 2: False}
        self._imu_listeners: list[Callable[[ImuSample], None]] = []
        self._btn_listeners: list[Callable[[ButtonEvent], None]] = []
        self._tft_log: list[str] = []
        self._speaker_log: list[str] = []

    def invoke(self, cmd: str, args: Optional[dict] = None, timeout: Optional[float] = None) -> dict:
        if self.demo:
            return {"ok": True, "demo": True, "cmd": cmd, "args": args or {}}
        resp = self._http.post(
            f"{self.host_url}/invoke",
            json={"cmd": cmd, "args": args or {}},
            timeout=timeout if timeout is not None else self.timeout,
        )
        resp.raise_for_status()
        data = resp.json()
        if not data.get("ok", False):
            raise RuntimeError(data.get("error") or f"studio-host command `{cmd}` failed")
        return data.get("result", {})

    def health(self) -> bool:
        if self.demo:
            return True
        try:
            r = self._http.get(f"{self.host_url}/health", timeout=1.2)
            return r.status_code == 200
        except Exception:
            return False

    def ensure_connected(self) -> bool:
        """Ensure studio-host is connected to the plugged-in USB board (macOS & Windows)."""
        if self.demo:
            return True
        try:
            st = self.invoke("backend_status", {})
            if st.get("connected"):
                return True
            port = None
            try:
                probed = self.invoke("probe_boards", {}, timeout=6.0)
                if isinstance(probed, list) and probed:
                    port = probed[0].get("port")
            except Exception:
                pass
            if not port:
                ports = self.invoke("list_ports", {}, timeout=4.0)
                if isinstance(ports, list):
                    usb = [p for p in ports if p.get("kind") == "usb" and p.get("name")]
                    if usb:
                        port = usb[0]["name"]
            if port:
                # Retry once so even older studio-host builds (without TimeSync 0x8B)
                # reliably catch the ~10 s periodic BoardInfo (0x28) frame on non-Wi-Fi boards.
                for attempt in range(2):
                    try:
                        self.invoke("connect", {"port": port}, timeout=16.0)
                        return True
                    except Exception:
                        if attempt == 0:
                            time.sleep(0.5)
                            continue
                        raise
        except Exception:
            pass
        return False

    def ensure_live_stream(self) -> None:
        """Best-effort: ensure studio-host is connected to the board and pumping IMU/button events."""
        if self.demo:
            return
        try:
            if self.ensure_connected():
                self.invoke("live_scope_start", {})
        except Exception:
            pass

    def on_imu(self, callback: Callable[[ImuSample], None]) -> None:
        self._imu_listeners.append(callback)

    def on_button(self, callback: Callable[[ButtonEvent], None]) -> None:
        self._btn_listeners.append(callback)

    @property
    def latest_imu(self) -> Optional[ImuSample]:
        return self._latest_imu

    @property
    def button_states(self) -> dict[int, bool]:
        return dict(self._btn_state)

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        if not self.demo:
            threading.Thread(target=self.ensure_live_stream, daemon=True).start()
        target = self._demo_loop if self.demo else self._ws_loop
        self._thread = threading.Thread(target=target, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.5)

    def read_imu(self, timeout: float = 0.1) -> Optional[ImuSample]:
        try:
            return self._imu_queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def read_button(self, timeout: float = 0.01) -> Optional[ButtonEvent]:
        try:
            return self._btn_queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def simulate_button(self, button_id: int, event: str = "short") -> None:
        """Inject a Button 1 or Button 2 event (useful in demo mode & automated tests)."""
        bid = 1 if button_id == 1 else 2
        ev_kind = event if event in ("down", "up", "short", "long") else "short"
        self._emit_button(
            ButtonEvent(
                timestamp=time.time(),
                button_id=bid,  # type: ignore[arg-type]
                pressed=ev_kind in ("down", "short", "long"),
                event=ev_kind,  # type: ignore[arg-type]
            )
        )

    # --- Actuators: TFT Display & Speaker ---

    def _invoke_board_cmd(self, cmd: str, args: dict) -> dict:
        """Invoke a board actuator command, auto-connecting to USB board once if not connected."""
        try:
            return self.invoke(cmd, args)
        except Exception:
            if self.ensure_connected():
                return self.invoke(cmd, args)
            raise

    def tft_status(
        self,
        title: str,
        lines: list[str],
        color_hex: str = "#22c55e",
    ) -> dict:
        """Send a formatted status card to the ws28p TFT display."""
        summary = f"TFT [{color_hex}] {title} | {' ; '.join(lines)}"
        self._tft_log.append(summary)
        if self.demo:
            return {"ok": True, "demo": True, "rendered": summary}
        try:
            return self._invoke_board_cmd(
                "board_tft_text",
                {"title": title, "lines": lines, "color": color_hex},
            )
        except Exception as exc:
            return {"ok": False, "simulated": True, "error": str(exc), "rendered": summary}

    def tft_clear(self) -> dict:
        self._tft_log.append("TFT [CLEAR]")
        if self.demo:
            return {"ok": True, "demo": True}
        try:
            return self._invoke_board_cmd("board_tft_clear", {})
        except Exception as exc:
            return {"ok": False, "simulated": True, "error": str(exc)}

    def tft_draw(
        self,
        ops: list[dict],
        *,
        fullscreen: bool = False,
        mode: int | None = None,
        port: str | None = None,
    ) -> dict:
        """Send batched DrawOp primitives (fill_rect, text, circle, line, blit) to the TFT.

        Requires `robotos-host` v0.2+ and `robotos-fw` v0.4.1-rc2+ for `fullscreen=True` (`mode=3`,
        double-tap touchscreen to toggle back/forth with PSRAM snapshot).
        """
        self._tft_log.append(f"TFT [DRAW {len(ops)} ops fullscreen={fullscreen}]")
        if self.demo:
            return {"ok": True, "demo": True, "ops": len(ops)}
        payload: dict = {"ops": list(ops), "fullscreen": bool(fullscreen), "canvasLocal": not fullscreen}
        if mode is not None:
            payload["mode"] = int(mode)
        if port:
            payload["port"] = port
        try:
            return self._invoke_board_cmd("board_tft_draw", payload)
        except Exception as exc:
            return {"ok": False, "simulated": True, "error": str(exc)}

    def speaker_beep(
        self,
        freq_hz: int = 880,
        duration_ms: int = 180,
        volume: float = 0.6,
    ) -> dict:
        """Play a tone on the ws28p board speaker."""
        entry = f"SPEAKER {freq_hz}Hz {duration_ms}ms vol={volume:.2f}"
        self._speaker_log.append(entry)
        if self.demo:
            return {"ok": True, "demo": True, "played": entry}
        try:
            return self._invoke_board_cmd(
                "board_speaker_tone",
                {"freqHz": int(freq_hz), "durationMs": int(duration_ms), "volume": float(volume)},
            )
        except Exception as exc:
            return {"ok": False, "simulated": True, "error": str(exc), "played": entry}

    def speaker_alarm(self, pattern: str = "warn") -> dict:
        """Play a predefined industrial alert pattern: ok | warn | estop."""
        patterns = {
            "ok": [(880, 100), (1320, 140)],
            "warn": [(660, 150), (660, 150)],
            "estop": [(1046, 220), (523, 220), (1046, 220)],
        }
        seq = patterns.get(pattern, patterns["warn"])
        for hz, ms in seq:
            self.speaker_beep(hz, ms)
            time.sleep(ms / 1000.0 * 0.6)
        return {"ok": True, "pattern": pattern}

    # --- Internal streaming loops ---

    def _emit_imu(self, sample: ImuSample) -> None:
        self._latest_imu = sample
        try:
            self._imu_queue.put_nowait(sample)
        except queue.Full:
            try:
                self._imu_queue.get_nowait()
                self._imu_queue.put_nowait(sample)
            except queue.Empty:
                pass
        for cb in list(self._imu_listeners):
            try:
                cb(sample)
            except Exception:
                pass

    def _emit_button(self, ev: ButtonEvent) -> None:
        self._btn_state[ev.button_id] = ev.pressed
        try:
            self._btn_queue.put_nowait(ev)
        except queue.Full:
            pass
        for cb in list(self._btn_listeners):
            try:
                cb(ev)
            except Exception:
                pass

    def _demo_loop(self) -> None:
        t0 = time.monotonic()
        last_btn = t0
        toggle = 1
        while self._running:
            t = time.monotonic() - t0
            # Realistic 50 Hz IMU with gentle tilt + 6 Hz subtle motor vibration
            ax = 2.4 * math.sin(0.6 * t) + 0.35 * math.sin(2 * math.pi * 6.0 * t)
            ay = 1.8 * math.cos(0.45 * t) + 0.25 * math.cos(2 * math.pi * 12.0 * t)
            az = 9.81 - 0.15 * abs(math.sin(0.6 * t))
            gx = 18.0 * math.cos(0.6 * t)
            gy = -14.0 * math.sin(0.45 * t)
            gz = 6.0 * math.sin(0.3 * t)
            self._emit_imu(ImuSample(time.time(), ax, ay, az, gx, gy, gz))

            # Periodic synthetic button pulse every 8 seconds in demo mode
            if time.monotonic() - last_btn >= 8.0:
                last_btn = time.monotonic()
                self.simulate_button(toggle, "short")
                toggle = 2 if toggle == 1 else 1
            time.sleep(0.02)

    def _ws_loop(self) -> None:
        if websocket is None:
            self._demo_loop()
            return
        parsed = urlparse(self.ws_url)
        is_local = parsed.hostname in ("127.0.0.1", "localhost", "::1")
        if is_local:
            for env_key in ("NO_PROXY", "no_proxy"):
                cur = os.environ.get(env_key, "")
                parts = [p.strip() for p in cur.split(",") if p.strip()]
                for host in ("127.0.0.1", "localhost", "::1"):
                    if host not in parts:
                        parts.append(host)
                os.environ[env_key] = ",".join(parts)
        while self._running:
            try:
                ws = websocket.create_connection(self.ws_url, timeout=3.0)
                ws.settimeout(0.5)
                while self._running:
                    try:
                        raw = ws.recv()
                    except websocket.WebSocketTimeoutException:
                        continue
                    if not raw:
                        break
                    msg = json.loads(raw)
                    ev = msg.get("event", "")
                    payload = msg.get("payload") or {}
                    if ev in ("imu-sample", "imu-frame", "motion-frame"):
                        self._emit_imu(
                            ImuSample(
                                timestamp=time.time(),
                                ax=float(payload.get("ax", payload.get("x", 0.0))),
                                ay=float(payload.get("ay", payload.get("y", 0.0))),
                                az=float(payload.get("az", payload.get("z", 9.81))),
                                gx=float(payload.get("gx", 0.0)),
                                gy=float(payload.get("gy", 0.0)),
                                gz=float(payload.get("gz", 0.0)),
                            )
                        )
                    elif ev in ("button-edge", "button-event", "board-button"):
                        raw_key = payload.get("key", payload.get("button", payload.get("id", 0)))
                        key_int = int(raw_key)
                        # studio-host button-edge uses 0-indexed keys (0=BTN1, 1=BTN2); fallback supports 1/2
                        bid = 1 if key_int in (0, 1) and ("key" in payload and key_int == 0 or "key" not in payload and key_int == 1) else 2
                        kind = str(payload.get("event", payload.get("kind", "down")))
                        if kind not in ("down", "up", "short", "long"):
                            kind = "short"
                        pressed = (kind == "down") if ev == "button-edge" else bool(payload.get("pressed", kind != "up"))
                        self._emit_button(
                            ButtonEvent(
                                timestamp=time.time(),
                                button_id=bid,  # type: ignore[arg-type]
                                pressed=pressed,
                                event=kind,  # type: ignore[arg-type]
                            )
                        )
                ws.close()
            except Exception:
                time.sleep(1.0)
