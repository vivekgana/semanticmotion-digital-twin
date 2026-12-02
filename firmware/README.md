# ESP32-S3 single-joint bench firmware

This firmware is the first local Layer 3 hardware adapter. It is not built into,
called by, or exposed through the Hugging Face Space.

## Hardware target

- FEETECH STS3215-C018, 12 V serial-bus servo, initially ID 1.
- DFRobot DRI0057 ST/SC serial bus driver board, used as the UART-to-servo-bus interface.
- ESP32-S3 DevKitC-1.
- Separate 12 V actuator supply, DC-rated emergency-stop power disconnect, and keyed enable input.

The selected servo uses half-duplex serial communications. Confirm that the exact
driver-board revision bridges the ESP32 UART to the servo bus as expected before
connecting the motor. Confirm the board's UART pin names, voltage levels, servo
connector pinout, and common-ground requirements against its own schematic.

## Build

Install PlatformIO Core and run:

```bash
pio run -e safe-default
```

The default build compiles out ARM and MOVE. To compile the bench-only motion
branch (compilation is not permission to connect or move hardware):

```bash
pio run -e bench-enabled-build
```

Never upload the bench-enabled build until the E-stop, keyed enable, wiring,
mechanical restraint, servo identity, and calibrated centre have been inspected.

## Command protocol over USB serial

115200 baud, newline-delimited ASCII commands:

- `STATUS`
- `ARM` — requires a healthy normally-closed E-stop feedback loop, keyed enable,
  successful servo ping and acceptable temperature
- `MOVE <degrees>` — bench travel hard-limited in firmware to +/-5 degrees
- `HEARTBEAT` — required every 3 seconds while armed
- `STOP`

The Python companion client is `semantic_motion.hardware.FirmwareClient`. It
requires `SEMANTICMOTION_HARDWARE_ENABLED=1`, explicit operator approval for
arming and each movement, and sends periodic heartbeats after arming.

## Critical safety boundary

- The E-stop must physically open the actuator DC power path through a DC-rated
  disconnect/contactor. The GPIO input is only a secondary diagnostic interlock.
- Use a normally-closed E-stop auxiliary loop to the ESP32 input and a separate
  keyed enable switch. Open circuit must read as unsafe.
- Keep the arm clamped to a bench, add a mechanical travel stop, guard the horn,
  and keep hands clear during any powered test.
- Use a fused actuator branch and correctly sized wire/connectors. Validate
  fuse coordination and current draw with the actual servo before multi-servo use.
- The servo's reported current field is not used as a calibrated current trip in
  this initial firmware. Do not treat software telemetry as a substitute for
  hardware current protection.
- The centre value, UART pins, baud rate, speed/acceleration raw units, temperature
  threshold and mechanical travel must be verified on the exact hardware.
- Power-up is torque-off. No auto-homing, continuous mode, free-drive mode, or
  multi-axis command is implemented.

The first physical test should be unloaded, with a low-voltage/current-limited
bench supply where compatible with the driver/servo operating range, and then a
small command within the +/-5 degree envelope. The C018 nominal operating range
is 9–12.6 V; never exceed it.
