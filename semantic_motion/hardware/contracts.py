from pydantic import BaseModel, ConfigDict, Field


class HardwareConfig(BaseModel):
    """Conservative single-joint bench configuration; never enabled by default."""

    model_config = ConfigDict(extra="forbid")

    enabled: bool = False
    serial_port: str | None = None
    baud_rate: int = Field(default=115200, ge=9600, le=921600)
    servo_id: int = Field(default=1, ge=1, le=253)
    max_target_deg: float = Field(default=10.0, gt=0.0, le=10.0)
    max_speed_deg_s: float = Field(default=8.0, gt=0.0, le=8.0)
    max_acceleration_deg_s2: float = Field(default=16.0, gt=0.0, le=16.0)
    serial_timeout_s: float = Field(default=1.0, gt=0.0, le=5.0)


class HardwareStatus(BaseModel):
    model_config = ConfigDict(extra="ignore")

    state: str = "UNKNOWN"
    physical_hardware_connected: bool = False
    estop_ok: bool = False
    arm_enabled: bool = False
    servo_present: bool = False
    servo_id: int | None = None
    position_deg: float | None = None
    voltage_v: float | None = None
    current_raw: int | None = None
    temperature_c: int | None = None
    fault: str | None = None


class JointMove(BaseModel):
    """Only the first benchtop joint is supported by this prototype."""

    model_config = ConfigDict(extra="forbid")

    servo_id: int = Field(default=1, ge=1, le=253)
    target_angle_deg: float = Field(ge=-10.0, le=10.0)
    max_speed_deg_s: float = Field(default=5.0, gt=0.0, le=8.0)
    max_acceleration_deg_s2: float = Field(default=10.0, gt=0.0, le=16.0)
    operator_approved: bool = False
    approval_id: str = Field(default="", max_length=128)
