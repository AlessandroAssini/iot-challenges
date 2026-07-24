/*
 * INTERNET OF THINGS – CHALLENGE 1
 * Alessandro Assini
 * Riccardo Antonelli
 */

#include <WiFi.h>
#include <esp_now.h>

#define TRIG_PIN 5
#define ECHO_PIN 18
#define SLEEP_DURATION 47   // duty cycle = 42 % 50 + 5 = 47s
#define MICRO_TO_SEC 1000000
#define DISTANCE_LIMIT 50

uint8_t broadcastAddress[] = {0x8C, 0xAA, 0xB5, 0x84, 0xFB, 0x90};

esp_now_peer_info_t peerInfo;
unsigned long startTime;

/**
 * Logs an event message along with the elapsed time since system start-up.
 *
 * @param msg String containing the event description.
 */
void logEvent(String msg) {
  Serial.print(micros() - startTime);
  Serial.println(" event: " + msg);
}

/**
 * Configures WiFi parameters and initializes the ESP-NOW communication protocol.
 * Registers callbacks for message sending and receiving.
 */
void setupWiFi() {
  WiFi.setTxPower(WIFI_POWER_2dBm);
  esp_now_init();
  esp_now_register_recv_cb(onDataRecv);
  esp_now_register_send_cb(onDataSent);
  memcpy(peerInfo.peer_addr, broadcastAddress, 6);
  peerInfo.channel = 0;
  peerInfo.encrypt = false;
  esp_now_add_peer(&peerInfo);
}

/**
 * Callback function triggered when data is received through ESP-NOW.
 * Prints the received message to the serial monitor.
 *
 * @param recv_info Pointer containing information about the sender.
 * @param data Pointer to the received data payload.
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
 * Callback function triggered after attempting to send an ESP-NOW message.
 * Prints the transmission status to the serial monitor.
 *
 * @param mac_addr MAC address of the recipient.
 * @param status Transmission status (ESP_NOW_SEND_SUCCESS or error).
 */
void onDataSent(const uint8_t *mac_addr, esp_now_send_status_t status) {
  Serial.print("Send status: ");
  Serial.println(status == ESP_NOW_SEND_SUCCESS ? "OK" : "ERROR");
}

/**
 * Transmits a string message via ESP-NOW.
 *
 * @param msg The message string to be sent.
 */
void transmitMessage(String msg) {
  uint8_t *addr = broadcastAddress;
  uint8_t *data = (uint8_t*) msg.c_str();
  int len = msg.length() + 1;
  esp_now_send(addr, data, len);
}

/**
 * Measures the distance to an object using an HC-SR04 ultrasonic sensor.
 * Prints and returns the measured distance in centimeters.
 *
 * @return Distance measured by the sensor (cm).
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

/**
 * Performs the initial setup of the system:
 * initializes serial communication, measures sensor data,
 * configures WiFi and ESP-NOW, sends a message,
 * and finally enters deep sleep mode for power saving.
 */
void setup() {
  Serial.begin(115200);

  Serial.println("0 event: Boot");  // Boot time set at 0
  startTime = micros();

  pinMode(ECHO_PIN, INPUT);
  pinMode(TRIG_PIN, OUTPUT);

  logEvent("Sensor Reading On");
  int distance = getDistance();
  logEvent("Sensor Reading Off");

  String statusMessage = (distance < DISTANCE_LIMIT) ? "OCCUPIED" : "FREE";
  WiFi.mode(WIFI_STA);
  logEvent("WiFi On");
  setupWiFi();
  logEvent("TX On");
  transmitMessage(statusMessage);
  logEvent("TX Off");
  delay(100);
  WiFi.mode(WIFI_OFF);
  logEvent("WiFi Off");

  esp_sleep_enable_timer_wakeup(SLEEP_DURATION * MICRO_TO_SEC);
  Serial.flush();
  logEvent("Entering Sleep Mode");
  esp_deep_sleep_start();
}

/**
 * Loop function intentionally left empty, as it will not be called
 * due to the use of deep sleep mode.
 */
void loop() {
  // This is not going to be called
}
