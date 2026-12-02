import pytest

from semantic_motion.hardware.contracts import JointLimit
from semantic_motion.hardware.planner import plan_six_axis, validate_six_axis_plan


def limits():
    return [
        JointLimit(
            min_deg=-90,
            max_deg=90,
            max_velocity_deg_s=20,
            max_acceleration_deg_s2=40,
        )
        for _ in range(6)
    ]


def test_six_axis_plan_is_synchronized_and_requires_approval():
    plan = plan_six_axis([0] * 6, [5, -5, 10, 0, 2, -1], limits())
    assert plan.requires_human_approval is True
    assert plan.execution_mode == "plan_only"
    assert len(plan.samples[0].positions_deg) == 6
    assert plan.samples[0].t_s == 0
    assert plan.samples[-1].positions_deg == [5, -5, 10, 0, 2, -1]
    assert validate_six_axis_plan(plan, limits())["valid"] is True


def test_planner_rejects_wrong_axis_count():
    with pytest.raises(ValueError, match="exactly six"):
        plan_six_axis([0] * 5, [0] * 6, limits())


def test_planner_rejects_uncalibrated_joint_limit_violation():
    with pytest.raises(ValueError, match="joint 2 target"):
        plan_six_axis([0] * 6, [0, 91, 0, 0, 0, 0], limits())


def test_planner_rejects_unsafe_sample_interval():
    with pytest.raises(ValueError, match="dt_s"):
        plan_six_axis([0] * 6, [1] * 6, limits(), dt_s=0.001)
