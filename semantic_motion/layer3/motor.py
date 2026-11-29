def simulate_motor(target_angle_deg, torque_limit_nm):
    # Educational placeholder model only; not a calibrated electromechanical model.
    estimated_torque_nm = min(abs(target_angle_deg) * 0.025, torque_limit_nm)
    fault = abs(target_angle_deg) > 170 or torque_limit_nm <= 0
    return {
        "state": "FAULT_SIMULATED" if fault else "SIMULATED_HOLD",
        "target_angle_deg": float(target_angle_deg),
        "estimated_torque_nm": round(estimated_torque_nm, 3),
        "configured_torque_limit_nm": float(torque_limit_nm),
        "over_torque": estimated_torque_nm >= torque_limit_nm,
        "physical_hardware_connected": False,
        "model_status": "uncalibrated demonstration placeholder",
    }
