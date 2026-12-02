# SemanticMotion real-hardware plan

**Approved direction:** six-axis desktop robotic arm; USD 400–600 target budget;
single-joint physical prototype first; GatePay Merchant MCP for commerce status
and reconciliation; preserve the current simulation as the default.

## 1. Current repository boundary

The running Gradio Space remains the simulation and resale-catalog interface.
Its existing pipeline (Layer 1 intent → Layer 2 single-joint trajectory →
Layer 3 simulated motor) is unchanged. The Space must continue to report
physical_hardware_connected: false; it must not import the optional serial
client or expose motor commands.

New local modules provide:
- a deterministic six-axis planning contract;
- a local USB-serial client for the first ESP32 bench firmware;
- ESP32-S3 firmware that defaults to a safe build with motion compiled out;
- a local GatePay Merchant MCP read-only policy proxy.

No cloud model, public Space, payment status, MCP result, or resale-catalog
record is an actuator safety signal.

## 2. Hardware selection and BOM

### Prototype actuator

Use one FEETECH STS3215-C018 12 V serial-bus servo for the first bench joint.
The manufacturer specification lists 9–12.6 V input, 30 kg·cm peak stall
torque, 10 kg·cm rated torque, 2.7 A stall current, 55 g mass, 12-bit position
feedback and half-duplex TTL serial. The 30 kg·cm value is a brief stall rating,
not a continuous design load. Design around the rated value and a measured
safety margin.

Useful references:
- Manufacturer model/specification: https://ftservo.github.io/ftservo-wiki/en/products/models/st-3215-c018/main/
- Example US listing: https://openelab.com/products/feetech-sts3215-c018-servo-12v

### Six-axis target BOM

| Item | Prototype qty | Six-axis qty | Planning cost (USD) | Notes |
|---|---:|---:|---:|---|
| DFRobot ST3215 12 V serial-bus servo (1:345) | 1 | 6 | $19.90 each; $119.40 for six | Same 12 V / 1:345 family; confirm mounting and protocol with the DRI0057 board |
| DFRobot DRI0057 serial bus driver | 1 | 1 | $5–10 | ST/SC bus, UART/USB, 9–12.6 V input; one bus controller serves all six |
| ESP32-S3 DevKit | 1 | 1 | $16–25 | Local embedded supervisor; do not power servos from the MCU |
| Regulated 12 V supply | 12 V / 5 A for isolated one-servo bench supply | 12 V / 20 A / 240 W for six-axis target | $30–60 | Six servo stall currents total 16.2 A (6 × 2.7 A); verify measured peaks and PSU thermal derating before full-arm testing |
| 6-axis frame, links and tool bracket | 1 axis bracket | 1 set | $100–160 | Lightweight 3D-printed or thin-metal desktop arm; add bearings/support at loaded pivots |
| Servo horns, joint bearings, spacers and M3 fasteners | 1 joint set | 6 joint sets | $30–45 | Use metal output horns and positive fasteners; print structural links, not the servo spline |
| DC-rated E-stop/disconnect, contactor/relay, fuse block and branch protection | 1 bench circuit | 1 arm circuit | $40–65 | Main power must be interrupted independently of firmware; final ratings are an electrical design task |
| Bus cables, connectors, ferrules, strain relief and enclosure | 1 set | 1 set | $15–25 | Use keyed connectors and label polarity; avoid loose Dupont leads for servo power |
| Bench clamp, mechanical stops and guard | 1 set | 1 set | $20–30 | Required for initial movement testing |
| **Planning subtotal** |  |  | **about $385–495** | Six-servo hardware estimate before tax/shipping; depends on frame fabrication and safety parts. Add a contingency before purchase. |

Price notes: the current prototype cart is based on DFRobot's ST3215 at $19.90,
DRI0057 at $5, Geekworm ESP32-S3 at $16, and AutomationDirect PSA-12-75 at $26
for one servo. The six-axis power upgrade uses the $60 AutomationDirect
PSA-12-240 12 V/20 A supply. Frame, mounts, wiring and safety allowances are
planning estimates, not vendor quotations. For the one-joint bill and supplier
links see [PROCUREMENT_CART.md](PROCUREMENT_CART.md).

References:
- DFRobot DRI0057: https://www.dfrobot.com/product-3002.html
- ESP32-S3 reference listing: https://openelab.io/products/esp32-s3-wroom-1-2-4ghz-wi-fi-development-board-240mhz-dual-core
- 12 V / 20 A supply example: https://www.automationdirect.com/adc/shopping/catalog/power_products_%28electrical%29/dc_power_supplies/din_rail_mount/psa-12-240

