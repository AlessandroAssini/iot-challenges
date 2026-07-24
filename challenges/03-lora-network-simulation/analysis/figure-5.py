"""FIGURE 5"""

import os
import pandas as pd
import math
import subprocess
import matplotlib.pyplot as plt

LORASIM_DIR = os.environ.get("LORASIM_DIR", "/content/lorasim")
PYTHON2 = os.environ.get("PYTHON2", "python2")

# 🔧 Simulation parameters (identical to the paper)
TX_RATE = int(1e6)            # 1 packet every 16.7 minutes
DURATION = 86400000           # 1 day in ms
NODE_RANGE = [1] + list(range(100, 1601, 100))  # 1, 100, 200, ..., 1600

EXPERIMENTS = {
    4: {"label": "SN3 – static", "collision": "1"},
    3: {"label": "SN4 – min airtime", "collision": "1"},
    5: {"label": "SN5 – min airtime + TP", "collision": "1"}
}

"""This line modifies the loraDir code to align it with the version used in the paper."""

#!sed -i '116d;117d; s/math\.log10(/math.log(/g' /content/lorasim/loraDir.py

import os

def delete_exp_files():
    for fname in ("exp3.dat", "exp4.dat", "exp5.dat"):
        if os.path.exists(fname):
            os.remove(fname)
            print(f"✅ File {fname} deleted.")
        else:
            print(f"⚠️ File {fname} does not exist, no action taken.")

# Example usage:
delete_exp_files()

def simulate(n_nodes, tx_rate, exp, duration):
    env = os.environ.copy()
    env["MPLBACKEND"] = "Agg"

    result = subprocess.run(
        [
            PYTHON2, os.path.join(LORASIM_DIR, "loraDir.py"),
            str(n_nodes),
            str(tx_rate),
            str(exp),
            str(duration),
            EXPERIMENTS[exp]["collision"]
        ],
        env=env,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"❌ Error in exp={exp} with {n_nodes} nodes:\n", result.stderr)

for n in NODE_RANGE:
    print(f"Simulating {n} nodes...")
    for exp in EXPERIMENTS:
        simulate(n, TX_RATE, exp, DURATION)

# Load .dat files
df_sn3 = pd.read_csv("exp4.dat", sep=" ")
df_sn4 = pd.read_csv("exp3.dat", sep=" ")
df_sn5 = pd.read_csv("exp5.dat", sep=" ")

# Calculate DER
df_sn3["DER"] = (df_sn3["nrTransmissions"] - df_sn3["nrCollisions"]) / df_sn3["nrTransmissions"]
df_sn4["DER"] = (df_sn4["nrTransmissions"] - df_sn4["nrCollisions"]) / df_sn4["nrTransmissions"]
df_sn5["DER"] = (df_sn5["nrTransmissions"] - df_sn5["nrCollisions"]) / df_sn5["nrTransmissions"]

# Plot consistent with the paper
plt.figure(figsize=(6,4))
plt.plot(df_sn3["#nrNodes"], df_sn3["DER"], label="SN3 – static", marker='s')
plt.plot(df_sn4["#nrNodes"], df_sn4["DER"], label="SN4 – min airtime", marker='o')
plt.plot(df_sn5["#nrNodes"], df_sn5["DER"], label="SN5 – min airtime + TP", marker='o')
plt.axhline(0.9, color="black", lw=0.8, ls="--", label="DER = 0.9")
plt.xlabel("Number of nodes")
plt.ylabel("Data Extraction Rate (DER)")
plt.title("Reproduction of Figure 5 – Dynamic Parameters")
plt.grid(True, ls=":")
plt.legend()
plt.tight_layout()
plt.savefig("figure5_replica.png", dpi=300)
plt.show()
