import json
from semantic_motion.layer1.intent import parse_intent
from semantic_motion.layer2.trajectory import build_trajectory, validate_trajectory
from semantic_motion.layer3.motor import simulate_motor

def run_simulation(task, target_angle_deg, max_velocity_deg_s, max_acceleration_deg_s2, torque_limit_nm):
    intent = parse_intent(task, target_angle_deg)
    trajectory = build_trajectory(
        intent.target_angle_deg,
        max_velocity_deg_s,
        max_acceleration_deg_s2,
    )
    checks = validate_trajectory(trajectory, max_velocity_deg_s, max_acceleration_deg_s2)
    if not checks["valid"]:
        raise ValueError("; ".join(checks["errors"]))
    motor = simulate_motor(intent.target_angle_deg, torque_limit_nm)
    summary = (
        "### Simulation completed\\n"
        f"- Layer 1: intent accepted — `{intent.action}`\\n"
        f"- Layer 2: trajectory valid — {len(trajectory)} samples\\n"
        f"- Layer 3: simulated actuator state — `{motor['state']}`\\n"
        "- No physical hardware was commanded."
    )
    return {
        "summary": summary,
        "trajectory_json": json.dumps({"intent": intent.model_dump(), "checks": checks, "trajectory": trajectory}, indent=2),
        "motor_json": json.dumps(motor, indent=2),
    }
