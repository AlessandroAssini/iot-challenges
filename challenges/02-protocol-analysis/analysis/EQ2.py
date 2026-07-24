# Transmission and reception energy per bit
TX_ENERGY_PER_BIT = 50e-9
RX_ENERGY_PER_BIT = 58e-9

# MQTT message sizes (header + payload included)
SIZE_CONNECT = 54
SIZE_CONNACK = 47
SIZE_SUBSCRIBE = 58
SIZE_SUBACK = 52
SIZE_PUBLISH = 68

# Fixed valve computation energy (48 operations at 2.4 mJ each)
VALVE_COMPUTE_ENERGY_J = 48 * 2.4e-3


def bytes_to_tx_energy(num_bytes):
    """
    Calculates the transmission energy in joules.

    @param num_bytes: Number of bytes transmitted
    @return: Energy in joules
    """
    bits = num_bytes * 8
    return bits * TX_ENERGY_PER_BIT


def bytes_to_rx_energy(num_bytes):
    """
    Calculates the reception energy in joules.

    @param num_bytes: Number of bytes received
    @return: Energy in joules
    """
    bits = num_bytes * 8
    return bits * RX_ENERGY_PER_BIT


def mJ(joules):
    """
    Converts joules to millijoules.

    @param joules: Energy in joules
    @return: Energy in millijoules
    """
    return joules * 1e3


def eq2_calculate_energy(n_pub):
    """
    Calculates the energy consumption for a QoS 0 MQTT setup
    with a single connection and a specified number of PUBLISH messages per day.

    Here, both sensor and valve are exchanging exactly n_pub messages
    (sensor -> broker -> valve).
    The valve also performs 48 local computations (115.2 mJ).
    """
    # -- Sensor --
    sensor_tx_bytes = SIZE_CONNECT + n_pub * SIZE_PUBLISH
    sensor_tx_j = bytes_to_tx_energy(sensor_tx_bytes)
    sensor_rx_j = bytes_to_rx_energy(SIZE_CONNACK)
    sensor_total_j = sensor_tx_j + sensor_rx_j

    # -- Valve --
    valve_tx_bytes = SIZE_CONNECT + SIZE_SUBSCRIBE
    valve_tx_j = bytes_to_tx_energy(valve_tx_bytes)
    valve_rx_bytes = SIZE_CONNACK + SIZE_SUBACK + n_pub * SIZE_PUBLISH
    valve_rx_j = bytes_to_rx_energy(valve_rx_bytes)

    # Valve includes local compute (48 * 2.4 mJ)
    valve_total_j = valve_tx_j + valve_rx_j + VALVE_COMPUTE_ENERGY_J

    return sensor_total_j, valve_total_j


def eq2_offload_computation():
    """
    Scenario: OFFLOADING the temperature-averaging computation to the Raspberry Pi.

    - Sensor still sends 288 messages/day (one every 5 min) to the Pi.
    - The Pi does all averaging and sends ONLY 48 control messages/day to the valve.
    - The valve does zero local computation (0 mJ) and receives only 48 messages.
    """

    # 1) Sensor side: same as 288 messages/day, QoS 0
    sensor_tx_bytes = SIZE_CONNECT + 288 * SIZE_PUBLISH
    sensor_tx_j = bytes_to_tx_energy(sensor_tx_bytes)
    # RX: just 1 ConnAck
    sensor_rx_j = bytes_to_rx_energy(SIZE_CONNACK)
    sensor_total_j = sensor_tx_j + sensor_rx_j

    # 2) Valve side:
    #   - 1 Connect + 1 Subscribe
    #   - receives 48 control messages (each 68 bytes, for example)
    #   - zero local computation
    valve_tx_bytes = SIZE_CONNECT + SIZE_SUBSCRIBE
    valve_tx_j = bytes_to_tx_energy(valve_tx_bytes)

    valve_rx_bytes = SIZE_CONNACK + SIZE_SUBACK + 48 * SIZE_PUBLISH
    valve_rx_j = bytes_to_rx_energy(valve_rx_bytes)

    # NO compute overhead for the valve now
    valve_total_j = valve_tx_j + valve_rx_j  # + 0 for computation

    return sensor_total_j, valve_total_j


def main():
    """
    Executes EQ2 analysis for different message-reduction configurations,
    plus an offloading-computation scenario.
    """

    # Standard approach: variable n_pub, includes valve compute cost
    configs = {
        "Threshold ±0.5°C (60 msg/day)": 60,
        "Every 15 min (96 msg/day)": 96,
        "Every 10 min (144 msg/day)": 144,
        "Base EQ1b (5 min, 288 msg)": 288,
    }

    results = []
    for config_name, n_pub in configs.items():
        sensor_j, valve_j = eq2_calculate_energy(n_pub)
        sensor_mJ = mJ(sensor_j)
        valve_mJ = mJ(valve_j)
        total_mJ = sensor_mJ + valve_mJ
        results.append((config_name, n_pub, sensor_mJ, valve_mJ, total_mJ))

    # Add the offload-computation scenario
    # Sensor: 288 messages, Valve: 48 messages, no compute
    sensor_j_offload, valve_j_offload = eq2_offload_computation()
    sensor_mJ_offload = mJ(sensor_j_offload)
    valve_mJ_offload = mJ(valve_j_offload)
    total_mJ_offload = sensor_mJ_offload + valve_mJ_offload

    results.append((
        "Offload Computation (Sensor=288, Valve=48)",
        48,  # We'll store the valve's 48 control msgs for labeling
        sensor_mJ_offload,
        valve_mJ_offload,
        total_mJ_offload
    ))

    # Sort by total ascending
    results.sort(key=lambda x: x[4])

    print("{:<45} | {:>7} | {:>13} | {:>13} | {:>13}".format(
        "CONFIGURATION", "N_PUB", "SENSOR (mJ)", "VALVE (mJ)", "TOTAL (mJ)"
    ))
    print("-" * 100)
    for (name, npub, sm, vm, tm) in results:
        print("{:<45} | {:7d} | {:13.2f} | {:13.2f} | {:13.2f}".format(name, npub, sm, vm, tm))


if __name__ == "__main__":
    main()