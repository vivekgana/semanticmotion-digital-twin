# SemanticMotion real-hardware implementation plan

**Decision baseline:** six-degree-of-freedom desktop robotic arm plus a separate gripper actuator; USD 400–600 total project budget; GatePay Merchant MCP; build and validate one joint before expanding to the full arm.

## 1. System objective and boundaries

Build a lightweight, open-source, six-degree-of-freedom desktop manipulator in the SO-101 class. The six articulated joints are base, shoulder, elbow, wrist pitch, wrist roll, and wrist yaw. Treat the gripper as a separate seventh actuator channel. The first milestone is one unloaded STS3215 joint, not a complete arm. This is a small-payload educational platform, not an industrial arm or a 1 kg payload guarantee.

Preserve the existing Gradio simulation exactly as the default user experience. The hardware backend is a separate, opt-in package. The live Hugging Face Space remains a digital twin and must never receive serial-port access or physical actuator credentials.

The three layers are:

1. Layer 1 — Semantic intent and policy. Convert a human task into a typed motion proposal. Attach source, request ID, constraints, and a human approval record. It proposes; it does not directly send motor packets.
2. Layer 2 — Deterministic motion bridge. Check joint identity, calibrated zero, position envelope, velocity, acceleration, workspace, and trajectory validity. Reject on missing or stale calibration, interlock failure, invalid telemetry, or limit violation.
3. Layer 3 — Local embedded execution. A local host adapter communicates over USB serial with an ESP32 controller and FEETECH STS bus. The MCU applies its own hard caps and reads the E-stop and arm-key interlocks. An independent contactor interrupts actuator power.

GatePay is a separate commerce plane. Payment verification, balance lookup, and refund inquiry cannot alter motion plans or actuator enable state.

## 2. Bill of materials

Prices are planning estimates in USD, not a locked quote. Recheck stock, shipping, tax, the exact servo suffix, and controller-board revision before ordering.

| Item | Phase 1 quantity | Six-axis quantity | Planning unit cost | Notes |
|---|---:|---:|---:|---|
| FEETECH STS3215-C018 12 V bus servo | 1 | 7 + 1 spare | 25–32 | 12 V C018 only; model listing and voltage must match |
| Waveshare Bus Servo Driver HAT (A), ESP32 | 1 | 1 | 19 | Verify current rating and exact board revision |
| Regulated 12 V supply | 1 × 5 A | 1 × 25–30 A | 15–25 / 40–60 | One-joint supply first; seven-actuator supply later |
| 3D-printed arm pieces and filament | 1 joint bracket | 1 full set | 10–20 / 25–40 | Self-print; use a rigid base and clamps |
| Bearings, horns, M3 fasteners, spacers | 1 set | 1 set | 10–15 / 20–35 | Match the chosen arm CAD and servo spline |
| E-stop, DC-rated contactor, arm-enable key | 1 set | 1 set | 25–40 | E-stop must cut actuator power independently |
| Main fuse, branch fuses, holder, wiring, XT60/connectors | 1 set | 1 set | 15–25 / 25–40 | Size after connector and measured-current review |
| Cable management, enclosure, strain relief, base clamp | — | 1 set | — / 20–35 | Required before multi-axis use |
| Shipping/tax/contingency | — | — | — / 35–60 | Varies by supplier |

**Expected staged spend:** approximately USD 120–175 for the single-joint bench fixture; approximately USD 410–585 for the six-DOF build with a separate gripper actuator, one spare servo, power distribution, safety hardware, printed structure, wiring, and contingency. If the selected 12 V C018 servo price is above USD 32, reduce optional accessories rather than removing the E-stop or current protection.

### Power sizing

The ST-3215-C018 specification lists 10 kg·cm rated torque, 30 kg·cm peak stall torque, and 2.7 A stall current at 12 V. Seven simultaneous actuator stalls (six joints plus gripper) are approximately 18.9 A (about 227 W at 12 V), before controller and wiring margin. A 12 V, 25–30 A regulated supply is a starting design target, not permission to hold seven actuators at stall. The 5 A supply is for the single-joint test only.

