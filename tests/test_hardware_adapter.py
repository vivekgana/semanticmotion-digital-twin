import json

import pytest

from semantic_motion.hardware.adapter import (
    DisabledHardwareAdapter,
    HardwareSafetyError,
    JsonLineSerialHardwareAdapter,
)
from semantic_motion.hardware.contracts import HardwareConfig, JointMove
from semantic_motion.hardware.gateway import prepare_joint_move


class FakeSerial:
    def __init__(self, responses):
        self.responses = [json.dumps(item).encode("utf-8") + b"\n" for item in responses]
        self.writes = []

    def reset_input_buffer(self):
        return None

    def write(self, payload):
        self.writes.append(payload)

    def readline(self):
        return self.responses.pop(0)

    def close(self):
        return None


def test_hardware_adapter_is_disabled_by_default():
    adapter = DisabledHardwareAdapter()
    status = adapter.get_status()
    assert status.physical_hardware_connected is False
    assert status.state == "DISABLED_BY_DEFAULT"
    with pytest.raises(HardwareSafetyError):
        adapter.move_joint(JointMove(target_angle_deg=2))


def test_motion_preview_uses_existing_layer_one_and_two_only():
    plan = prepare_joint_move("move the bench joint slowly", 4.0, 5.0, 10.0)
    assert plan["intent"]["requires_human_approval"] is True
    assert plan["trajectory_checks"]["valid"] is True
    assert plan["trajectory_samples"] > 1


def test_serial_adapter_requires_operator_approval_before_io():
    config = HardwareConfig(enabled=True, serial_port="COM_TEST")
    fake = FakeSerial([])
    adapter = JsonLineSerialHardwareAdapter(config, serial_instance=fake)
    with pytest.raises(HardwareSafetyError, match="operator approval"):
        adapter.move_joint(JointMove(target_angle_deg=2))
    assert fake.writes == []


def test_serial_adapter_refuses_motion_when_estop_is_open():
    config = HardwareConfig(enabled=True, serial_port="COM_TEST")
    fake = FakeSerial(
        [
            {
                "ok": True,
                "state": "READY",
                "physical_hardware_connected": True,
                "estop_ok": False,
                "arm_enabled": True,
                "servo_present": True,
                "servo_id": 1,
            }
        ]
    )
    adapter = JsonLineSerialHardwareAdapter(config, serial_instance=fake)
    command = JointMove(
        target_angle_deg=2,
        operator_approved=True,
        approval_id="bench-test-001",
    )
    with pytest.raises(HardwareSafetyError, match="Emergency-stop"):
        adapter.move_joint(command)
    assert len(fake.writes) == 1
    assert json.loads(fake.writes[0])["op"] == "status"


def test_serial_adapter_requires_both_interlocks_then_moves():
    config = HardwareConfig(enabled=True, serial_port="COM_TEST")
    fake = FakeSerial(
        [
            {
                "ok": True,
                "state": "READY",
                "physical_hardware_connected": True,
                "estop_ok": True,
                "arm_enabled": True,
                "servo_present": True,
                "servo_id": 1,
            },
            {"ok": True, "state": "MOVE_ACCEPTED", "id": 1, "approval_id": "bench-42"},
        ]
    )
    adapter = JsonLineSerialHardwareAdapter(config, serial_instance=fake)
    command = JointMove(
        target_angle_deg=2,
        operator_approved=True,
        approval_id="bench-42",
    )
    result = adapter.move_joint(command)
    assert result["state"] == "MOVE_ACCEPTED"
    assert len(fake.writes) == 2
    assert json.loads(fake.writes[1])["op"] == "move"


def test_serial_adapter_rejects_out_of_envelope_targets():
    config = HardwareConfig(enabled=True, serial_port="COM_TEST")
    fake = FakeSerial([])
    adapter = JsonLineSerialHardwareAdapter(config, serial_instance=fake)
    command = JointMove.model_construct(
        servo_id=1,
        target_angle_deg=12,
        max_speed_deg_s=5,
        max_acceleration_deg_s2=10,
        operator_approved=True,
        approval_id="bench-43",
    )
    with pytest.raises(HardwareSafetyError, match="travel envelope"):
        adapter.move_joint(command)
    assert fake.writes == []


def test_factory_keeps_hardware_disabled_unless_explicitly_enabled(monkeypatch):
    from semantic_motion.hardware.adapter import build_hardware_adapter

    monkeypatch.delenv("SEMANTICMOTION_HARDWARE_ENABLED", raising=False)
    adapter = build_hardware_adapter()
    assert isinstance(adapter, DisabledHardwareAdapter)
    assert adapter.get_status().physical_hardware_connected is False


def test_layer_three_gateway_requires_hardware_enable_and_operator_approval():
    from semantic_motion.hardware.gateway import execute_approved_joint_move

    plan = prepare_joint_move("move the bench joint slowly", 2.0, 5.0, 10.0)
    config = HardwareConfig(enabled=False)
    adapter = DisabledHardwareAdapter()
    with pytest.raises(HardwareSafetyError, match="disabled"):
        execute_approved_joint_move(
            plan,
            adapter,
            config,
            operator_approved=True,
            approval_id="bench-gate-01",
        )