**Mechanical performance limit:** the C018 rated torque is modest for a
six-axis shoulder joint. Treat the first arm as a small, low-inertia desktop
manipulator with no payload until torque, heating, deflection, backlash and
duty cycle are measured. Do not use stall torque to calculate payload capacity.
If measured joint torque is insufficient, upgrade the loaded joints rather than
raising current or torque limits in software.

## 3. Wiring concept

~~~text
AC mains
  └── enclosed 12 V / 20 A PSU
        └── DC main fuse
              └── DC-rated E-STOP power disconnect / contactor (NC healthy path)
                    └── fused 12 V servo distribution
                          └── DRI0057 servo-driver power input
                                └── STS3215 bus: V+ / GND / DATA daisy-chain (J1...J6)

ESP32-S3 USB ───────── local host command / heartbeat / telemetry
ESP32-S3 UART1 TX/RX ─ DRI0057 host UART (verify exact board pinout)
ESP32-S3 GND ───────── logic-side common GND (per DFRobot schematic)
E-STOP auxiliary NC ── ESP32 E-stop feedback GPIO (secondary interlock only)
Keyed enable contact ─ ESP32 ARM GPIO
~~~

Important details:
1. Verify the exact DRI0057 board revision and its UART pinout/voltage levels.
   The board must handle the servo's half-duplex bus direction. Do not wire the
   ESP32 directly to the servo DATA line unless the appropriate transceiver is
   present.
2. Use 12 V only on the servo-power input. Never connect 12 V to ESP32 5 V or
   3.3 V pins. Power the ESP32 from USB or its supported regulated input.
3. Join grounds only as specified by the driver-board schematic. Use a short,
   appropriately sized power return and strain-relieved bus cables.
4. The emergency stop must physically remove servo-bus power through a
   correctly DC-rated disconnect/contactor. The GPIO is only diagnostic; a
   software fault must not be able to defeat the E-stop.
5. Fit main and branch protection close to the supply/distribution source.
   Final fuse values, contact ratings and wire gauges must be selected from
   measured peak current, inrush, cable length, insulation rating and applicable
   electrical code—not copied blindly from this planning estimate.

## 4. Embedded firmware

Firmware source: firmware/src/main.cpp; PlatformIO configuration:
firmware/platformio.ini.

The ESP32-S3 supervises one C018 servo using the FEETECH FTServo_Arduino
(SMS_STS) library. USB serial uses newline-delimited commands:
STATUS, ARM, MOVE <degrees>, HEARTBEAT, STOP.

Safety behavior:
- Boot with torque off.
- Default PlatformIO environment compiles physical ARM/MOVE out.
- The bench-enabled compile target is an explicit opt-in, not a production
  profile.
- ARM requires a healthy normally-closed E-stop feedback loop, keyed enable,
  servo ping and valid temperature feedback.
- MOVE is restricted in firmware to +/-5 degrees from a manually calibrated
  centre; speed/acceleration are deliberately low raw values for bench tuning.
- The firmware disarms on an interlock fault, feedback fault or 3-second
  heartbeat timeout.
- No automatic homing, wheel mode, six-axis execution or cloud network control.

The C018 speed/acceleration raw units, centre offset, UART wiring and
temperature threshold must be checked against the exact motor/board and then
validated on an unloaded guarded bench. The firmware does not yet interpret
servo current feedback as a calibrated trip threshold. Use independent
hardware protection.

Build locally:
~~~bash
cd firmware
pio run -e safe-default
pio run -e bench-enabled-build
~~~

Only the safe-default build is intended for an initial flash. Do not enable
physical movement until the wiring review and bench checklist are complete.

## 5. Three-layer hardware abstraction

| Layer | Responsibility | Contract | Physical boundary |
|---|---|---|---|
| L1 — semantic intent | Convert a user task into a typed, versioned proposed action; attach provenance and approval requirement | Existing MotionIntent; all hardware-facing requests require explicit approval | No motor/network access |
| L2 — deterministic planning | Validate six joint targets against per-joint calibrated position, velocity and acceleration limits; produce synchronized trajectory | JointLimit, ArmMotionPlan, plan_six_axis() | No I/O; deterministic and unit-tested |
| L3 — local execution | Local USB serial to ESP32 firmware; embedded loop checks E-stop, key, servo feedback and watchdog; bus board drives the servo | FirmwareClient and firmware command protocol | Local bench only; no Hugging Face Space or public MCP route |