Measure inrush and loaded current. Confirm the controller board's input connector, traces, fuse, and bus output are rated for the actual aggregate current. Use a fused power distribution arrangement if the board's power path is not rated for the full arm. Never route a 19 A-class bus through an unrated barrel jack, breadboard, dupont lead, or thin USB cable. Use a DC-rated contactor and conductors selected for measured current, run length, temperature, and local electrical practice.

### Actuator limitations

The C018 peak stall torque is not a continuous operating torque. The manufacturer's model page lists a 10 kg·cm rated torque and warns that stall torque is a short-duration comparison limit. Start with an unloaded horn, short duty cycle, and a light printed structure. Do not infer payload from stall torque alone; calculate each joint's torque from link length, mass, acceleration, and worst-case posture. A gripper is an auxiliary seventh actuator, not one of the six kinematic degrees of freedom.

## 3. Wiring and topology

- Host computer USB -> ESP32 controller's USB/UART link.
- ESP32 UART -> compatible half-duplex TTL bus interface -> servo ID 1.
- 12 V PSU -> main fuse -> latching, normally-closed E-stop contactor -> fused servo bus/controller power.
- E-stop NC loop -> MCU input as a secondary monitor. The physical contactor is the primary actuator-power cut.
- Separate maintained arm-enable key -> MCU input. Open circuit or lost wire means disabled.
- Common reference ground between controller and bus adapter as required by the board schematic.
- Clamp the base; guard the swept envelope; keep hands clear.

The controller/adapter must handle the ST/STS half-duplex TTL bus. Verify board revision, UART pins, direction control, bus voltage, and connector current rating against the actual schematic. Power down before changing servo connectors or assigning IDs. Configure each servo ID one at a time to avoid changing multiple servos that share a duplicate ID.

## 4. Embedded firmware

The firmware scaffold is in hardware/firmware/semanticmotion_esp32. It uses FEETECH's FTServo Arduino library and SMS_STS driver. The serial protocol is JSON-lines at 115200 baud between host and MCU; the servo bus uses the model-verified baud rate (1 Mbps is a common STS setting and must be ping-verified).

Firmware behavior:
- Torque disabled on boot.
- Read-only status response includes E-stop, arm key, servo presence, position, and raw feedback registers.
- Only servo ID 1 is accepted.
- Move target restricted to +/-10 degrees around a mechanically calibrated center.
- Fixed conservative FEETECH speed/acceleration register values.
- Local operator approval marker, E-stop loop, and physical arm key are all required.
- If either interlock opens, the firmware commands torque off; the hardwired contactor still removes motor power independently.

The source GPIO defaults are placeholders. Map them to the exact controller board before flashing. Voltage/current telemetry are raw feedback fields until their scaling is verified for the chosen firmware and servo suffix. Calibrate center with the horn mechanically removed or unloaded, confirm rotation direction, and maintain a written calibration record.

## 5. Three-layer software and hardware abstraction

### Layer 1 — intent
Use the existing MotionIntent as the typed semantic envelope. Add operator approval ID, source, request ID, and a bounded joint target at the hardware gateway. No LLM-generated JSON is trusted without schema validation.

### Layer 2 — trajectory and constraints
Reuse the existing quintic trajectory and validation as an initial deterministic single-joint profile. Add per-joint configuration, calibrated offsets, direction, soft limits, velocity/acceleration/jerk bounds, and workspace checks before multi-axis inverse kinematics. Layer 2 must fail closed on missing calibration or stale state.

### Layer 3 — adapter and local controller
The new hardware package provides a DisabledHardwareAdapter by default and a JSON-lines serial adapter for a trusted local host. The ESP32/STS controller performs local servo control and telemetry. The existing simulation's simulate_motor remains untouched. A future six-axis controller must use a synchronized trajectory and all-joint interlock check, not sequentially issue unsynchronized joint goals.

The existing public MCP server exposes simulation preview and read-only hardware status only. It deliberately has no actuator motion tool. Physical execution is available only from the trusted local host, behind explicit configuration, local operator approval, and independent hardware interlocks.

## 6. GatePay Merchant MCP

