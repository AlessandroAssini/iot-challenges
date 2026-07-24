flowchart TD

subgraph Edge_Devices
  A1[Forklift: IMU + GPS + ESP32/LoRa]
  A2[Buffer & Retry]
  A1 -->|"Telemetry / Events"| A2
end

subgraph Connectivity
  A2 -->|"WiFi + MQTT"| B1[MQTT Broker]
  A2 -->|"LoRa Uplink"| B2[LoRa Gateway]
  B2 -->|"Uplink Forwarding"| TTS[The Things Stack]
  TTS -->|"Webhook or MQTT"| B1
end

subgraph Processing
  B1 -->|"forklift/id/..."| C1[Ingestion Layer]
  C1 -->|"Parse JSON"| C2[Parser & Filter]
  C2 -->|"Add Metadata"| C3[Normalize & Enrich]
end

subgraph Storage
  C3 --> D1[Time-Series DB]
  C3 --> D2[NoSQL/SQL DB]
end

subgraph Visualization
  D1 --> E1[Dashboard]
  D2 --> E1
  C1 -->|"Real-Time Alerts"| E1
end