The existing simulation remains the first backend and the hosted default. The
new six-axis planner emits execution_mode=plan_only; it does not stream a
trajectory to hardware. The local firmware client is single-joint only in this
milestone. Six-axis synchronized execution must wait until each axis is
individually calibrated, the full arm kinematics and workspace have been
validated, and the power/thermal budget has been bench measured.

## 6. Secure GatePay Merchant MCP

The repository adds mcp/gatepay-proxy, a local stdio MCP proxy for the
upstream gatepay-merchant-mcp@1.0.0. It exposes only:
- payment_get
- refunds_get
- balances_get

It filters and rejects refunds_create and unknown tools. Credentials are
injected via environment secrets and are passed only to the upstream child.
The server does not bind a network port and is not deployed to Hugging Face.
CI tests the policy layer without calling live GatePay endpoints.

GatePay status is commerce metadata only. It cannot arm the controller, waive a
human approval, unlock motion, or alter an E-stop/firmware state. The upstream
Merchant MCP repository currently documents order/refund/balance lookup and
refund creation; it does not document a new customer payment/checkout tool.

## 7. Verification and acceptance gates

### Software / CI
- Preserve existing tests for the simulation, catalog and Gradio app.
- Test six-axis plan axis count, joint-limit violations, finite inputs,
  synchronized end points, velocity/acceleration bounds and approval flag.
- Test firmware client disabled-by-default behavior, explicit approval,
  +/-5-degree restriction and heartbeat operation with a fake serial transport.
- Test GatePay allowlist; prove refunds_create and unknown tools are denied.
- Compile both firmware profiles in CI; do not connect hardware during CI.

### Single-joint bench acceptance
1. Inspect BOM/ratings and verify the DRI0057 pinout and UART levels.
2. Clamp the servo and a small non-load-bearing test horn; guard pinch points.
3. Test E-stop continuity and verify it disconnects servo power independent of
   ESP32 software. Test key-switch and NC feedback loop.
4. Verify correct servo ID/baud, zero/centre mark and direction at torque-off.
5. Start with a conservative current-limited supply within the servo's 9–12.6 V
   input range; measure idle/move/peak current.
6. Flash safe-default first; verify ARM/MOVE are rejected.
7. Only after review, flash bench-enabled, arm with the key, issue +/-1 degree,
   verify direction/position/temperature/voltage feedback, then test +/-5 degrees.
8. Verify STOP, heartbeat loss, open E-stop loop, key removal, lost feedback and
   over-temperature each result in a safe disarm. Confirm hard E-stop physically
   cuts bus power.
9. Record measured current, temperature, response, backlash, repeatability and
   observed stopping behavior. Do not treat simulated values as measured data.

### Six-axis acceptance
- Calibrate one joint at a time, including hard stops and sign conventions.
- Add link masses, centres of gravity, joint loads, workspace and collision zones.
- Validate worst-case supply current and thermal behavior with concurrent motion.
- Add synchronized multi-joint command execution only after all six axes pass
  independent tests and the end-effector is guarded.
- Set realistic payload and duty-cycle limits from measured results, not stall
  torque alone.

## 8. Deployment model

- Hugging Face Space remains the simulation-only public demo, with existing
  ZeroGPU hardware assignment and current GitHub deployment workflow preserved.
- GitHub Actions performs Python tests, GatePay proxy policy tests and firmware
  compilation on pull requests.
- Merge to main continues the existing Space deployment; no hardware secrets
  or serial device paths are uploaded.
- GatePay MCP runs as a local stdio process on an authorized operator machine.
- ESP32 firmware is built/flashed locally over USB. No firmware flashing,
  motor serial commands, or hardware secrets are part of HF deployment.

## 9. Milestones

1. **M0 — repository scaffolding:** six-axis planner, guarded local client,
   ESP32 firmware and read-only GatePay proxy (this change).
2. **M1 — one-joint bench:** assemble one axis, validate E-stop/key circuit,
   calibrate centre/travel and collect current/temperature/position data.
3. **M2 — mechanical arm:** procure/print the six-axis frame; validate each
   actuator under representative joint loads.
4. **M3 — six-axis planner validation:** configure per-axis limits, kinematics,
   workspace and synchronized test vectors; simulation stays regression-safe.
5. **M4 — controlled local integration:** only after M1–M3 pass, connect the
   local planner to a reviewed multi-axis embedded command protocol.
6. **M5 — commerce expansion:** separately evaluate payment initiation and
   refund approvals if a GatePay-supported checkout flow and business controls
   become necessary.
