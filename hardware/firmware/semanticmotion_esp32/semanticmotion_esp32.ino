/*
 * SemanticMotion ESP32 single-joint bench firmware.
 *
 * Target: ESP32 + FEETECH ST/STS serial bus servo, initially ID 1.
 * Dependencies: FEETECH FTServo Arduino library and ArduinoJson 7.
 *
 * IMPORTANT:
 * - Confirm the exact Waveshare HAT/board schematic and assign every GPIO
 *   below before compiling/flashing. The defaults are placeholders only.
 * - The physical E-stop must interrupt actuator power through a DC-rated
 *   hardware contactor. This firmware input is a second interlock, not the
 *   primary E-stop safety function.
 * - Bench travel is limited in software to +/-10 degrees around the
 *   mechanically calibrated center. Do not attach the arm link during
 *   first motion tests.
 */

#include <Arduino.h>
#include <ArduinoJson.h>
#include <SMS_STS.h>

#ifndef SERVO_BUS_RX_PIN
#define SERVO_BUS_RX_PIN 16
#endif
#ifndef SERVO_BUS_TX_PIN
#define SERVO_BUS_TX_PIN 17
#endif
#ifndef ESTOP_NC_INPUT_PIN
#define ESTOP_NC_INPUT_PIN 25
#endif
#ifndef ARM_ENABLE_NC_INPUT_PIN
#define ARM_ENABLE_NC_INPUT_PIN 26
#endif

static constexpr uint8_t SERVO_ID = 1;
static constexpr float MAX_BENCH_ANGLE_DEG = 10.0f;
static constexpr int CENTER_POSITION_STEPS = 2048;
static constexpr int STEPS_PER_REVOLUTION = 4096;
static constexpr uint16_t BENCH_SPEED_RAW = 60;
static constexpr uint8_t BENCH_ACCEL_RAW = 5;

SMS_STS servo;
String inputLine;

bool estopHealthy() {
  // NC loop to GND with INPUT_PULLUP: LOW means the loop is closed.
  return digitalRead(ESTOP_NC_INPUT_PIN) == LOW;
}

bool armKeyEnabled() {
  // Maintained key switch to GND with INPUT_PULLUP; open circuit is disabled.
  return digitalRead(ARM_ENABLE_NC_INPUT_PIN) == LOW;
}

bool interlocksHealthy() {
  return estopHealthy() && armKeyEnabled();
}

void writeError(const char *message) {
  JsonDocument reply;
  reply["ok"] = false;
  reply["error"] = message;
  serializeJson(reply, Serial);
  Serial.println();
}

void writeStatus() {
  if (!interlocksHealthy()) {
    servo.EnableTorque(SERVO_ID, 0);
  }

  const int positionSteps = servo.ReadPos(SERVO_ID);
  const bool present = positionSteps >= 0;

  JsonDocument reply;
  reply["ok"] = true;
  reply["state"] = interlocksHealthy() ? "READY" : "INTERLOCKED";
  reply["physical_hardware_connected"] = true;
  reply["estop_ok"] = estopHealthy();
  reply["arm_enabled"] = armKeyEnabled();
  reply["servo_present"] = present;
  reply["servo_id"] = SERVO_ID;

  if (present) {
    reply["position_deg"] =
        (static_cast<float>(positionSteps - CENTER_POSITION_STEPS) * 360.0f) /
        static_cast<float>(STEPS_PER_REVOLUTION);
    // These values are raw feedback registers until model-specific scaling
    // and calibration are verified on the exact servo revision.
    reply["voltage_raw"] = servo.ReadVoltage(SERVO_ID);
    reply["current_raw"] = servo.ReadCurrent(SERVO_ID);
    reply["temperature_c"] = servo.ReadTemper(SERVO_ID);
  }

  serializeJson(reply, Serial);
  Serial.println();
}

void processCommand(const String &line) {
  JsonDocument request;
  DeserializationError parseError = deserializeJson(request, line);
  if (parseError) {
    writeError("invalid_json");
    return;
  }

  const char *operation = request["op"] | "";
  if (strcmp(operation, "status") == 0) {
    writeStatus();
    return;
  }

  if (strcmp(operation, "move") != 0) {
    writeError("unsupported_operation");
    return;
  }

  const bool approved = request["operator_approved"] | false;
  const char *approvalId = request["approval_id"] | "";
  const int requestedId = request["id"] | 0;
  const float targetDeg = request["target_deg"] | 999.0f;

  if (!approved || strlen(approvalId) == 0) {
    writeError("operator_approval_required");
    return;
  }
  if (requestedId != SERVO_ID) {
    writeError("only_bench_servo_id_1_is_enabled");
    return;
  }
  if (!interlocksHealthy()) {
    servo.EnableTorque(SERVO_ID, 0);
    writeError("estop_or_arm_key_interlock_open");
    return;
  }
  if (!isfinite(targetDeg) || fabs(targetDeg) > MAX_BENCH_ANGLE_DEG) {
    writeError("target_outside_plus_minus_10_degree_bench_envelope");
    return;
  }

  const int targetSteps = CENTER_POSITION_STEPS +
      static_cast<int>(lroundf(
          targetDeg * static_cast<float>(STEPS_PER_REVOLUTION) / 360.0f));

  servo.EnableTorque(SERVO_ID, 1);
  const int result = servo.WritePosEx(
      SERVO_ID, targetSteps, BENCH_SPEED_RAW, BENCH_ACCEL_RAW);

  JsonDocument reply;
  // FTServo_Arduino Ack() returns 1 on success and 0 on missing/invalid ACK.
  reply["ok"] = (result > 0);
  reply["state"] = (result > 0) ? "MOVE_ACCEPTED" : "SERVO_WRITE_FAILED";
  reply["id"] = SERVO_ID;
  reply["target_deg"] = targetDeg;
  reply["approval_id"] = approvalId;
  if (result <= 0) {
    reply["error"] = "servo_write_failed";
  }
  serializeJson(reply, Serial);
  Serial.println();
}

void setup() {
  pinMode(ESTOP_NC_INPUT_PIN, INPUT_PULLUP);
  pinMode(ARM_ENABLE_NC_INPUT_PIN, INPUT_PULLUP);

  Serial.begin(115200);
  Serial2.begin(1000000, SERIAL_8N1, SERVO_BUS_RX_PIN, SERVO_BUS_TX_PIN);
  servo.pSerial = &Serial2;

  delay(300);
  servo.EnableTorque(SERVO_ID, 0);
  Serial.println("{\"ok\":true,\"state\":\"BOOTED_TORQUE_DISABLED\"}");
}

void loop() {
  if (!interlocksHealthy()) {
    servo.EnableTorque(SERVO_ID, 0);
  }

  while (Serial.available() > 0) {
    const char value = static_cast<char>(Serial.read());
    if (value == '\n') {
      processCommand(inputLine);
      inputLine = "";
    } else if (value != '\r' && inputLine.length() < 512) {
      inputLine += value;
    } else if (inputLine.length() >= 512) {
      inputLine = "";
      writeError("request_too_large");
    }
  }

  delay(2);
}
