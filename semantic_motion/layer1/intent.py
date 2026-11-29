from pydantic import BaseModel, Field

class MotionIntent(BaseModel):
    action: str = "move_joint"
    target_angle_deg: float = Field(ge=-180, le=180)
    source: str = "demo_ui"
    requires_human_approval: bool = True

def parse_intent(task: str, target_angle_deg: float) -> MotionIntent:
    if not task or not task.strip():
        raise ValueError("Task description is required.")
    # Starter deliberately uses an explicit UI target, not unconstrained LLM output.
    return MotionIntent(target_angle_deg=target_angle_deg)
