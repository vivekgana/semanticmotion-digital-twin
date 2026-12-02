import os

# Set this before importing the ZeroGPU runtime package.
os.environ.setdefault("NUMBA_DISABLE_CUDA", "1")

try:
    # Hugging Face supplies this package for ZeroGPU Spaces. Import it before
    # Gradio or libraries that could initialize CUDA.
    import spaces
except ImportError:
    # Local development may run without the Hugging Face ZeroGPU runtime.
    class _LocalSpaces:
        @staticmethod
        def GPU(*, duration=60, **kwargs):
            def decorator(function):
                return function
            return decorator

    spaces = _LocalSpaces()

import json

import gradio as gr

from semantic_motion.pipeline import run_simulation
from semantic_motion.resale.catalog import example_record, validate_product_record
from semantic_motion.procurement.catalog import dropdown_choices, get_catalog_item
from semantic_motion.procurement.cart import (
    add_to_cart,
    cart_lines,
    cart_totals,
    prototype_cart,
    remove_from_cart,
    supplier_order_markdown,
)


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
        return f"Unexpected validation error: {type(exc).__name__}: {exc}", "{}"


def _cart_view(cart, budget):
    lines = cart_lines(cart)
    totals = cart_totals(cart, budget=budget)
    rows = [
        [
            line["name"],
            line["supplier"],
            line["quantity"],
            f"${line['unit_price']:.2f}",
            f"${line['subtotal']:.2f}",
            line["availability"],
        ]
        for line in lines
    ]
    budget_status = "within" if totals["within_budget"] else "over"
    summary = (
        f"**Hardware subtotal:** ${totals['subtotal']:.2f}  \n"
        f"**Bench materials reserve:** ${totals['materials_reserve']:.2f}  \n"
        f"**Projected before tax/shipping:** ${totals['projected_before_tax_shipping']:.2f}  \n"
        f"**Budget:** ${totals['budget']:.2f} — {budget_status} by "
        f"${abs(totals['remaining']):.2f}."
    )
    return rows, summary


def add_hardware(item_id, quantity, cart, budget):
    try:
        qty = int(quantity)
        if float(quantity) != qty:
            raise ValueError("Quantity must be a whole number.")
        updated = add_to_cart(cart, item_id, qty)
        rows, summary = _cart_view(updated, budget)
        return updated, rows, summary
    except (TypeError, ValueError) as exc:
        rows, summary = _cart_view(cart, budget)
        return cart, rows, f"{summary}\n\n**Cart update error:** {exc}"


def remove_hardware(item_id, cart, budget):
    try:
        updated = remove_from_cart(cart, item_id)
        rows, summary = _cart_view(updated, budget)
        return updated, rows, summary
    except (TypeError, ValueError) as exc:
        rows, summary = _cart_view(cart, budget)
        return cart, rows, f"{summary}\n\n**Cart update error:** {exc}"


def load_prototype_bom(budget):
    cart = prototype_cart()
    rows, summary = _cart_view(cart, budget)
    return cart, rows, summary


def clear_hardware_cart(budget):
    rows, summary = _cart_view([], budget)
    return [], rows, summary


def prepare_supplier_orders(cart, budget):
    try:
        return supplier_order_markdown(cart, budget=budget)
    except (TypeError, ValueError) as exc:
        return f"Could not prepare supplier order pack: {exc}"


@spaces.GPU(duration=5)
def zerogpu_runtime_check():
    """Short, user-triggered ZeroGPU worker check; never runs during app startup."""
    return (
        "ZeroGPU worker check completed. The digital twin remains simulation-only; "
        "no physical robot or actuator was controlled."
    )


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
    with gr.Tab("Hardware shopping cart"):
        gr.Markdown(
            "## Single-joint prototype order\n"
            "The starter cart contains the first-joint BOM. Edit quantities or add/remove items. "
            "Prices are observed supplier listings and may change. The $40 bench-materials reserve "
            "covers wiring, fuses and a simple guarded bracket; it is not a priced supplier line. "
            "Taxes and shipping are calculated by retailers at checkout."
        )
        budget = gr.Number(label="Purchase budget (USD)", value=600, precision=2)
        hardware_cart = gr.State(value=prototype_cart())
        cart_table = gr.Dataframe(
            headers=["Item", "Supplier", "Qty", "Unit price", "Line total", "Availability"],
            datatype=["str", "str", "number", "str", "str", "str"],
            value=_cart_view(prototype_cart(), 600)[0],
            interactive=False,
            label="Current cart",
        )
        cart_summary = gr.Markdown(value=_cart_view(prototype_cart(), 600)[1])
        with gr.Row():
            hardware_item = gr.Dropdown(
                label="Add hardware",
                choices=dropdown_choices(),
                value="sts3215",
            )
            hardware_qty = gr.Number(label="Quantity", value=1, precision=0)
            add_hardware_button = gr.Button("Add to cart", variant="primary")
        add_hardware_button.click(
            add_hardware,
            inputs=[hardware_item, hardware_qty, hardware_cart, budget],
            outputs=[hardware_cart, cart_table, cart_summary],
        )
        with gr.Row():
            remove_item = gr.Dropdown(
                label="Remove item",
                choices=[(get_catalog_item(item_id)["name"], item_id)
                         for _, item_id in dropdown_choices()],
                value="dc_contactor",
            )
            remove_button = gr.Button("Remove selected item")
            load_bom_button = gr.Button("Reload single-joint BOM")
            clear_cart_button = gr.Button("Clear cart")
        remove_button.click(
            remove_hardware,
            inputs=[remove_item, hardware_cart, budget],
            outputs=[hardware_cart, cart_table, cart_summary],
        )
        load_bom_button.click(
            load_prototype_bom,
            inputs=[budget],
            outputs=[hardware_cart, cart_table, cart_summary],
        )
        clear_cart_button.click(
            clear_hardware_cart,
            inputs=[budget],
            outputs=[hardware_cart, cart_table, cart_summary],
        )
        budget.change(
            lambda cart, limit: _cart_view(cart, limit),
            inputs=[hardware_cart, budget],
            outputs=[cart_table, cart_summary],
        )
        prepare_order_button = gr.Button("Prepare supplier orders", variant="primary")
        supplier_order = gr.Markdown()
        prepare_order_button.click(
            prepare_supplier_orders,
            inputs=[hardware_cart, budget],
            outputs=[supplier_order],
        )
        gr.Markdown(
            "**Checkout boundary:** this prepares a supplier-by-supplier order pack and opens "
            "no payment flow. You must review each item, select shipping, verify stock and submit "
            "payment on the retailer's own site. GatePay Merchant MCP is not a customer checkout "
            "processor and does not create these retail orders. No purchase has been submitted."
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
        gr.Markdown(
            "**ZeroGPU host check:** This optional button requests a short-lived ZeroGPU "
            "worker allocation. It is not run automatically and does not perform model inference."
        )
        gpu_check = gr.Button("Run 5-second ZeroGPU runtime check")
        gpu_check_result = gr.Markdown()
        gpu_check.click(
            fn=zerogpu_runtime_check,
            inputs=[],
            outputs=[gpu_check_result],
        )


if __name__ == "__main__":
    # Avoid Gradio 6's Node.js SSR proxy; the app uses a direct Python server.
    demo.launch(
        server_name="0.0.0.0",
        server_port=int(os.environ.get("PORT", "7860")),
        ssr_mode=False,
        show_error=True,
    )
