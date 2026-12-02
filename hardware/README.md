# SemanticMotion hardware bring-up

The first physical target is one FEETECH STS3215-C018 12 V serial-bus servo on an ESP32 bus-servo controller. The six-axis build has six articulated joints plus a separate gripper actuator (seven active servo channels total), all on the same bus and software contract.

## Hardware topology

- Host PC: SemanticMotion local Python process and local stdio MCP client.
- Embedded controller: ESP32 board with a compatible ST/STS serial-bus interface.
- Actuator bus: one STS3215-C018 initially; seven addressable servos for the full six-DOF arm plus gripper after the bench gate.
- Safety: normally-closed E-stop loop wired to a DC-rated contactor that physically removes actuator power, plus a separate maintained arm-enable key switch.
- Communication: USB serial from the host to the ESP32. The cloud Gradio Space is not in this control path.

The code under firmware/ targets an ESP32 with FEETECH's FTServo Arduino library. GPIO values are example placeholders. Confirm the exact Waveshare board schematic, UART mapping, GPIO availability, and power path before compiling or flashing. Use the FTServo SMS_STS driver for STS-family servos; do not use an SCSCL driver for an STS3215.

## Single-joint wiring

1. Use the exact 12 V STS3215-C018 variant. Confirm the servo label and its voltage range before applying power.
2. Connect the servo's 3-wire bus connector to the ST/STS bus output on the compatible controller/adapter.
3. Supply regulated 12 V to the servo power input through a correctly sized DC fuse and the normally-closed, latching E-stop contactor.
4. Connect the host PC to the ESP32 USB interface for serial commands and logs.
5. Wire the E-stop NC loop to the configured ESP32 input using a fail-safe pull-up arrangement. The same E-stop must interrupt the servo power rail in hardware; GPIO monitoring is supplemental.
6. Wire a maintained arm-enable key switch to a separate input. An open wire must mean disabled.
7. Keep the joint mechanically unloaded and clamp the servo body to a rigid fixture. Do not mount the link or gripper for first motion.

Do not assume the DC barrel jack, PCB traces, terminal block, or connector can carry the combined stall current of seven active actuators. Confirm current ratings in the exact board revision's schematic and datasheet. If necessary, distribute actuator power with a separate fused bus while keeping the signal ground common as required by the board.

## Embedded firmware

The firmware accepts one JSON object per USB-serial line:

- status: returns interlocks and read-only servo telemetry.
- move: accepts exactly servo ID 1 and a target within +/-10 degrees; requires a local operator approval flag, an approval ID, a closed E-stop loop, and the arm-enable key.

It starts with torque disabled. It uses a fixed low-speed/acceleration register setting rather than trusting speed values supplied by a remote caller. The approval ID is an audit correlation value, not cryptographic authentication. USB serial must remain physically local and inaccessible to untrusted network clients.

Install PlatformIO, build from hardware/firmware/semanticmotion_esp32, and review the pin map before flashing. Initially run only status and ping/read commands. Validate the servo ID, baud rate, model-specific position center, voltage/current feedback scale, and direction with the horn removed. Only then conduct a tiny unloaded motion test inside a guarded fixture.

## Python adapter

Install hardware-requirements.txt on the trusted host. The adapter defaults to DisabledHardwareAdapter. For a local bench only, set SEMANTICMOTION_HARDWARE_ENABLED=true and SEMANTICMOTION_SERIAL_PORT to the local serial device. Never place these settings in the Hugging Face Space.

SEMANTICMOTION_HARDWARE_ENABLED is deliberately false by default. Even when enabled, motion requires explicit operator approval and the firmware's physical interlocks. The public MCP server exposes no motion command.

## Safety boundary

This is a hobby/bench prototype, not a safety-rated robot controller. Keep hands outside the mechanism, use a physical guarding strategy, limit the first travel to +/-10 degrees, use a current-limited supply for initial tests, and keep an independent E-stop that cuts actuator power. A software stop, MCP tool, Wi-Fi command, USB command, or Gradio UI is not an emergency-stop system.
