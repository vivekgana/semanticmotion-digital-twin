import numpy as np

def build_trajectory(target_angle_deg, max_velocity_deg_s, max_acceleration_deg_s2, dt=0.01):
    """Build a bounded quintic point-to-point profile for a simulated single joint.

    This is a demonstration profile, not a validated industrial motion planner.
    """
    if max_velocity_deg_s <= 0 or max_acceleration_deg_s2 <= 0 or dt <= 0:
        raise ValueError("Velocity, acceleration and sample interval must be positive.")
    target = float(target_angle_deg)
    if abs(target) > 180:
        raise ValueError("Target exceeds the simulated joint boundary of +/-180 degrees.")

    distance = abs(target)
    # For s(u)=10u^3-15u^4+6u^5, max |ds/du|=1.875 and
    # max |d²s/du²|=10/sqrt(3) ~= 5.7735.
    duration_for_velocity = 1.875 * distance / max_velocity_deg_s
    duration_for_acceleration = (5.7735026919 * distance / max_acceleration_deg_s2) ** 0.5
    total_time = max(duration_for_velocity, duration_for_acceleration, dt)

    times = np.arange(0.0, total_time + dt, dt)
    u = np.clip(times / total_time, 0.0, 1.0)
    profile = 10 * u**3 - 15 * u**4 + 6 * u**5
    positions = target * profile
    if times[-1] < total_time:
        times = np.append(times, total_time)
        positions = np.append(positions, target)
    else:
        positions[-1] = target
    return [
        {"t_s": round(float(t), 5), "position_deg": round(float(p), 5)}
        for t, p in zip(times, positions)
    ]

def validate_trajectory(samples, max_velocity_deg_s, max_acceleration_deg_s2):
    errors = []
    if len(samples) < 2:
        errors.append("Trajectory must contain at least two samples.")
        return {"valid": False, "errors": errors, "sample_interval_s": 0}

    times = np.array([s["t_s"] for s in samples], dtype=float)
    positions = np.array([s["position_deg"] for s in samples], dtype=float)
    intervals = np.diff(times)
    if np.any(intervals <= 0):
        errors.append("Trajectory timestamps must be strictly increasing.")
    if np.max(np.abs(positions)) > 180:
        errors.append("Joint position boundary exceeded.")
    if len(intervals) and np.all(intervals > 0):
        velocity = np.diff(positions) / intervals
        if np.max(np.abs(velocity)) > max_velocity_deg_s * 1.03:
            errors.append("Velocity limit exceeded.")
        if len(velocity) > 1:
            accel_intervals = (intervals[:-1] + intervals[1:]) / 2
            acceleration = np.diff(velocity) / accel_intervals
            if np.max(np.abs(acceleration)) > max_acceleration_deg_s2 * 1.08:
                errors.append("Acceleration limit exceeded.")
    return {
        "valid": not errors,
        "errors": errors,
        "sample_interval_s": float(np.min(intervals)) if len(intervals) else 0,
    }
