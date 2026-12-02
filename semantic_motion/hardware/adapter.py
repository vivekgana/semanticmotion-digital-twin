"""Local serial adapter for the ESP32 + FEETECH bus-servo firmware.

This module is deliberately not imported by the existing simulation pipeline.
The physical backend is disabled unless SEMANTICMOTION_HARDWARE_ENABLED=true.
"""

import json
import os
import threading
from typing import Any

from semantic_motion.hardware.contracts import HardwareConfig, HardwareStatus, JointMove


class HardwareConfigurationError(RuntimeError):
    pass


class HardwareSafetyError(RuntimeError):
    pass


class DisabledHardwareAdapter:
    """Safe default used in CI, the Gradio Space, and local development."""

    def get_status(self) -> HardwareStatus:
        return HardwareStatus(
            state="DISABLED_BY_DEFAULT",
            physical_hardware_connected=False,
            estop_ok=False,
            arm_enabled=False,
            servo_present=False,
            fault="Hardware backend is disabled; simulation remains active.",
        )

    def move_joint(self, command: JointMove) -> dict[str, Any]:
        raise HardwareSafetyError(
            "Physical hardware is disabled. Set up a local bench controller and "
            "explicitly enable the hardware backend before requesting motion."
        )


class JsonLineSerialHardwareAdapter:
    """JSON-lines transport to the locally connected ESP32 controller.

    The physical E-stop must cut servo power independently of this software.
    The adapter refuses motion unless operator approval and both controller
    interlocks are reported healthy.
    """

    def __init__(self, config: HardwareConfig, serial_instance: Any | None = None):
        if not config.enabled:
            raise HardwareConfigurationError("HardwareConfig.enabled must be true.")
        if not config.serial_port and serial_instance is None:
            raise HardwareConfigurationError("A local serial_port is required.")

        self.config = config
        self._lock = threading.Lock()
        if serial_instance is not None:
            self._serial = serial_instance
        else:
            try:
                import serial
            except ImportError as exc:
                raise HardwareConfigurationError(
                    "Install hardware-requirements.txt to use the serial adapter."
                ) from exc
            self._serial = serial.Serial(
                port=config.serial_port,
                baudrate=config.baud_rate,
                timeout=config.serial_timeout_s,
                write_timeout=config.serial_timeout_s,
            )

    def close(self) -> None:
        self._serial.close()

    def _exchange(self, payload: dict[str, Any]) -> dict[str, Any]:
        wire = (json.dumps(payload, separators=(",", ":")) + "\n").encode("utf-8")
        with self._lock:
            reset = getattr(self._serial, "reset_input_buffer", None)
            if callable(reset):
                reset()
            self._serial.write(wire)
            line = self._serial.readline()
        if not line:
            raise HardwareSafetyError("No response from local controller.")
        try:
            response = json.loads(line.decode("utf-8").strip())
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise HardwareSafetyError("Controller returned invalid JSON.") from exc
        if not isinstance(response, dict):
            raise HardwareSafetyError("Controller response must be a JSON object.")
        if response.get("ok") is not True:
            raise HardwareSafetyError(str(response.get("error", "Controller rejected request.")))
        return response

    def get_status(self) -> HardwareStatus:
        response = self._exchange({"op": "status"})
        return HardwareStatus.model_validate(response)

    def move_joint(self, command: JointMove) -> dict[str, Any]:
        if command.operator_approved is not True or not command.approval_id.strip():
            raise HardwareSafetyError("A named operator approval is required.")
        if command.servo_id != self.config.servo_id:
            raise HardwareSafetyError("This prototype is restricted to the configured joint ID.")
        if abs(command.target_angle_deg) > self.config.max_target_deg:
            raise HardwareSafetyError("Target exceeds the configured bench travel envelope.")
        if command.max_speed_deg_s > self.config.max_speed_deg_s:
            raise HardwareSafetyError("Requested speed exceeds the configured bench limit.")
        if command.max_acceleration_deg_s2 > self.config.max_acceleration_deg_s2:
            raise HardwareSafetyError("Requested acceleration exceeds the configured bench limit.")

        status = self.get_status()
        if not status.physical_hardware_connected or not status.servo_present:
            raise HardwareSafetyError("The configured servo is not responding.")
        if not status.estop_ok:
            raise HardwareSafetyError("Emergency-stop circuit is open or unhealthy.")
        if not status.arm_enabled:
            raise HardwareSafetyError("The physical arm-enable key/switch is not active.")

        return self._exchange(
            {
                "op": "move",
                "id": command.servo_id,
                "target_deg": command.target_angle_deg,
                "operator_approved": True,
                "max_speed_deg_s": command.max_speed_deg_s,
                "max_acceleration_deg_s2": command.max_acceleration_deg_s2,
                "approval_id": command.approval_id.strip(),
            }
        )


def build_hardware_adapter():
    """Construct the physical adapter only after an explicit local opt-in."""

    enabled = os.getenv("SEMANTICMOTION_HARDWARE_ENABLED", "false").strip().lower()
    if enabled not in {"1", "true", "yes"}:
        return DisabledHardwareAdapter()

    port = os.getenv("SEMANTICMOTION_SERIAL_PORT")
    config = HardwareConfig(
        enabled=True,
        serial_port=port,
        baud_rate=int(os.getenv("SEMANTICMOTION_SERIAL_BAUD", "115200")),
    )
    return JsonLineSerialHardwareAdapter(config)
