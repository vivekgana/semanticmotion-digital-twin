"""Deterministic synchronized six-axis trajectory planning.

This planner creates a candidate trajectory only. It does not communicate with
motors and does not establish that a real robot is safe to move.
"""

from __future__ import annotations

import math
from typing import Sequence

import numpy as np

from semantic_motion.hardware.contracts import ArmMotionPlan, JointLimit, TrajectoryPoint


JOINT_COUNT = 6
MAX_PLAN_DURATION_S = 60.0
MIN_SAMPLE_PERIOD_S = 0.005
MAX_SAMPLE_PERIOD_S = 0.1


def _six_finite(values: Sequence[float], label: str) -> list[float]:
    if len(values) != JOINT_COUNT:
        raise ValueError(f"{label} must contain exactly six joint values")
    result = [float(value) for value in values]
    if not all(math.isfinite(value) for value in result):
        raise ValueError(f"{label} values must all be finite")
    return result


def plan_six_axis(
    start_deg: Sequence[float],
    target_deg: Sequence[float],
    limits: Sequence[JointLimit],
    dt_s: float = 0.02,
) -> ArmMotionPlan:
    """Create one synchronized quintic point-to-point plan for six joints.

    Each joint limit must be calibrated for the specific physical assembly.
    The returned plan is always marked as requiring human approval.
    """
    start = _six_finite(start_deg, "start_deg")
    target = _six_finite(target_deg, "target_deg")
    if len(limits) != JOINT_COUNT:
        raise ValueError("limits must contain exactly six JointLimit objects")
    if not math.isfinite(dt_s) or not MIN_SAMPLE_PERIOD_S <= dt_s <= MAX_SAMPLE_PERIOD_S:
        raise ValueError(
            f"dt_s must be between {MIN_SAMPLE_PERIOD_S} and {MAX_SAMPLE_PERIOD_S} seconds"
        )

    durations = [dt_s]
    for index, (initial, final, limit) in enumerate(zip(start, target, limits), start=1):
        if not limit.min_deg <= initial <= limit.max_deg:
            raise ValueError(f"joint {index} start position is outside calibrated limits")
        if not limit.min_deg <= final <= limit.max_deg:
            raise ValueError(f"joint {index} target position is outside calibrated limits")
        distance = abs(final - initial)
        # Quintic s(u)=10u^3-15u^4+6u^5; maximum |s'|=1.875,
        # maximum |s''|=10/sqrt(3).
        durations.append(1.875 * distance / limit.max_velocity_deg_s)
        durations.append(
            math.sqrt((5.7735026919 * distance) / limit.max_acceleration_deg_s2)
        )

    duration = max(durations)
    if duration > MAX_PLAN_DURATION_S:
        raise ValueError(f"plan duration exceeds {MAX_PLAN_DURATION_S} seconds")

    times = np.arange(0.0, duration, dt_s, dtype=float)
    times = np.append(times, duration)
    u = np.clip(times / duration, 0.0, 1.0)
    profile = 10 * u**3 - 15 * u**4 + 6 * u**5
    positions = np.vstack(
        [initial + (final - initial) * profile for initial, final in zip(start, target)]
    ).T

    samples = [
        TrajectoryPoint(
            t_s=round(float(t), 6),
            positions_deg=[round(float(value), 6) for value in row],
        )
        for t, row in zip(times, positions)
    ]
    plan = ArmMotionPlan(
        start_deg=start,
        target_deg=target,
        duration_s=float(duration),
        sample_period_s=dt_s,
        samples=samples,
    )
    result = validate_six_axis_plan(plan, limits)
    if not result["valid"]:
        raise ValueError("; ".join(result["errors"]))
    return plan


def validate_six_axis_plan(
    plan: ArmMotionPlan, limits: Sequence[JointLimit]
) -> dict[str, object]:
    errors: list[str] = []
    if len(limits) != JOINT_COUNT:
        return {"valid": False, "errors": ["Exactly six joint limits are required."]}

    times = np.asarray([point.t_s for point in plan.samples], dtype=float)
    positions = np.asarray([point.positions_deg for point in plan.samples], dtype=float)
    if positions.shape != (len(plan.samples), JOINT_COUNT):
        return {"valid": False, "errors": ["Every trajectory point must contain six positions."]}
    intervals = np.diff(times)
    if len(intervals) == 0 or np.any(intervals <= 0):
        return {"valid": False, "errors": ["Trajectory timestamps must be strictly increasing."]}
    if not np.all(np.isfinite(positions)):
        errors.append("Trajectory contains non-finite positions.")

    for axis, limit in enumerate(limits):
        if np.any(positions[:, axis] < limit.min_deg - 1e-6) or np.any(
            positions[:, axis] > limit.max_deg + 1e-6
        ):
            errors.append(f"Joint {axis + 1} position limit exceeded.")

        velocity = np.diff(positions[:, axis]) / intervals
        if np.max(np.abs(velocity)) > limit.max_velocity_deg_s * 1.04:
            errors.append(f"Joint {axis + 1} velocity limit exceeded.")
        if len(velocity) > 1:
            accel_dt = (intervals[:-1] + intervals[1:]) / 2
            acceleration = np.diff(velocity) / accel_dt
            if np.max(np.abs(acceleration)) > limit.max_acceleration_deg_s2 * 1.10:
                errors.append(f"Joint {axis + 1} acceleration limit exceeded.")

    return {
        "valid": not errors,
        "errors": errors,
        "sample_count": len(plan.samples),
        "duration_s": plan.duration_s,
        "requires_human_approval": plan.requires_human_approval,
        "execution_mode": plan.execution_mode,
    }
