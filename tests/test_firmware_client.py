import pytest

from semantic_motion.hardware.firmware_client import FirmwareClient


class FakeSerial:
    def __init__(self, *args, **kwargs):
        self.writes = []
        self.closed = False

    def write(self, data):
        self.writes.append(data)
        return len(data)

    def flush(self):
        pass

    def readline(self):
        last = self.writes[-1] if self.writes else b""
        if last == b"STATUS\\n":
            return b"OK STATUS armed=1 safety=0 position_raw=2050 temperature_raw=24 voltage_raw=120\\n"
        if last == b"ARM\\n":
            return b"OK ARMED\\n"
        if last == b"STOP\\n":
            return b"OK STOPPED\\n"
        if last.startswith(b"MOVE "):
            return b"OK MOVE_ACCEPTED\\n"
        return b"OK TEST\\n"

    def close(self):
        self.closed = True


def test_firmware_client_is_disabled_by_default(monkeypatch):
    monkeypatch.delenv("SEMANTICMOTION_HARDWARE_ENABLED", raising=False)
    with pytest.raises(RuntimeError, match="Hardware is disabled"):
        FirmwareClient("COM1", serial_factory=FakeSerial)


def test_firmware_client_requires_explicit_approval(monkeypatch):
    monkeypatch.setenv("SEMANTICMOTION_HARDWARE_ENABLED", "1")
    fake = FakeSerial()
    client = FirmwareClient("COM1", serial_factory=lambda *a, **k: fake)
    with pytest.raises(PermissionError):
        client.arm(operator_approved=False)
    client.close()


def test_move_limits_are_tight_and_require_armed_state(monkeypatch):
    monkeypatch.setenv("SEMANTICMOTION_HARDWARE_ENABLED", "1")
    client = FirmwareClient("COM1", serial_factory=FakeSerial)
    with pytest.raises(RuntimeError, match="not armed"):
        client.move_joint(1, operator_approved=True)
    with pytest.raises(PermissionError):
        client.move_joint(1, operator_approved=False)
    with pytest.raises(ValueError, match="limited to"):
        client.move_joint(6, operator_approved=True)
    client.close()


def test_read_status_parses_local_controller_telemetry(monkeypatch):
    monkeypatch.setenv("SEMANTICMOTION_HARDWARE_ENABLED", "1")
    client = FirmwareClient("COM1", serial_factory=FakeSerial)
    status = client.read_status()
    assert status["armed"] is True
    assert status["safety"] is False
    assert status["position_raw"] == 2050
    assert status["temperature_raw"] == 24
    assert status["voltage_raw"] == 120
    client.close()
