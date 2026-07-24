#include <WiFi.h>
#include <esp_now.h>
#include "esp_sleep.h"

// -------------------- Pins and Constants --------------------
#define TRIG_PIN         5
#define ECHO_PIN         18
#define SLEEP_DURATION   47   // 47 seconds
#define MICRO_TO_SEC     1000000
#define DISTANCE_LIMIT   50   // Threshold distance to consider "occupied"

// -------------------- ESP-NOW --------------------
uint8_t broadcastAddress[] = {0x8C, 0xAA, 0xB5, 0x84, 0xFB, 0x90};
esp_now_peer_info_t peerInfo;
unsigned long startTime;

// -------------------- RTC NOINIT Variables --------------------
/**
 * Holds the last measured occupancy state. Stored in RTC slow memory.
 * Can contain garbage data upon the first boot if 'storedValid' is false.
 */
RTC_NOINIT_ATTR bool storedLastOccupied;

/**
 * Flag indicating if 'storedLastOccupied' holds a valid value.
 * Stored in RTC slow memory.
 */
RTC_NOINIT_ATTR bool storedValid;

// -------------------- Logging --------------------
/**
 * Logs an event message along with a timestamp relative to startup.
 *
 * @param msg The event description to log.
 */
void logEvent(const String& msg) {
  Serial.print(micros() - startTime);
  Serial.println(" event: " + msg);
}

// -------------------- ESP-NOW Callbacks --------------------
/**
 * Callback executed when an ESP-NOW message is received.
 *
 * @param recv_info Information about the sender.
 * @param data Received data payload.
 * @param data_len Length of the received data payload.
 */
void onDataRecv(const esp_now_recv_info_t *recv_info, const uint8_t *data, int data_len) {
  char rcvstring[data_len + 1];
  memcpy(rcvstring, data, data_len);
  rcvstring[data_len] = '\0';
  Serial.print("Message received: ");
  Serial.println(String(rcvstring));
}

/**
 * Callback executed after attempting to send an ESP-NOW message.
 *
 * @param mac_addr Recipient's MAC address.
 * @param status Status of the transmission (ESP_NOW_SEND_SUCCESS or error).
 */
void onDataSent(const uint8_t *mac_addr, esp_now_send_status_t status) {
  Serial.print("Send status: ");
  Serial.println(status == ESP_NOW_SEND_SUCCESS ? "OK" : "ERROR");
}

// -------------------- WiFi & ESP-NOW Setup --------------------
/**
 * Configures WiFi settings and initializes ESP-NOW communication protocol.
 * Registers send and receive callbacks and sets up peer information.
 */
void setupWiFi() {
  WiFi.setTxPower(WIFI_POWER_2dBm);
  if (esp_now_init() != ESP_OK) {
    Serial.println("Error initializing ESP-NOW");
    return;
  }
  esp_now_register_recv_cb(onDataRecv);
  esp_now_register_send_cb(onDataSent);

  memcpy(peerInfo.peer_addr, broadcastAddress, 6);
  peerInfo.channel = 0;
  peerInfo.encrypt = false;
  esp_now_add_peer(&peerInfo);
}

// -------------------- Message Transmission --------------------
/**
 * Sends a message via ESP-NOW to a predefined broadcast address.
 *
 * @param msg The string message to be transmitted.
 */
void transmitMessage(const String& msg) {
  esp_now_send(broadcastAddress, reinterpret_cast<const uint8_t*>(msg.c_str()), msg.length() + 1);
}

// -------------------- HC-SR04 Sensor Reading --------------------
/**
 * Measures distance using an HC-SR04 ultrasonic sensor.
 *
 * @return The measured distance in centimeters.
 */
int getDistance() {
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  int duration = pulseIn(ECHO_PIN, HIGH);
  int distance = duration / 58;

  Serial.print("Measured Distance (cm): ");
  Serial.println(distance);
  return distance;
}

// -------------------- SETUP --------------------
/**
 * Initial system setup function executed on startup.
 * Manages sensor readings, determines occupancy state,
 * handles state persistence across sleep cycles, and
 * controls message transmission when necessary.
 */
void setup() {
  Serial.begin(115200);
  delay(100);

  // Reference startup time
  Serial.println("0 event: Boot");
  startTime = micros();

  // Check wake-up reason
  esp_sleep_wakeup_cause_t reason = esp_sleep_get_wakeup_cause();
  Serial.print("Wakeup cause: ");
  if (reason == ESP_SLEEP_WAKEUP_TIMER) {
    Serial.println("TIMER (Deep Sleep OK)");
  } else if (reason == ESP_SLEEP_WAKEUP_UNDEFINED) {
    Serial.println("UNDEFINED (Cold boot or hardware reset likely)");
  } else {
    // Other wake-up reasons (touch, external interrupts, etc.)
    Serial.println(reason);
  }

  // Check if RTC_NOINIT memory is valid
  bool firstBoot = false;
  if (!storedValid) {
    Serial.println("RTC_NOINIT: Memory not initialized -> First boot or reset");
    storedLastOccupied = false; // Default to FREE state
    storedValid = true;
    firstBoot = true;
  } else {
    Serial.println("RTC_NOINIT: Valid data found, waking from deep sleep");
  }

  // Configure sensor pins
  pinMode(ECHO_PIN, INPUT);
  pinMode(TRIG_PIN, OUTPUT);
  digitalWrite(TRIG_PIN, LOW);

  // Sensor measurement
  logEvent("Sensor Reading On");
  int distance = getDistance();
  logEvent("Sensor Reading Off");

  bool isOccupied = (distance < DISTANCE_LIMIT);

  // Debug: print stored state and current state
  Serial.print("storedLastOccupied (previous): ");
  Serial.println(storedLastOccupied ? "OCCUPIED" : "FREE");
  Serial.print("current isOccupied:            ");
  Serial.println(isOccupied ? "OCCUPIED" : "FREE");

  // Transmit message if first boot or occupancy state changed
  if (firstBoot || (isOccupied != storedLastOccupied)) {
    WiFi.mode(WIFI_STA);
    logEvent("WiFi On");
    setupWiFi();

    String statusMessage = isOccupied ? "OCCUPIED" : "FREE";
    logEvent("TX On");
    transmitMessage(statusMessage);
    logEvent("TX Off");

    delay(100);

    WiFi.mode(WIFI_OFF);
    logEvent("WiFi Off");
  } else {
    logEvent("No state change -> Skipping WiFi & TX");
  }

  // Update stored occupancy state
  storedLastOccupied = isOccupied;

  // Prepare deep sleep for specified duration
  esp_sleep_enable_timer_wakeup(SLEEP_DURATION * MICRO_TO_SEC);

  logEvent("Entering Sleep Mode");
  Serial.flush();
  esp_deep_sleep_start();
}

// -------------------- LOOP --------------------
/**
 * Loop function intentionally left empty, as it will not execute.
 * The system enters deep sleep at the end of setup().
 */
void loop() {
  // Not executed due to immediate deep sleep
}