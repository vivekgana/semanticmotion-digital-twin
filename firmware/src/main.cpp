#include <Arduino.h>
#include <SMS_STS.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>

#ifndef SM_ENABLE_ACTUATION
#define SM_ENABLE_ACTUATION 0
#endif

// Verify these GPIOs against the exact ESP32-S3 carrier before wiring.
static constexpr int SERVO_RX_PIN = 18;
static constexpr int SERVO_TX_PIN = 17;
static constexpr int ESTOP_OK_PIN = 4;   // NC auxiliary loop: closed-to-GND means healthy.
static constexpr int ARM_KEY_PIN = 5;   // keyed enable: closed-to-GND means enabled.

static constexpr uint8_t SERVO_ID = 1;
static constexpr float BENCH_LIMIT_DEG = 5.0f;
static constexpr float MAX_TEMPERATURE_C = 55.0f; // conservative prototype trip; verify on bench.
static constexpr uint16_t SERVO_SPEED_RAW = 50;   // raw vendor units; tune only after safe bench tests.
static constexpr uint8_t SERVO_ACCEL_RAW = 10;
static constexpr uint32_t HEARTBEAT_TIMEOUT_MS = 3000;

SMS_STS servo;
bool armed = false;
uint32_t lastHeartbeatMs = 0;
char commandBuffer[64];
size_t commandLength = 0;

bool safetyInputsHealthy() {
  return digitalRead(ESTOP_OK_PIN) == LOW && digitalRead(ARM_KEY_PIN) == LOW;
}

void disarm(const char *reason, bool reportFault = true) {
#if SM_ENABLE_ACTUATION
  servo.EnableTorque(SERVO_ID, 0);
#endif
  armed = false;
  if (reportFault) {
    Serial.print("ERR DISARMED ");
    Serial.println(reason);
  }
}

int angleToRaw(float angleDeg) {
  // The C018 uses a 12-bit 0..4095 single-turn position field. This prototype
  // uses a manually calibrated centre and a narrow +/-5-degree region only.
  const float raw = 2048.0f + (angleDeg * 4096.0f / 360.0f);
  return static_cast<int>(lroundf(raw));
}

void reportStatus() {
#if SM_ENABLE_ACTUATION
  const int pos = servo.ReadPos(SERVO_ID);
  const int temp = servo.ReadTemper(SERVO_ID);
  const int voltage = servo.ReadVoltage(SERVO_ID);
  Serial.printf("OK STATUS armed=%d safety=%d position_raw=%d temperature_raw=%d voltage_raw=%d\n",
                armed ? 1 : 0, safetyInputsHealthy() ? 1 : 0, pos, temp, voltage);
#else
  Serial.println("OK STATUS safe_build=1 physical_actuation=disabled");
#endif
}

void processCommand(char *line) {
  if (strcmp(line, "STATUS") == 0) {
    reportStatus();
    return;
  }
  if (strcmp(line, "HEARTBEAT") == 0) {
    if (armed) lastHeartbeatMs = millis();
    // Silent heartbeat: host writes asynchronously and does not read its reply.
    return;
  }
  if (strcmp(line, "STOP") == 0) {
    disarm("OPERATOR_STOP", false);
    Serial.println("OK STOPPED");
    return;
  }

#if !SM_ENABLE_ACTUATION
  if (strcmp(line, "ARM") == 0 || strncmp(line, "MOVE ", 5) == 0) {
    Serial.println("ERR SAFE_BUILD physical_actuation_is_compiled_out");
    return;
  }
#else
  if (strcmp(line, "ARM") == 0) {
    if (!safetyInputsHealthy()) {
      Serial.println("ERR INTERLOCK estop_or_key_not_healthy");
      return;
    }
    if (servo.Ping(SERVO_ID) < 0) {
      Serial.println("ERR SERVO_NO_REPLY");
      return;
    }
    const int temperature = servo.ReadTemper(SERVO_ID);
    if (temperature < 0 || temperature >= MAX_TEMPERATURE_C) {
      Serial.println("ERR SERVO_TEMPERATURE_OR_FEEDBACK");
      return;
    }
    if (servo.EnableTorque(SERVO_ID, 1) <= 0) {
      Serial.println("ERR TORQUE_ENABLE_FAILED");
      return;
    }
    armed = true;
    lastHeartbeatMs = millis();
    Serial.println("OK ARMED");
    return;
  }

  if (strncmp(line, "MOVE ", 5) == 0) {
    if (!armed || !safetyInputsHealthy()) {
      disarm("INTERLOCK_NOT_SATISFIED");
      return;
    }
    char *end = nullptr;
    const float targetDeg = strtof(line + 5, &end);
    if (end == line + 5 || *end != '\0' || !isfinite(targetDeg) ||
        targetDeg < -BENCH_LIMIT_DEG || targetDeg > BENCH_LIMIT_DEG) {
      Serial.println("ERR TARGET_OUTSIDE_BENCH_LIMIT");
      return;
    }
    const int currentPosition = servo.ReadPos(SERVO_ID);
    const int temperature = servo.ReadTemper(SERVO_ID);
    if (currentPosition < 0 || temperature < 0 || temperature >= MAX_TEMPERATURE_C) {
      disarm("FEEDBACK_OR_TEMPERATURE_FAULT");
      return;
    }
    if (servo.WritePosEx(SERVO_ID, angleToRaw(targetDeg), SERVO_SPEED_RAW, SERVO_ACCEL_RAW) <= 0) {
      disarm("SERVO_COMMAND_FAILED");
      return;
    }
    lastHeartbeatMs = millis();
    Serial.println("OK MOVE_ACCEPTED");
    return;
  }
#endif

  Serial.println("ERR UNKNOWN_COMMAND");
}

void setup() {
  pinMode(ESTOP_OK_PIN, INPUT_PULLUP);
  pinMode(ARM_KEY_PIN, INPUT_PULLUP);
  Serial.begin(115200);
  Serial1.begin(1000000, SERIAL_8N1, SERVO_RX_PIN, SERVO_TX_PIN);
  servo.pSerial = &Serial1;
  delay(250);
  Serial.println("SemanticMotion bench firmware ready; torque remains disabled.");
#if !SM_ENABLE_ACTUATION
  Serial.println("SAFE_BUILD: physical actuation is compiled out.");
#else
  Serial.println("BENCH_BUILD: physical commands require E-stop loop and keyed enable.");
  servo.EnableTorque(SERVO_ID, 0);
#endif
}

void loop() {
  while (Serial.available() > 0) {
    const char value = static_cast<char>(Serial.read());
    if (value == '\n' || value == '\r') {
      if (commandLength > 0) {
        commandBuffer[commandLength] = '\0';
        processCommand(commandBuffer);
        commandLength = 0;
      }
    } else if (commandLength < sizeof(commandBuffer) - 1) {
      commandBuffer[commandLength++] = value;
    } else {
      commandLength = 0;
      Serial.println("ERR COMMAND_TOO_LONG");
    }
  }

#if SM_ENABLE_ACTUATION
  if (armed) {
    if (!safetyInputsHealthy()) {
      disarm("HARDWARE_INTERLOCK_OPEN");
    } else if (millis() - lastHeartbeatMs > HEARTBEAT_TIMEOUT_MS) {
      disarm("HOST_WATCHDOG_TIMEOUT");
    }
  }
#endif
  delay(2);
}
