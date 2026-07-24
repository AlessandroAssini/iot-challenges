"""FIGURE 7"""

TX_RATE = int(1e6)           # 1 packet every 16.7 min
DURATION = 86400000          # 1 day for debug, paper simulation is 58 days
NODE_COUNTS = [1] + list(range(100, 1601, 100))
SINKS_LIST = [1, 2, 3, 4, 8, 24]

"""This line modifies the loraDirMulBS code to align it with the version used in the paper."""
#!sed -i '107,108d; s/math\.log10(/math.log(/g' /content/lorasim/loraDirMulBS.py

import subprocess
import os
import pandas as pd

LORASIM_DIR = os.environ.get("LORASIM_DIR", "/content/lorasim")
PYTHON2 = os.environ.get("PYTHON2", "python2")

def simulate_multi_sink(n_nodes, tx_rate, duration, sinks):
    # Copy the current environment variables and set the backend for matplotlib
    env = os.environ.copy()
    env["MPLBACKEND"] = "Agg"

    # Define the output filename
    fname = f"exp0N{n_nodes}M{sinks}.dat"

    # Run the loraDirMulBS.py simulation script with the given parameters
    result = subprocess.run(
        [
            PYTHON2,
            os.path.join(LORASIM_DIR, "loraDirMulBS.py"),
            str(n_nodes),
            str(tx_rate),
            "0",             # SN1 = experiment 0
            str(duration),
            str(sinks),
            "1"              # full collision model
        ],
        env=env,
        capture_output=True,
        text=True
    )

    # Check if the expected output file was created
    if os.path.exists("exp0BS{}.dat".format(sinks)):
        print(f"✅ Simulation completed: {n_nodes} nodes, {sinks} sinks – DER printed above")
    else:
        print(f"⚠️ Output not saved for {n_nodes} nodes and {sinks} sinks")
        print("📄 STDERR:\n", result.stderr)
        print("📄 STDOUT:\n", result.stdout)

# Delete output files for debugging
for s in SINKS_LIST:
    file_path = f"exp0BS{s}.dat"
    if os.path.exists(file_path):
        os.remove(file_path)
        print(f"🧹 File removed: {file_path}")

for n in NODE_COUNTS:
    for s in SINKS_LIST:
        print(f"\n▶️ Simulation: {n} nodes, {s} sinks")
        simulate_multi_sink(n, TX_RATE, DURATION, s)

def load_results(sinks):
    records = []
    for s in sinks:
        fname = f"exp0BS{s}.dat"
        if not os.path.exists(fname):
            print(f"⚠️ Missing file: {fname}")
            continue
        df = pd.read_csv(fname, sep=" ", comment="#", header=None)
        df.columns = ["nodes", "DER"]          # file has only 2 columns
        df["sinks"] = s                        # add sinks column
        records.append(df)
    if records:
        return pd.concat(records, ignore_index=True)
    return pd.DataFrame(columns=["nodes", "DER", "sinks"])

# 🔄 load all results
df = load_results(SINKS_LIST)

import matplotlib.pyplot as plt

plt.figure(figsize=(8,5))
for s in sorted(df["sinks"].unique()):
    subset = df[df["sinks"] == s].sort_values("nodes")
    plt.plot(subset["nodes"], subset["DER"], marker='o', label=f"{s} sink{'s' if s > 1 else ''}")

plt.axhline(0.9, color="black", lw=0.8, ls="--", label="DER = 0.9")
plt.xlabel("Number of Nodes")
plt.ylabel("Data Extraction Rate (DER)")
plt.title("Reproduction of Figure 7 – Multi-Sink (SN1 configuration)")
plt.grid(True, ls=":")
plt.ylim(0, 1.05)
plt.legend()
plt.tight_layout()
plt.savefig("figure7_replica.png", dpi=300)
plt.show()
