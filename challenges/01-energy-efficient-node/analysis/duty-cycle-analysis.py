# --------------------------------------------------------------------------------
# EVENT TIMESTAMPS - Handling Different Scenarios (WiFi and TX presence/absence)
# --------------------------------------------------------------------------------

# Test case normal
t_full = {
    "Boot": 0,  # System boot time
    "Sensor Reading On": 363,  # Sensor starts reading
    "Sensor Reading Off": 24854,  # Sensor finishes reading
    "WiFi On": 213509,  # WiFi is turned on
    "TX On": 214526,  # Data transmission starts
    "TX Off": 215200,  # Data transmission ends
    "WiFi Off": 322871,  # WiFi is turned off
    "Deep sleep": 325089  # System enters deep sleep mode
}

# Test case with RCT
t_skipped = {
    "Boot": 0,
    "Sensor Reading On": 10890,
    "Sensor Reading Off": 35404,
    "Skipping WiFi & TX": 36230,  # Event that marks skipping of WiFi and TX
    "Deep sleep": 46944
}

# Test case with max range = 100cm
t_100cm = {
    "Boot": 0,
    "Sensor Reading On": 328,
    "Sensor Reading Off": 7185,
    "WiFi On": 196393,
    "TX On": 197439,
    "TX Off": 198122,
    "WiFi Off": 306003,
    "Deep sleep": 308223
}

# Select the scenario to analyze:
t = t_full  # Options: t_full, t_skipped, t_100cm

# Define the total duty cycle in microseconds (example value)
dutyCycle_micros = 47000000 # Change for test duty cycle improvement: 90000000 or 120000000 or 150000000

# Convert duty cycle to milliseconds
dutyCycle = dutyCycle_micros / 1000

# --------------------------------------------------------------------------------
# COMPUTING TIME SPENT IN EACH STATE
# --------------------------------------------------------------------------------

# 1) SENSOR READING TIME
T_sr = 0
if "Sensor Reading On" in t and "Sensor Reading Off" in t:
    T_sr = (t["Sensor Reading Off"] - t["Sensor Reading On"]) / 1000.0  # Convert µs to ms

# 2) HANDLING WiFi & TRANSMISSION (TX) STATES
# Check whether WiFi and TX events exist in the selected scenario
has_wifi = ("WiFi On" in t) and ("WiFi Off" in t)
has_tx   = ("TX On" in t) and ("TX Off" in t)

T_wf = 0  # Time spent with WiFi ON
if has_wifi:
    # If TX is present, WiFi remains on during transmission + after TX ends until WiFi shuts down
    if has_tx:
        T_wf = ((t["TX On"] - t["WiFi On"]) + (t["WiFi Off"] - t["TX Off"])) / 1000.0
    else:
        # If TX is missing, WiFi remains on from WiFi On to WiFi Off
        T_wf = (t["WiFi Off"] - t["WiFi On"]) / 1000.0

T_tx = 0  # Transmission time
if has_tx:
    T_tx = (t["TX Off"] - t["TX On"]) / 1000.0

# 3) IDLE TIMES - Extracted Based on the Actual Events Present

# a) From Boot to Sensor Reading
T_idle_1 = t["Sensor Reading On"] / 1000.0 if "Sensor Reading On" in t else 0

# b) From End of Sensor Reading to WiFi Activation (or skipping)
if "Sensor Reading Off" in t:
    if has_wifi:
        T_idle_2 = (t["WiFi On"] - t["Sensor Reading Off"]) / 1000.0
    elif "Skipping WiFi & TX" in t:
        T_idle_2 = (t["Skipping WiFi & TX"] - t["Sensor Reading Off"]) / 1000.0
    else:
        T_idle_2 = 0
else:
    T_idle_2 = 0

# c) From WiFi Off (or skipping event) to Deep Sleep
if "Deep sleep" in t:
    if has_wifi:
        T_idle_3 = (t["Deep sleep"] - t["WiFi Off"]) / 1000.0
    elif "Skipping WiFi & TX" in t:
        T_idle_3 = (t["Deep sleep"] - t["Skipping WiFi & TX"]) / 1000.0
    else:
        T_idle_3 = 0
