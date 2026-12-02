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

A simulation-only three-layer robotics demonstration and mixed robotics inventory resale workflow.

## Application modules
- **Layer 1 — Semantic intent:** structured task and motion intent validation.
- **Layer 2 — Kinematic bridge:** bounded trajectory generation and constraint checks.
- **Layer 3 — Execution simulation:** simplified motor telemetry and fault-state reporting.
- **Resale catalog:** structured intake for motion, controls, compute, sensors and manipulation components, initially targeting the USA.

## Runtime
This Space uses the existing Hugging Face ZeroGPU hardware assignment. The current digital twin and resale catalog run deterministic CPU-side Python/NumPy operations. An optional, user-triggered ZeroGPU diagnostic handler is registered with Gradio so the ZeroGPU runtime can detect a supported GPU callback at startup. It is not invoked automatically.

Gradio server-side rendering is disabled to avoid the Node.js SSR proxy. The app starts directly on the Python server.

## Safety boundary
This is a demonstration and simulation environment. It is not a real-time motor controller, safety PLC, functional-safety implementation, or certification evidence. Do not connect it directly to machinery.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt "gradio==6.33.0"
python app.py
```

The local development fallback allows the app to start without the Hugging Face `spaces` package. Gradio is pinned through Space metadata for hosted builds and installed separately for local development; keep it out of `requirements.txt` to avoid conflicting with the Gradio SDK runtime. The real ZeroGPU handler is activated by the platform-provided package in the Space runtime.

## Deployment
GitHub Actions runs compilation, unit tests and Gradio startup checks before uploading to the existing Space. It then waits for the Hugging Face runtime to reach RUNNING, retrieves startup logs on failure, and validates the live Gradio configuration endpoint.

Space:
https://huggingface.co/spaces/vivekgana/semanticmotion-digital-twin
