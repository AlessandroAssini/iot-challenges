# Common energy parameters
TX_ENERGY_PER_BIT = 50e-9
RX_ENERGY_PER_BIT = 58e-9

# MQTT message sizes (bytes), including header and payload
SIZE_CONNECT    = 54
SIZE_CONNACK    = 47
SIZE_SUBSCRIBE  = 58
SIZE_SUBACK     = 52
SIZE_PUBLISH    = 68
SIZE_PUBACK     = 51

# Message frequencies
N_PUB = 288
VALVE_COMPUTE = 48
VALVE_COMPUTE_ENERGY = VALVE_COMPUTE * 2.4e-3

def bytes_to_tx_energy(num_bytes):
    """
    Calculates transmission energy in joules.

    @param num_bytes: Number of bytes transmitted
    @return: Energy in joules
    """
    bits = num_bytes * 8
    return bits * TX_ENERGY_PER_BIT

def bytes_to_rx_energy(num_bytes):
    """
    Calculates reception energy in joules.

    @param num_bytes: Number of bytes received
    @return: Energy in joules
    """
    bits = num_bytes * 8
    return bits * RX_ENERGY_PER_BIT

def mJ(joules):
    """
    Converts energy from joules to millijoules.

    @param joules: Energy in joules
    @return: Energy in millijoules
    """
    return joules * 1e3

def config_persistent_qos0():
    """
    Single persistent MQTT connection, QoS 0.

    @return: Tuple (sensor_energy_j, valve_energy_j)
    """
    sensor_tx_bytes = SIZE_CONNECT + N_PUB * SIZE_PUBLISH
    sensor_tx_j = bytes_to_tx_energy(sensor_tx_bytes)
    sensor_rx_j = bytes_to_rx_energy(SIZE_CONNACK)
    sensor_total_j = sensor_tx_j + sensor_rx_j

    valve_tx_bytes = SIZE_CONNECT + SIZE_SUBSCRIBE
    valve_tx_j = bytes_to_tx_energy(valve_tx_bytes)
    valve_rx_bytes = SIZE_CONNACK + SIZE_SUBACK + N_PUB * SIZE_PUBLISH
    valve_rx_j = bytes_to_rx_energy(valve_rx_bytes)
    valve_total_j = valve_tx_j + valve_rx_j + VALVE_COMPUTE_ENERGY

    return sensor_total_j, valve_total_j

def config_persistent_qos1():
    """
    Single persistent MQTT connection, QoS 1.

    @return: Tuple (sensor_energy_j, valve_energy_j)
    """
    sensor_tx_bytes = SIZE_CONNECT + N_PUB * SIZE_PUBLISH
    sensor_tx_j = bytes_to_tx_energy(sensor_tx_bytes)
    sensor_rx_bytes = SIZE_CONNACK + N_PUB * SIZE_PUBACK
    sensor_rx_j = bytes_to_rx_energy(sensor_rx_bytes)
    sensor_total_j = sensor_tx_j + sensor_rx_j

    valve_tx_bytes = SIZE_CONNECT + SIZE_SUBSCRIBE + N_PUB * SIZE_PUBACK
    valve_tx_j = bytes_to_tx_energy(valve_tx_bytes)
    valve_rx_bytes = SIZE_CONNACK + SIZE_SUBACK + N_PUB * SIZE_PUBLISH
    valve_rx_j = bytes_to_rx_energy(valve_rx_bytes)
    valve_total_j = valve_tx_j + valve_rx_j + VALVE_COMPUTE_ENERGY

    return sensor_total_j, valve_total_j

def config_ephemeral_qos0():
    """
    Ephemeral connections for each publish, QoS 0.

    @return: Tuple (sensor_energy_j, valve_energy_j)
    """
    sensor_tx_bytes = N_PUB * (SIZE_CONNECT + SIZE_PUBLISH)
    sensor_tx_j = bytes_to_tx_energy(sensor_tx_bytes)
    sensor_rx_bytes = N_PUB * SIZE_CONNACK
    sensor_rx_j = bytes_to_rx_energy(sensor_rx_bytes)
    sensor_total_j = sensor_tx_j + sensor_rx_j

    valve_tx_bytes = SIZE_CONNECT + SIZE_SUBSCRIBE
    valve_tx_j = bytes_to_tx_energy(valve_tx_bytes)
    valve_rx_bytes = SIZE_CONNACK + SIZE_SUBACK + N_PUB * SIZE_PUBLISH
    valve_rx_j = bytes_to_rx_energy(valve_rx_bytes)
    valve_total_j = valve_tx_j + valve_rx_j + VALVE_COMPUTE_ENERGY

    return sensor_total_j, valve_total_j

def config_ephemeral_qos1():
    """
    Ephemeral connections for each publish, QoS 1.

    @return: Tuple (sensor_energy_j, valve_energy_j)
    """
    sensor_tx_bytes = N_PUB * (SIZE_CONNECT + SIZE_PUBLISH)
    sensor_tx_j = bytes_to_tx_energy(sensor_tx_bytes)
    sensor_rx_bytes = N_PUB * (SIZE_CONNACK + SIZE_PUBACK)
    sensor_rx_j = bytes_to_rx_energy(sensor_rx_bytes)
    sensor_total_j = sensor_tx_j + sensor_rx_j

    valve_tx_bytes = SIZE_CONNECT + SIZE_SUBSCRIBE + N_PUB * SIZE_PUBACK
    valve_tx_j = bytes_to_tx_energy(valve_tx_bytes)
    valve_rx_bytes = SIZE_CONNACK + SIZE_SUBACK + N_PUB * SIZE_PUBLISH
    valve_rx_j = bytes_to_rx_energy(valve_rx_bytes)
    valve_total_j = valve_tx_j + valve_rx_j + VALVE_COMPUTE_ENERGY

    return sensor_total_j, valve_total_j

configs = {
    "Persistent QoS0 (optimal EQ1b)": config_persistent_qos0,
    "Persistent QoS1": config_persistent_qos1,
    "Ephemeral QoS0": config_ephemeral_qos0,
    "Ephemeral QoS1": config_ephemeral_qos1,
}

results = []

for config_name, func in configs.items():
    sensor_j, valve_j = func()
    sensor_mJ = mJ(sensor_j)
    valve_mJ = mJ(valve_j)
    total_mJ = sensor_mJ + valve_mJ
    results.append((config_name, sensor_mJ, valve_mJ, total_mJ))

results.sort(key=lambda x: x[3])

print("{:35} | {:>10} | {:>14} | {:>10}".format(
    "CONFIGURATION", "SENSOR(mJ)", "VALVE(mJ)", "TOTAL(mJ)"
))
print("-" * 75)
for (name, sm, vm, tm) in results:
    print("{:35} | {:10.2f} | {:14.2f} | {:10.2f}".format(name, sm, vm, tm))