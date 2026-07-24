# 01 – Energy-efficient IoT node

An ESP32/Wokwi project that measures distance, communicates over Wi-Fi and enters deep sleep. The challenge compares timing and energy consumption across operating scenarios, including an RTC-based improvement.

## Structure

- `firmware/baseline/` – original Wokwi project.
- `firmware/rtc-version/` – RTC-oriented variant.
- `analysis/` – timing and energy-calculation scripts/notebook.
- `data/` – exported energy measurements used by the analysis.

## Run

Open either `firmware/*/diagram.json` in [Wokwi](https://wokwi.com/) together with its `sketch.ino`.

For the Python analyses, use Python 3 and install `numpy` and `pandas`. `average-energy.py` was written for Google Colab; use `average-energy.ipynb` in Colab or adapt its file-upload cell for a local workflow.
