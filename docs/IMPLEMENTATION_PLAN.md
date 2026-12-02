# Implementation plan

## Phase 0 — protect the existing Space
- Identify the exact Space repository ID and current SDK.
- Review current README metadata, entrypoint, secrets, storage mounts and current app behavior.
- Create a backup branch or local clone before changes.
- Do not overwrite an existing production app without reviewing its files.

## Phase 1 — working vertical slice
- Deploy this starter to a development branch or approved Space.
- Confirm Docker build and Gradio health.
- Run a single simulated joint command through all three layers.
- Capture logs and JSON output.

## Phase 2 — Layer 1 semantic planning
- Define versioned JSON schemas for robot state, task intent and action result.
- Add model adapters behind a common interface.
- Add model provenance, confidence, timeout and fallback handling.
- Keep generated actions as proposals requiring validation/approval.

## Phase 3 — Layer 2 deterministic bridge
- Add unit-aware kinematics, joint limits and workspace constraints.
- Add trajectory smoothing, velocity/acceleration/jerk bounds.
- Add adversarial and malformed-input tests.
- Separate simulation code from any future embedded implementation.

## Phase 4 — Layer 3 execution simulation
- Replace placeholder motor model with a documented electromechanical model.
- Model motor constants, gearbox ratio, inertia, friction, current and thermal behavior.
- Add encoder noise, packet loss, stall and over-temperature scenarios.
- Compare against measured bench data before claiming model accuracy.

## Phase 5 — resale intelligence
- Build verified product taxonomy and SKU catalog.
- Add photo/OCR intake and datasheet extraction.
- Add human-reviewed compatibility matching.
- Add landed-cost and realized-margin calculations.
- Generate listing drafts; require approval before publication.

## Release gates
- No physical actuator control from the Space.
- No safety certification claims based on simulation.
- No resale listing without verified identity, condition, test evidence and modification disclosure.
- No API tokens or supplier credentials committed to Git.

## Real-hardware workstream

The approved six-axis / USD 400–600 plan is maintained in [REAL_HARDWARE_IMPLEMENTATION_PLAN.md](REAL_HARDWARE_IMPLEMENTATION_PLAN.md). The first physical milestone is a single unloaded FEETECH STS3215-C018 joint. The existing simulation and public Gradio Space remain unchanged; the local physical adapter is an independent opt-in path. GatePay Merchant MCP is an isolated commerce sidecar and cannot authorize or actuate robot motion.
