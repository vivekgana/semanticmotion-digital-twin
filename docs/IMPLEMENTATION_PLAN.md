# Implementation plan

## Phase 0 — preserve the currently deployed simulation
- Keep the current Gradio app, simulation pipeline, resale catalog and existing
  Hugging Face ZeroGPU deployment.
- Keep physical_hardware_connected: false in the hosted application.
- Never expose the local serial client or embedded controller over the public
  Space.

## Phase 1 — repository hardware scaffolding (implemented in this branch)
- Add a versioned six-axis motion-plan contract and deterministic synchronized
  quintic planner with per-joint calibrated bounds.
- Add a disabled-by-default local USB-serial firmware client.
- Add ESP32-S3 / FEETECH STS firmware with torque-off startup, physical E-stop
  feedback, keyed enable, narrow +/-5-degree bench range and host watchdog.
- Add local read-only GatePay Merchant MCP policy proxy.
- Add unit tests; CI also builds safe and bench-enabled firmware profiles.

## Phase 2 — single-joint bench validation
- Verify DRI0057 revision, UART levels, servo IDs/baud and cable pinout.
- Build the independent DC E-stop circuit and keyed enable; test power cut
  without relying on MCU software.
- Clamp and guard the one-joint setup, calibrate mechanical centre and travel.
- Measure current, voltage, temperature, repeatability, backlash and stopping
  behavior. Keep initial travel within +/-5 degrees.
- Replace provisional firmware thresholds only with measured/tested values.

## Phase 3 — six-axis mechanical and electrical integration
- Build the low-payload 6-axis frame and characterize every joint.
- Define actual joint coordinate frames, limits, link masses, centre of gravity
  and workspace constraints.
- Size power distribution, fuses, wire, connectors and cooling from measured
  multi-axis peak current and duty cycle.

## Phase 4 — six-axis local execution
- Add a reviewed synchronized multi-axis embedded command protocol.
- Validate kinematics, collision/workspace constraints, watchdog and fault
  handling on a restrained arm.
- Require human approval for each new motion sequence.
- Do not connect an LLM or payment/MCP event directly to the actuator bus.

## Phase 5 — resale and commerce
- Keep resale identity, condition, modifications and test evidence human
  verified.
- Use GatePay Merchant MCP read-only tools for payment/order status and
  reconciliation.
- Evaluate customer payment creation and refunds only if supported by an
  explicit GatePay flow and separately approved security controls.

## Release gates
- No physical actuator control from the hosted Space.
- No E-stop implementation that depends on Python, the LLM, MCP or network.
- No safety certification claims based on simulation or prototype tests.
- No resale listing without verified identity, condition, test evidence and
  modification disclosure.
- No API tokens, supplier credentials or serial-port configuration committed
  to Git.