else:
    T_idle_3 = 0

# Compute total idle time
T_i = round(T_idle_1 + T_idle_2 + T_idle_3, 2)

# 4) TIME SPENT IN DEEP SLEEP
T_dp = 0
if "Deep sleep" in t:
    T_dp = (dutyCycle_micros - t["Deep sleep"]) / 1000.0

# Round values
T_sr = round(T_sr, 2)
T_wf = round(T_wf, 2)
T_tx = round(T_tx, 2)
T_dp = round(T_dp, 2)

# 5) TOTAL ACTIVE TIME
T_active = round(T_i + T_sr + T_wf + T_tx, 2)

# 6) TOTAL TIME
T_tot = round(T_dp + T_active, 2)

# Verify if total time is approximately equal to the duty cycle
is_equal = (abs(T_tot - dutyCycle) < 1e-2)

# --------------------------------------------------------------------------------
# PRINT RESULTS - TIME ANALYSIS
# --------------------------------------------------------------------------------
print("----- TIME ANALYSIS (ms) -----")
print(f"Total Idle Time:            {T_i} ms")
print(f"Sensor Reading Time:        {T_sr} ms")
print(f"WiFi ON Time (if present):  {T_wf} ms")
print(f"Transmission Time (if present): {T_tx} ms")
print(f"Deep Sleep Time:            {T_dp} ms")
print(f"Total Active Time:          {T_active} ms")
print(f"Total Time:                 {T_tot} ms")
print(f"Is total time ~ duty cycle? {is_equal}\n")

# --------------------------------------------------------------------------------
# ENERGY CONSUMPTION CALCULATION
# --------------------------------------------------------------------------------

# Power consumption values in mW
P_deepsleep   = 59.66
P_idle        = 310.88
P_readsensor  = 466.74
P_senddifferenttx = 704.22
P_wifion      = 776.62

# Compute energy consumption per state (mJ)
E_dp = (P_deepsleep * T_dp) / 1000.0
E_idle = (P_idle * T_i) / 1000.0
E_sr = (P_readsensor * T_sr) / 1000.0
E_tx = (P_senddifferenttx * T_tx) / 1000.0
E_wf = (P_wifion * T_wf) / 1000.0

# Total active energy (excluding deep sleep)
E_active = E_idle + E_sr + E_wf + E_tx

# Total energy consumption
E_tot = E_dp + E_active

print("----- ENERGY CONSUMPTION (mJ) -----")
print(f"Deep Sleep Consumption:       {round(E_dp,2)} mJ")
print(f"Idle Consumption:             {round(E_idle,2)} mJ")
print(f"Sensor Reading Consumption:   {round(E_sr,2)} mJ")
print(f"Transmission Consumption:     {round(E_tx,2)} mJ")
print(f"WiFi ON Consumption:          {round(E_wf,2)} mJ")
print(f"Total Active Consumption:     {round(E_active,2)} mJ")
print(f"Total Cycle Consumption:      {round(E_tot,2)} mJ\n")

# --------------------------------------------------------------------------------
# BATTERY LIFETIME ESTIMATION
# --------------------------------------------------------------------------------

# Battery energy definition
ABCD = 6342
Y = (ABCD % 5000) + 15000  # Battery energy in Joules

# Convert duty cycle to seconds
T_cycle = dutyCycle_micros / 1_000_000.0

# Compute number of cycles before battery replacement
E_tot_J = E_tot / 1000.0
N_cycles = Y / E_tot_J if E_tot_J > 0 else 0

# Compute total operational time in seconds and hours
T_batt_sec = N_cycles * T_cycle
T_batt_hours = T_batt_sec / 3600.0

print("----- BATTERY LIFETIME ESTIMATION -----")
print(f"Battery Energy:               {Y} J")
print(f"Number of Cycles:             {round(N_cycles, 2)}")
print(f"Total Operational Time:       {round(T_batt_sec,2)} s")
print(f"Total Operational Time:       {round(T_batt_hours,2)} h")