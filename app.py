import json
import os

import gradio as gr

from semantic_motion.pipeline import run_simulation
from semantic_motion.resale.catalog import example_record, validate_product_record


def simulate(task, target_deg, max_velocity, max_acceleration, torque_limit):
    result = run_simulation(
        task=task,
        target_angle_deg=float(target_deg),
        max_velocity_deg_s=float(max_velocity),
        max_acceleration_deg_s2=float(max_acceleration),
        torque_limit_nm=float(torque_limit),
    )
    return result["summary"], result["trajectory_json"], result["motor_json"]


def validate_catalog(record_text):
    try:
        record = json.loads(record_text)
        validated = validate_product_record(record)
        return (
            "VALID RECORD — human inspection and test evidence are still required before listing.",
            validated.model_dump_json(indent=2),
        )
    except (ValueError, TypeError) as exc:
        return f"Validation error: {exc}", "{}"
    except Exception as exc:
        # Keep unexpected validation failures visible in the UI without crashing the app.
        return f"Unexpected validation error: {type(exc).__name__}: {exc}", "{}"


with gr.Blocks(title="SemanticMotion Digital Twin") as demo:
    gr.Markdown("# SemanticMotion Systems — Digital Twin & Resale Intelligence")
    gr.Markdown(
        "**Simulation-only prototype.** No real motor, robot, safety circuit or "
        "industrial network is controlled by this application."
    )
    with gr.Tab("Three-layer digital twin"):
        with gr.Row():
            task = gr.Textbox(
                label="Semantic task",
                value="Move the simulated joint to 35 degrees and hold compliantly",
            )
            target = gr.Number(label="Target angle (degrees)", value=35)
        with gr.Row():
            velocity = gr.Number(label="Maximum velocity (deg/s)", value=45)
            acceleration = gr.Number(label="Maximum acceleration (deg/s²)", value=90)
            torque = gr.Number(label="Simulated torque limit (Nm)", value=4.0)
        run = gr.Button("Run simulation", variant="primary")
        summary = gr.Markdown()
        with gr.Row():
            trajectory = gr.Code(label="Layer 2 — validated trajectory", language="json")
            motor = gr.Code(label="Layer 3 — simulated motor telemetry", language="json")
        run.click(
            simulate,
            [task, target, velocity, acceleration, torque],
            [summary, trajectory, motor],
        )
    with gr.Tab("Resale catalog intake"):
        gr.Markdown(
            "Capture sourced, modified and tested robotics components. Do not list an item "
            "until identity, condition, testing and modification history are verified."
        )
        record = gr.Code(
            label="Product record JSON",
            language="json",
            value=json.dumps(example_record(), indent=2),
        )
        validate = gr.Button("Validate product record")
        status = gr.Markdown()
        normalized = gr.Code(label="Normalized record", language="json")
        validate.click(validate_catalog, [record], [status, normalized])
    with gr.Tab("Architecture"):
        gr.Markdown(
            """
            - **Layer 1 — Semantic intent:** task request → typed command.
            - **Layer 2 — Deterministic bridge:** bounded trajectory → limit checks.
            - **Layer 3 — Execution simulation:** simplified actuator response → telemetry and fault flags.
            - **Resale intelligence:** product identity, specifications, condition, test evidence, modification history and unit economics.

            The simulated frequency labels are design targets, not achieved timing guarantees.
            """
        )


if __name__ == "__main__":
    # Disable Gradio's Node.js SSR proxy for a simpler, Python-only Space startup.
    # The app is a lightweight CPU simulation and does not need server-side rendering.
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", "7860")),
        ssr_mode=False,
        show_error=True,
    )
