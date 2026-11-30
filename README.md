---
title: SemanticMotion Digital Twin
emoji: 🤖
colorFrom: blue
colorTo: indigo
sdk: gradio
app_file: app.py
python_version: "3.11"
hardware: zero-a10g
short_description: Three-layer robotics twin and resale tools
---

# SemanticMotion Digital Twin

A simulation-only three-layer robotics demonstration and mixed robotics inventory resale workflow.

## Application modules
- **Layer 1 — Semantic intent:** structured task and motion intent validation.
- **Layer 2 — Kinematic bridge:** bounded trajectory generation and constraint checks.
- **Layer 3 — Execution simulation:** simplified motor telemetry and fault-state reporting.
- **Resale catalog:** structured intake for motion, controls, compute, sensors and manipulation components, initially targeting the USA.

## ZeroGPU status
This Space uses the Gradio SDK because Hugging Face ZeroGPU is only compatible with Gradio Spaces. The current starter app does not yet run GPU inference, so it will not consume ZeroGPU quota. GPU-backed model functions can be added later using the supported ZeroGPU integration.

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
GitHub Actions deploys this repository to the public Space at:
https://huggingface.co/spaces/vivekgana/semanticmotion-digital-twin

See `docs/HUGGINGFACE_DEPLOYMENT.md` and `docs/IMPLEMENTATION_PLAN.md`.
