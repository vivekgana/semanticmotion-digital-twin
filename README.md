---
title: SemanticMotion Digital Twin
emoji: 🤖
colorFrom: blue
colorTo: indigo
sdk: gradio
app_file: app.py
python_version: "3.11"
hardware: cpu-basic
short_description: Three-layer robotics twin and resale tools
---

# SemanticMotion Digital Twin

A simulation-only three-layer robotics demonstration and mixed robotics inventory resale workflow.

## Application modules
- **Layer 1 — Semantic intent:** structured task and motion intent validation.
- **Layer 2 — Kinematic bridge:** bounded trajectory generation and constraint checks.
- **Layer 3 — Execution simulation:** simplified motor telemetry and fault-state reporting.
- **Resale catalog:** structured intake for motion, controls, compute, sensors and manipulation components, initially targeting the USA.

## Runtime and hardware
This deployment uses Hugging Face **CPU Basic** hardware. The current application performs deterministic Python/NumPy simulation and catalog validation; it does not run GPU inference. Gradio's Node.js SSR proxy is disabled so startup uses the Python server directly.

CPU Basic Spaces may be paused after 48 hours of inactivity. The first request after a pause may take time while the Space starts.

## Safety boundary
This is a demonstration and simulation environment. It is not a real-time motor controller, safety PLC, functional-safety implementation, or certification evidence. Do not connect it directly to machinery.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python app.py
```

## Deployment
GitHub Actions runs compilation, unit tests and an application import check before deployment. It then waits for the Hugging Face runtime to reach RUNNING and validates the live Gradio configuration endpoint.

**CPU Basic Space:**  
https://huggingface.co/spaces/vivekgana/semanticmotion-digital-twin-cpu

The original Space at https://huggingface.co/spaces/vivekgana/semanticmotion-digital-twin is preserved separately because Hugging Face rejected a CPU Basic downgrade on that existing Space.
