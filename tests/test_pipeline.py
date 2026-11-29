from semantic_motion.pipeline import run_simulation

def test_simulation_returns_all_layers():
    result = run_simulation("move joint", 30, 60, 120, 5)
    assert "Layer 1" in result["summary"]
    assert "trajectory" in result["trajectory_json"]
    assert "SIMULATED" in result["motor_json"]
