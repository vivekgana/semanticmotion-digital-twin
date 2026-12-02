"""Local stdio MCP server.

Only preview and status tools are exposed. There is intentionally no actuator
motion tool and this server must not be hosted as an unauthenticated public API.
"""

import json

from mcp.server.fastmcp import FastMCP

from semantic_motion.hardware.adapter import build_hardware_adapter
from semantic_motion.pipeline import run_simulation

mcp = FastMCP("SemanticMotion")


@mcp.tool()
def preview_joint_motion(
    task: str,
    target_angle_deg: float = 5.0,
    max_velocity_deg_s: float = 5.0,
    max_acceleration_deg_s2: float = 10.0,
    torque_limit_nm: float = 1.0,
) -> str:
    """Preview the existing deterministic simulation; never moves physical hardware."""
    result = run_simulation(
        task,
        target_angle_deg,
        max_velocity_deg_s,
        max_acceleration_deg_s2,
        torque_limit_nm,
    )
    return json.dumps(
        {
            "summary": result["summary"],
            "trajectory": json.loads(result["trajectory_json"]),
            "motor_simulation": json.loads(result["motor_json"]),
            "physical_hardware_commanded": False,
        },
        indent=2,
    )


@mcp.tool()
def get_hardware_status() -> str:
    """Read local hardware state. It cannot arm or move a robot."""
    adapter = build_hardware_adapter()
    try:
        status = adapter.get_status()
        return status.model_dump_json(indent=2)
    finally:
        close = getattr(adapter, "close", None)
        if callable(close):
            close()


def main() -> None:
    # STDIO is local-process transport. Use an authenticated MCP gateway for remote use.
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
