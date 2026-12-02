"""Typed, versioned contracts shared by planning and local execution."""

import math
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class JointLimit(BaseModel):
    """Per-joint limits; values must come from the actual arm's calibration."""

    model_config = ConfigDict(frozen=True)

    min_deg: float
    max_deg: float
    max_velocity_deg_s: float = Field(gt=0)
    max_acceleration_deg_s2: float = Field(gt=0)

    @model_validator(mode="after")
    def ordered_position_limits(self):
        values = (
            self.min_deg,
            self.max_deg,
            self.max_velocity_deg_s,
            self.max_acceleration_deg_s2,
        )
        if not all(math.isfinite(value) for value in values):
            raise ValueError("joint limits must be finite")
        if self.min_deg >= self.max_deg:
            raise ValueError("min_deg must be less than max_deg")
        return self


class TrajectoryPoint(BaseModel):
    t_s: float = Field(ge=0)
    positions_deg: list[float] = Field(min_length=6, max_length=6)


class ArmMotionPlan(BaseModel):
    schema_version: Literal["1.0"] = "1.0"
    joint_order: tuple[str, ...] = (
        "J1_base", "J2_shoulder", "J3_elbow", "J4_wrist_pitch", "J5_wrist_roll", "J6_tool"
    )
    start_deg: list[float] = Field(min_length=6, max_length=6)
    target_deg: list[float] = Field(min_length=6, max_length=6)
    duration_s: float = Field(gt=0)
    sample_period_s: float = Field(gt=0)
    samples: list[TrajectoryPoint] = Field(min_length=2)
    requires_human_approval: bool = True
    execution_mode: Literal["plan_only"] = "plan_only"

    @model_validator(mode="after")
    def validate_joint_order(self):
        if len(self.joint_order) != 6:
            raise ValueError("joint_order must define six axes")
        if not all(math.isfinite(value) for value in self.start_deg + self.target_deg):
            raise ValueError("plan positions must be finite")
        return self
