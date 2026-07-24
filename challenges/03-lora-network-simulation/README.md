# 03 – LoRa network simulation

LoRa network experiments based on LoRaSim, with scripts reproducing figures from the reference simulation study and a Node-RED flow used for message processing.

## Structure

- `analysis/` – Figure 5 and Figure 7 reproduction scripts plus the original notebook.
- `data/generated/` – generated MQTT/log exports.
- `flows/node-red.json` – importable Node-RED flow.
- `assets/airtime/` – captured airtime results.

## Run

The original LoRaSim environment uses Python 2. Set `LORASIM_DIR` to a local LoRaSim checkout and, if necessary, `PYTHON2` to its interpreter. The plotting scripts additionally require `pandas` and `matplotlib`.

```bash
export LORASIM_DIR=/path/to/lorasim
python3 analysis/figure-5.py
```

The long simulations generate `exp*.dat` and plots locally; these outputs are ignored by Git.

Before deploying the Node-RED flow, set the `THINGSPEAK_API_KEY` environment variable in your Node-RED environment.
