import pytest

from semantic_motion.hardware.contracts import JointLimit
from semantic_motion.hardware.gateway import (
    execute_approved_single_joint_proposal,
    prepare_single_joint_proposal,
    prepare_six_axis_plan,
)


class FakeClient:
    MAX_BENCH_ANGLE_DEG = 5.0

    def __init__(self):
        self.calls = []

    def arm(self, *, operator_approved):
        self.calls.append(("arm", operator_approved))
        return "OK ARMED"

    def move_joint(self, target_deg, *, operator_approved):
        self.calls.append(("move", target_deg, operator_approved))
        return "OK MOVE_ACCEPTED"


def test_prepare_single_joint_proposal_is_l1_l2_only():
    proposal = prepare_single_joint_proposal("Move test joint", 2.0)
    assert proposal["action"] == "move_joint"
    assert proposal["requires_human_approval"] is True
    assert proposal["trajectory_checks"]["valid"] is True
    assert proposal["execution_mode"] == "single_joint_bench_only"


def test_proposal_rejects_motion_beyond_bench_range():
    with pytest.raises(ValueError, match=r"within \\+/-5"):
        prepare_single_joint_proposal("Move test joint", 6.0)


def test_l3_requires_approval_and_validated_proposal():
    proposal = prepare_single_joint_proposal("Move test joint", 1.0)
    client = FakeClient()
    with pytest.raises(PermissionError, match="named operator approval"):
        execute_approved_single_joint_proposal(
            proposal, client, operator_approved=False, approval_id=""
        )
    result = execute_approved_single_joint_proposal(
        proposal, client, operator_approved=True, approval_id="bench-test-001"
    )
    assert result == "OK MOVE_ACCEPTED"
    assert client.calls == [("arm", True), ("move", 1.0, True)]


def test_six_axis_plan_api_stays_plan_only():
    limits = [
        JointLimit(
            min_deg=-90,
            max_deg=90,
            max_velocity_deg_s=20,
            max_acceleration_deg_s2=40,
        )
        for _ in range(6)
    ]
    plan = prepare_six_axis_plan([0] * 6, [1, 2, 3, 4, 5, 6], limits)
    assert plan.execution_mode == "plan_only"
    assert plan.requires_human_approval is True
