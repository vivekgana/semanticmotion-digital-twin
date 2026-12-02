---
title: SemanticMotion Digital Twin
emoji: 🤖
colorFrom: blue
colorTo: indigo
sdk: gradio
app_file: app.py
python_version: "3.12.12"
sdk_version: "6.33.0"
short_description: Three-layer robotics twin and resale tools
---

# SemanticMotion Digital Twin

A three-layer robotics digital twin with a separate, opt-in local hardware prototype path and a mixed robotics inventory resale workflow.

## Application modules
- **Layer 1 — Semantic intent:** structured task and motion intent validation.
- **Layer 2 — Kinematic bridge:** bounded trajectory generation and constraint checks.
- **Layer 3 — Execution simulation:** simplified motor telemetry and fault-state reporting.
- **Local hardware bridge:** disabled-by-default ESP32/FEETECH serial adapter for a guarded single-joint bench test. It is not connected to the public Space.
- **Resale catalog:** structured intake for motion, controls, compute, sensors and manipulation components, initially targeting the USA.

## Runtime
The existing Hugging Face Space continues to run the deterministic CPU-side digital twin and resale catalog under its existing ZeroGPU assignment. The optional ZeroGPU diagnostic handler is user-triggered. No physical serial port, motor command, or GatePay credential is connected to the Space.

Gradio server-side rendering is disabled to avoid the Node.js SSR proxy. The app starts directly on the Python server.

## Safety boundary
The simulation is not a real-time motor controller, safety PLC, functional-safety implementation, or certification evidence. The physical adapter is disabled by default. The local prototype requires explicit configuration, operator approval, firmware interlocks, and a hardwired E-stop that independently cuts actuator power. Do not connect the public Space or an unauthenticated MCP endpoint to physical actuators.

## Run the existing simulation locally
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt "gradio==6.33.0"
python app.py

## Local hardware dependencies
Install hardware-requirements.txt only on the trusted host computer attached to the ESP32 controller. For local MCP tools, install mcp-server-requirements.txt. See hardware/README.md and mcp/README.md.

## Implementation plan
See docs/REAL_HARDWARE_IMPLEMENTATION_PLAN.md for the staged six-axis BOM, power sizing, wiring, embedded firmware, software layers, GatePay MCP security, tests, and release gates.

## Deployment
GitHub Actions runs compilation, unit tests and Gradio startup checks before uploading to the existing Space. Pull requests run checks only; the Space is not updated until a push to main.

Space:
https://huggingface.co/spaces/vivekgana/semanticmotion-digital-twin
