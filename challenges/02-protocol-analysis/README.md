# 02 – Protocol analysis

Python scripts for analysing CoAP, MQTT and MQTT-SN traffic, plus energy-comparison exercises for CoAP and MQTT configurations.

## Structure

- `analysis/CQ*.py` – capture-based communication questions.
- `analysis/EQ*.py` – analytical energy calculations.
- `data/` – local-only packet capture location.

## Run

Install Python 3 dependencies:

```bash
python3 -m pip install pyshark
```

Install [TShark](https://www.wireshark.org/docs/man-pages/tshark.html), then place an authorised capture at `data/challenge2.pcapng`. It is excluded from Git because packet captures can contain sensitive information. Run an analysis from the repository root, for example:

```bash
python3 challenges/02-protocol-analysis/analysis/CQ1.py
```