Run GatePay Merchant MCP as a separate MCP server process with merchant credentials injected by the local MCP host secret store. The upstream project documents payment_get, refunds_get, balances_get, and refunds_create. Its published README does not document a payment creation/checkout tool.

Initial allowlist: payment_get, refunds_get, balances_get. Block refunds_create for general-purpose agents because it moves money. Use host-level tool allowlisting or a policy gateway; if per-tool allowlisting is unavailable, do not attach the GatePay server to that agent. Use a restricted merchant key with minimum permissions and verify those permissions with GatePay.

Payment status may reconcile an order, reservation, or resale record. It must never enable or move the robot. No payment secret is needed by the robot controller or Hugging Face Space.

## 7. Security model

- Keep the SemanticMotion MCP server on local stdio. For remote access, require authenticated MCP authorization, TLS, role checks, audit logging, and network segmentation.
- Do not host physical MCP tools on the public Space.
- Keep HF_TOKEN, GatePay client ID, secret key, restricted key, and local serial config out of Git and CI logs.
- Default hardware disabled; local-only feature flag; no automatic reconnect-and-move.
- No move tool in MCP; any future motion tool requires a formal threat model and explicit user/operator approval.
- Hardwired E-stop and arm-enable switch; independent power contactor; fusing; mechanical stops; guarding; watchdog; torque/current/temperature monitoring.
- Treat servo position, load, voltage, current, and temperature as untrusted telemetry until calibrated and checked against independent limits.

## 8. Test plan and release gates

1. Simulation regression: existing test suite unchanged and green; confirm Gradio UI and output JSON still work.
2. Hardware-disabled tests: adapter reports disconnected; no serial I/O or motor command.
3. Planner tests: valid small target accepted; out-of-range, invalid trajectory, and malformed input rejected.
4. Protocol tests: mock serial responses; missing response, malformed JSON, duplicate/incorrect ID, servo-not-present, E-stop open, arm-key open, and absent operator approval all fail closed.
5. Firmware static/build check: compile with pinned board and libraries after confirming actual GPIO mapping; bench test ping/status before move.
6. Single-joint test: unloaded fixture, current-limited 12 V/5 A supply, horn removed, tiny +/-1 degree movement, measure actual position/current/temperature, verify E-stop removes servo power.
7. Mechanical fixture: attach a short link only after first joint test; use a guard, hard stop, and low duty cycle.
8. Six-axis acceptance: unique ID audit, harness continuity, supply load test, per-joint limit calibration, current/thermal logs, stop test, and synchronized multi-axis simulation before enabling any multi-axis physical path.

No six-axis physical execution until the six-axis-plus-gripper acceptance record is signed off. No safety certification or payload claims from simulation.

## 9. Deployment

- Keep the existing Hugging Face ZeroGPU Space, app.py, and Gradio simulation as-is.
- New hardware dependencies are separate files and are installed only on the trusted local controller host.
- GitHub Actions PR checks compile Python and run simulation plus hardware-mock tests. The current deploy workflow only deploys pushes to main; a pull request does not update the Space.
- Do not upload hardware requirements, GatePay secrets, serial ports, or embedded actuator-control endpoints to the Space.
- After review and merge, the existing deployment workflow can continue deploying the unchanged Gradio simulation UI.

## 10. Implementation phases

**Phase A — single joint:** order one 12 V C018, ESP32 bus-servo controller, 12 V/5 A supply, fuse, E-stop/contactor, arm-key input, bracket, and wiring. Validate telemetry and +/-1 degree unloaded movement.

**Phase B — local adapter:** run the Python serial adapter behind the hardware feature flag. Verify fault injection, lost serial cable, MCU reset, E-stop, and arm-key interlock.

**Phase C — six-axis mechanical assembly:** add six more servos after the first-joint prototype (seven active actuators total), plus one spare, printed links, base clamp, harness, cable relief, larger regulated supply, branch protection, and enclosure.

**Phase D — synchronized planning:** add the six-DOF model with a separately controlled gripper channel, calibrated offsets, joint-space planner, collision-aware workspace checking, and all-joint stop logic in simulation first.

**Phase E — commerce:** configure GatePay Merchant MCP locally with read-only tool allowlist and validate payment/refund status reconciliation without connecting it to robot actuation.
