"""Three-layer hardware proposal path; physical execution is local and opt-in."""

from semantic_motion.hardware.contracts import HardwareConfig, JointMove
from semantic_motion.hardware.adapter import HardwareSafetyError
from semantic_motion.layer1.intent import parse_intent
from semantic_motion.layer2.trajectory import build_trajectory, validate_trajectory


def prepare_joint_move(
    task: str,
    target_angle_deg: float,
    max_velocity_deg_s: float = 5.0,
    max_acceleration_deg_s2: float = 10.0,
) -> dict:
    """Layer 1 intent + Layer 2 trajectory validation; does not contact hardware."""

    intent = parse_intent(task, target_angle_deg)
    trajectory = build_trajectory(
        intent.target_angle_deg,
        max_velocity_deg_s=max_velocity_deg_s,
        max_acceleration_deg_s2=max_acceleration_deg_s2,
    )
    checks = validate_trajectory(
        trajectory,
        max_velocity_deg_s=max_velocity_deg_s,
        max_acceleration_deg_s2=max_acceleration_deg_s2,
    )
    if not checks["valid"]:
        raise ValueError("; ".join(checks["errors"]))
    return {
        "intent": intent.model_dump(),
        "trajectory_checks": checks,
        "trajectory_samples": len(trajectory),
        "target_angle_deg": intent.target_angle_deg,
        "max_velocity_deg_s": max_velocity_deg_s,
        "max_acceleration_deg_s2": max_acceleration_deg_s2,
    }


def execute_approved_joint_move(
    plan: dict,
    adapter,
    config: HardwareConfig,
    *,
    operator_approved: bool,
    approval_id: str,
) -> dict:
    """Layer 3 dispatch. This function is not exposed as an MCP tool."""

    if not config.enabled:
        raise HardwareSafetyError("Hardware is disabled in configuration.")
    if not operator_approved or not approval_id.strip():
        raise HardwareSafetyError("A human approval record is required.")
    if not plan.get("trajectory_checks", {}).get("valid"):
        raise HardwareSafetyError("Layer 2 did not approve this trajectory.")
    target = float(plan["target_angle_deg"])
    if abs(target) > config.max_target_deg:
        raise HardwareSafetyError("Target exceeds the configured hardware travel envelope.")

    command = JointMove(
        servo_id=config.servo_id,
        target_angle_deg=target,
        max_speed_deg_s=min(plan["max_velocity_deg_s"], config.max_speed_deg_s),
        max_acceleration_deg_s2=min(
            plan["max_acceleration_deg_s2"], config.max_acceleration_deg_s2
        ),
        operator_approved=True,
        approval_id=approval_id,
    )
    return adapter.move_joint(command)
