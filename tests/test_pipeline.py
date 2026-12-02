from semantic_motion.pipeline import run_simulation


def test_simulation_returns_all_layers():
    result = run_simulation("move joint", 30, 60, 120, 5)
    assert "Layer 1" in result["summary"]
    assert "trajectory" in result["trajectory_json"]
    assert "SIMULATED" in result["motor_json"]


def test_default_ui_simulation_is_valid():
    result = run_simulation(
        "Move the simulated joint to 35 degrees and hold compliantly",
        35,
        45,
        90,
        4.0,
    )
    assert "Simulation completed" in result["summary"]
