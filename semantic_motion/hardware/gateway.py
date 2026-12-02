"""Hardware proposal gateway tying the three layers together.

Layer 1 proposes a typed action, Layer 2 validates the trajectory, and Layer 3
is called only after a named human approval. This module is local-only and
must never be imported by the public Gradio Space.
"""

from __future__ import annotations

from typing import Sequence

from semantic_motion.hardware.contracts import ArmMotionPlan, JointLimit
from semantic_motion.hardware.firmware_client import FirmwareClient
from semantic_motion.hardware.planner import plan_six_axis
from semantic_motion.layer1.intent import parse_intent
from semantic_motion.layer2.trajectory import build_trajectory, validate_trajectory


def prepare_single_joint_proposal(
    task: str,
    target_angle_deg: float,
    max_velocity_deg_s: float = 5.0,
    max_acceleration_deg_s2: float = 10.0,
) -> dict:
    """Layer 1 + Layer 2: return a validated proposal without device I/O."""
    intent = parse_intent(task, target_angle_deg)
    if abs(intent.target_angle_deg) > FirmwareClient.MAX_BENCH_ANGLE_DEG:
        raise ValueError("Single-joint prototype target must be within +/-5 degrees.")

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
        "schema_version": "1.0",
        "task": task,
        "source": intent.source,
        "action": intent.action,
        "target_angle_deg": intent.target_angle_deg,
        "requires_human_approval": True,
        "trajectory_checks": checks,
        "trajectory_samples": len(trajectory),
        "max_velocity_deg_s": max_velocity_deg_s,
        "max_acceleration_deg_s2": max_acceleration_deg_s2,
        "execution_mode": "single_joint_bench_only",
    }


def execute_approved_single_joint_proposal(
    proposal: dict,
    client: FirmwareClient,
    *,
    operator_approved: bool,
    approval_id: str,
) -> str:
    """Layer 3: dispatch one bounded target after an explicit operator approval."""
    if proposal.get("schema_version") != "1.0":
        raise ValueError("Unsupported proposal schema.")
    if proposal.get("execution_mode") != "single_joint_bench_only":
        raise ValueError("Only the single-joint bench execution mode is supported.")
    if proposal.get("requires_human_approval") is not True:
        raise PermissionError("Proposal approval policy is missing or invalid.")
    if not proposal.get("trajectory_checks", {}).get("valid"):
        raise ValueError("Layer 2 trajectory validation did not pass.")
    if not operator_approved or not approval_id or not approval_id.strip():
        raise PermissionError("A named operator approval is required.")
    target = float(proposal["target_angle_deg"])
    if abs(target) > FirmwareClient.MAX_BENCH_ANGLE_DEG:
        raise ValueError("Proposal exceeds the single-joint bench travel envelope.")

    # Keep operator approval explicit at both firmware arming and motion request.
    client.arm(operator_approved=True)
    return client.move_joint(target, operator_approved=True)


def prepare_six_axis_plan(
    start_deg: Sequence[float],
    target_deg: Sequence[float],
    limits: Sequence[JointLimit],
    dt_s: float = 0.02,
) -> ArmMotionPlan:
    """Layer 2 planning for the six-axis arm; this is planning-only."""
    return plan_six_axis(start_deg, target_deg, limits, dt_s)
