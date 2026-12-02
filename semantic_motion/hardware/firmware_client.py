"""Local USB-serial client for the single-joint ESP32 bench firmware.

This module is intentionally separate from the hosted Gradio app. It requires
an explicit environment flag, an explicit approval argument, a physical key
interlock, and a hardwired emergency-stop circuit in the embedded controller.
"""

from __future__ import annotations

import math
import os
import threading
from typing import Any


class FirmwareClient:
    MAX_BENCH_ANGLE_DEG = 5.0

    def __init__(
        self,
        port: str,
        baudrate: int = 115200,
        *,
        serial_factory: Any | None = None,
        heartbeat_interval_s: float = 0.5,
    ) -> None:
        if os.getenv("SEMANTICMOTION_HARDWARE_ENABLED") != "1":
            raise RuntimeError(
                "Hardware is disabled. Set SEMANTICMOTION_HARDWARE_ENABLED=1 "
                "only on the local bench after the hardwired safety circuit is verified."
            )
        if not port or not port.strip():
            raise ValueError("A local ESP32 serial port is required")
        if not math.isfinite(heartbeat_interval_s) or heartbeat_interval_s <= 0:
            raise ValueError("heartbeat_interval_s must be a finite positive value")
        if serial_factory is None:
            try:
                import serial
            except ImportError as exc:
                raise RuntimeError(
                    "Install the optional hardware dependencies from requirements-hardware.txt"
                ) from exc
            serial_factory = serial.Serial
        self._serial = serial_factory(port, baudrate, timeout=2)
        self._lock = threading.Lock()
        self._armed = False
        self._heartbeat_interval_s = heartbeat_interval_s
        self._heartbeat_stop = threading.Event()
        self._heartbeat_thread: threading.Thread | None = None

    def _request(self, command: str) -> str:
        with self._lock:
            self._serial.write((command + "\n").encode("ascii"))
            self._serial.flush()
            response = self._serial.readline().decode("ascii", errors="replace").strip()
        if not response.startswith("OK"):
            raise RuntimeError(f"ESP32 rejected {command.split()[0]}: {response or 'no response'}")
        return response

    def arm(self, *, operator_approved: bool) -> str:
        if not operator_approved:
            raise PermissionError("Explicit operator approval is required to arm the bench joint.")
        response = self._request("ARM")
        self._armed = True
        self._heartbeat_stop.clear()
        self._heartbeat_thread = threading.Thread(
            target=self._heartbeat_loop, name="semanticmotion-heartbeat", daemon=True
        )
        self._heartbeat_thread.start()
        return response

    def _heartbeat_loop(self) -> None:
        while not self._heartbeat_stop.wait(self._heartbeat_interval_s):
            try:
                with self._lock:
                    self._serial.write(b"HEARTBEAT\n")
                    self._serial.flush()
            except Exception:
                self._armed = False
                return

    def move_joint(self, target_deg: float, *, operator_approved: bool) -> str:
        if not operator_approved:
            raise PermissionError("Each bench movement requires explicit operator approval.")
        target = float(target_deg)
        if not math.isfinite(target) or not (
            -self.MAX_BENCH_ANGLE_DEG <= target <= self.MAX_BENCH_ANGLE_DEG
        ):
            raise ValueError(
                f"Single-joint prototype travel is limited to +/-{self.MAX_BENCH_ANGLE_DEG} degrees."
            )
        if not self._armed:
            raise RuntimeError("The bench joint is not armed.")
        return self._request(f"MOVE {target:.3f}")

    def read_status(self) -> dict[str, str | int | float | bool]:
        """Read MCU/servo telemetry; values remain uncalibrated until bench verified."""
        response = self._request("STATUS")
        fields: dict[str, str | int | float | bool] = {}
        for item in response.split()[2:]:
            if "=" not in item:
                continue
            key, raw = item.split("=", 1)
            if raw in {"0", "1"} and key in {"armed", "safety"}:
                fields[key] = raw == "1"
                continue
            try:
                fields[key] = int(raw)
            except ValueError:
                try:
                    fields[key] = float(raw)
                except ValueError:
                    fields[key] = raw
        return fields

    def stop(self) -> str:
        self._heartbeat_stop.set()
        self._armed = False
        return self._request("STOP")

    def close(self) -> None:
        # Best-effort software stop before closing the host link; the hardwired
        # E-stop remains the independent safety mechanism.
        try:
            if self._armed:
                self.stop()
        except Exception:
            pass
        self._heartbeat_stop.set()
        if self._heartbeat_thread is not None:
            self._heartbeat_thread.join(timeout=1.0)
        try:
            self._serial.close()
        finally:
            self._armed = False

    def __enter__(self) -> "FirmwareClient":
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        try:
            if self._armed:
                self.stop()
        finally:
            self.close()
