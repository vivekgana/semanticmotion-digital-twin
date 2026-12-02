---
title: SemanticMotion Digital Twin
emoji: 🤖
colorFrom: blue
colorTo: indigo
sdk: gradio
app_file: app.py
python_version: "3.12.12"
sdk_version: "6.33.0"
short_description: Simulation-first robotics twin and real-hardware roadmap
---

# SemanticMotion Digital Twin

A simulation-first three-layer robotics demonstration and mixed robotics
inventory/resale workflow. The hosted Gradio Space remains simulation-only.
The repository also contains a separately gated local hardware prototype track
for a six-axis desktop arm, beginning with one FEETECH serial-bus joint.

## Application modules

- **Layer 1 — Semantic intent:** structured task and motion intent validation.
- **Layer 2 — Kinematic bridge:** bounded single-joint simulation trajectory and
  a new deterministic six-axis planning contract.
- **Layer 3 — Execution simulation:** existing simplified motor telemetry and
  fault-state reporting; separate local ESP32 bench firmware is opt-in and
  single-joint only.
- **Resale catalog:** structured intake for motion, controls, compute, sensors
  and manipulation components.
- **GatePay Merchant MCP:** local stdio policy proxy exposing read-only merchant
  order, refund and balance lookup tools.

## Preserve the simulation

The current Gradio app and run_simulation() pipeline remain intact. The app
does not import the local serial client, open hardware ports, or expose motion
commands. The existing hosted Space must continue to report
physical_hardware_connected: false.

## Real-hardware track

- Target: low-payload six-axis desktop robotic arm, USD 400–600 planning budget.
- First physical milestone: one STS3215-C018 joint, ESP32-S3 and DFRobot DRI0057
  serial-bus driver board, on a clamped and guarded bench.
- Embedded firmware defaults to safe-default, with physical actuation
  compiled out. The separate bench-enabled-build still requires a hardwired
  DC-rated E-stop and keyed enable.
- Six-axis planner uses per-joint calibrated limits and always marks the plan
  as requiring human approval. It does not execute six-axis trajectories.

See [the complete real-hardware plan](docs/REAL_HARDWARE_PLAN.md),
[firmware bring-up notes](firmware/README.md),
[hardware shopping cart and order instructions](docs/PROCUREMENT_CART.md), and
[GatePay MCP security notes](docs/GATEPAY_MCP.md).

## Runtime and existing Hugging Face Space

The Space retains its existing ZeroGPU hardware assignment. The digital twin
and resale catalog run deterministic CPU-side Python/NumPy operations. The
optional, user-triggered ZeroGPU diagnostic remains unchanged. Gradio
server-side rendering is disabled to use the direct Python server.

Space:
https://huggingface.co/spaces/vivekgana/semanticmotion-digital-twin

## Local simulation

~~~bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt "gradio==6.33.0"
python app.py
~~~

The local development fallback allows the app to start without the Hugging Face
spaces package. Gradio is pinned through Space metadata for hosted builds and
installed separately for local development; keep it out of requirements.txt.

## Local hardware development

Install PlatformIO and run pio run -d firmware -e safe-default. Install the
optional requirements-hardware.txt only on the local bench computer when
using the USB serial client. Never set SEMANTICMOTION_HARDWARE_ENABLED=1
on the hosted Space or a public server.

## GatePay

The local stdio proxy is in mcp/gatepay-proxy. It exposes read-only tools
only, filters out refunds_create, and requires GatePay credentials from
environment secret storage. It is not deployed with the public Space.

## Deployment

The existing GitHub Actions workflow deploys to the current Hugging Face Space
only after pull-request checks and main-branch smoke tests. It does not change
the Space hardware assignment, send physical actuator commands or upload local
serial-device configuration.
