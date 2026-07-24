# IoT Challenges

Collection of coursework projects developed for the Internet of Things course at Politecnico di Milano.

## Contents

| Project | Focus | Main tools |
| --- | --- | --- |
| [01 – Energy-efficient node](challenges/01-energy-efficient-node) | ESP32 sensing, Wi-Fi communication, deep sleep and energy profiling | Wokwi, Arduino, Python |
| [02 – Protocol analysis](challenges/02-protocol-analysis) | CoAP, MQTT and MQTT-SN trace analysis; communication-energy comparison | Python, PyShark, Wireshark/TShark |
| [03 – LoRa network simulation](challenges/03-lora-network-simulation) | LoRaSim experiments, airtime inspection and Node-RED flows | LoRaSim, Python, Node-RED |
| [Homework](homework) | Supporting design and visualisation artefacts | Jupyter, Mermaid |

## Repository layout

Each challenge is self-contained: source code is in `analysis/`, input or generated data in `data/`, and tool-specific artefacts in clearly named folders.

Course handouts, assignment PDFs, third-party papers and packet captures are deliberately not versioned here. Add only material you are allowed to redistribute.

## Getting started

Clone the repository, then follow the README within the challenge you want to reproduce. Python dependencies are intentionally listed per challenge, because the LoRaSim material has legacy Python 2 requirements while the other analyses use Python 3.

## Before publishing

- Review notebooks, screenshots and packet captures for personal data or credentials.
- Choose and add a license appropriate for your intended reuse policy.
- Create an empty GitHub repository, then run `git remote add origin <your-repository-url>` and push this directory.
