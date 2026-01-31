// ===== ESP32 Stepper Receiver (raw stepping) =====
// Pins:
//   ENABLE (active-LOW): 5
//   AZ:  STEP=21, DIR=19
//   ALT: STEP=23, DIR=22
//
// Serial commands (newline-terminated):
//   EN <0|1>           -> 0 = enable (LOW), 1 = disable (HIGH)
//   SPEED <micros>     -> step pulse width in microseconds (250..10000)
//   AZ <signed_steps>  -> relative move azimuth
//   ALT <signed_steps> -> relative move altitude
//   BOTH <az> <alt>    -> move az then alt (sequential)
//   PING               -> "PONG"
//   VERSION            -> firmware version

#define PIN_EN   5

#define AZ_STEP 21
#define AZ_DIR  19

#define ALT_STEP 23
#define ALT_DIR  22

volatile unsigned int PULSE_US = 1000;   // default pulse width (µs)
const char* FW_VERSION = "ESP32-RawStep v1.2";

void stepMotor(int stepPin, int dirPin, long steps) {
  if (steps == 0) return;
  bool dir = (steps > 0);
  long n = labs(steps);

  digitalWrite(dirPin, dir ? HIGH : LOW);

  // constant-speed stepping
  for (long i = 0; i < n; i++) {
    digitalWrite(stepPin, HIGH);
    delayMicroseconds(PULSE_US);
    digitalWrite(stepPin, LOW);
    delayMicroseconds(PULSE_US);
  }
}

String line;

void handleLine(String cmd) {
  cmd.trim();
  if (!cmd.length()) return;

  String up = cmd; up.toUpperCase();

  if (up == "PING") { Serial.println("PONG"); return; }
  if (up == "VERSION") { Serial.println(FW_VERSION); return; }

  if (up.startsWith("EN ")) {
    int v = up.substring(3).toInt();           // 0 = enable, 1 = disable
    digitalWrite(PIN_EN, (v == 0) ? LOW : HIGH);
    Serial.print("EN="); Serial.println((v==0) ? "LOW" : "HIGH");
    return;
  }

  if (up.startsWith("SPEED ")) {
    long us = up.substring(6).toInt();
    if (us < 250) us = 250;
    if (us > 10000) us = 10000;
    PULSE_US = (unsigned int)us;
    Serial.print("SPEED(us)="); Serial.println(PULSE_US);
    return;
  }

  if (up.startsWith("AZ ")) {
    long steps = up.substring(3).toInt();
    stepMotor(AZ_STEP, AZ_DIR, steps);
    Serial.print("AZ done "); Serial.println(steps);
    return;
  }

  if (up.startsWith("ALT ")) {
    long steps = up.substring(4).toInt();
    stepMotor(ALT_STEP, ALT_DIR, steps);
    Serial.print("ALT done "); Serial.println(steps);
    return;
  }

  if (up.startsWith("BOTH ")) {
    // BOTH <az> <alt>
    int s1 = up.indexOf(' ');
    int s2 = up.indexOf(' ', s1 + 1);
    if (s2 > 0) {
      long az = up.substring(s1 + 1, s2).toInt();
      long al = up.substring(s2 + 1).toInt();
      stepMotor(AZ_STEP, AZ_DIR, az);
      stepMotor(ALT_STEP, ALT_DIR, al);
      Serial.print("BOTH done "); Serial.print(az); Serial.print(' '); Serial.println(al);
      return;
    }
  }

  Serial.print("ERR cmd: "); Serial.println(cmd);
}

void setup() {
  Serial.begin(115200);

  pinMode(PIN_EN, OUTPUT);
  pinMode(AZ_STEP, OUTPUT);
  pinMode(AZ_DIR,  OUTPUT);
  pinMode(ALT_STEP, OUTPUT);
  pinMode(ALT_DIR,  OUTPUT);

  // safe startup: drivers disabled
  digitalWrite(PIN_EN, HIGH);     // HIGH = disabled (active-LOW)
  digitalWrite(AZ_STEP, LOW);
  digitalWrite(ALT_STEP, LOW);
  delay(20);

  Serial.println(String(FW_VERSION) + " ready");
}

void loop() {
  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c == '\r') continue;
    if (c == '\n') {
      handleLine(line);
      line = "";
    } else {
      line += c;
    }
  }
}
