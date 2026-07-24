import pyshark

# Transmission and reception energy per bit
TX_ENERGY_PER_BIT = 50e-9
RX_ENERGY_PER_BIT = 58e-9

# Daily communication and processing frequencies
N_EXCHANGES_5MIN = 288
N_COMPUTE_30MIN  = 48
VALVE_COMPUTE_ENERGY = N_COMPUTE_30MIN * 2.4e-3

# CoAP message sizes in bytes
SIZE_GET_REQUEST   = 60
SIZE_GET_RESPONSE  = 55
SIZE_PUT_REQUEST   = 77
SIZE_PUT_RESPONSE  = 58
SIZE_EMPTY_ACK     = 14

def bytes_to_tx_energy(num_bytes):
    """
    Converts bytes to transmission energy in joules.

    @param num_bytes: Number of bytes to transmit
    @return: Energy in joules
    """
    bits = num_bytes * 8
    return bits * TX_ENERGY_PER_BIT

def bytes_to_rx_energy(num_bytes):
    """
    Converts bytes to reception energy in joules.

    @param num_bytes: Number of bytes to receive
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

def coap_observe_nonconfirm():
    """
    Calculates energy for non-confirmable CoAP Observe.

    @return: Tuple (sensor_energy_j, valve_energy_j)
    """
    valve_tx_j = bytes_to_tx_energy(SIZE_GET_REQUEST)
    valve_rx_j = bytes_to_rx_energy(SIZE_GET_RESPONSE + N_EXCHANGES_5MIN * SIZE_GET_RESPONSE)
    valve_total_j = valve_tx_j + valve_rx_j + VALVE_COMPUTE_ENERGY

    sensor_tx_j = bytes_to_tx_energy(SIZE_GET_RESPONSE + N_EXCHANGES_5MIN * SIZE_GET_RESPONSE)
    sensor_rx_j = bytes_to_rx_energy(SIZE_GET_REQUEST)
    sensor_total_j = sensor_tx_j + sensor_rx_j

    return sensor_total_j, valve_total_j

def coap_observe_confirm():
    """
    Calculates energy for confirmable CoAP Observe.

    @return: Tuple (sensor_energy_j, valve_energy_j)
    """
    valve_tx_j = bytes_to_tx_energy(SIZE_GET_REQUEST + N_EXCHANGES_5MIN * SIZE_EMPTY_ACK)
    valve_rx_j = bytes_to_rx_energy(SIZE_GET_RESPONSE + N_EXCHANGES_5MIN * SIZE_GET_RESPONSE)
    valve_total_j = valve_tx_j + valve_rx_j + VALVE_COMPUTE_ENERGY

    sensor_tx_j = bytes_to_tx_energy(SIZE_GET_RESPONSE + N_EXCHANGES_5MIN * SIZE_GET_RESPONSE)
    sensor_rx_j = bytes_to_rx_energy(SIZE_GET_REQUEST + N_EXCHANGES_5MIN * SIZE_EMPTY_ACK)
    sensor_total_j = sensor_tx_j + sensor_rx_j

    return sensor_total_j, valve_total_j

def coap_put_nonconfirm():
    """
    Calculates energy for non-confirmable CoAP PUT.

    @return: Tuple (sensor_energy_j, valve_energy_j)
    """
    sensor_tx_j = bytes_to_tx_energy(N_EXCHANGES_5MIN * SIZE_PUT_REQUEST)
    sensor_total_j = sensor_tx_j

    valve_rx_j = bytes_to_rx_energy(N_EXCHANGES_5MIN * SIZE_PUT_REQUEST)
    valve_total_j = valve_rx_j + VALVE_COMPUTE_ENERGY

    return sensor_total_j, valve_total_j

def coap_get_periodic():
    """
    Calculates energy for periodic CoAP GET/Response.

    @return: Tuple (sensor_energy_j, valve_energy_j)
    """
    valve_tx_j = bytes_to_tx_energy(N_EXCHANGES_5MIN * SIZE_GET_REQUEST)
    valve_rx_j = bytes_to_rx_energy(N_EXCHANGES_5MIN * SIZE_GET_RESPONSE)
    valve_total_j = valve_tx_j + valve_rx_j + VALVE_COMPUTE_ENERGY

    sensor_rx_j = bytes_to_rx_energy(N_EXCHANGES_5MIN * SIZE_GET_REQUEST)
    sensor_tx_j = bytes_to_tx_energy(N_EXCHANGES_5MIN * SIZE_GET_RESPONSE)
    sensor_total_j = sensor_tx_j + sensor_rx_j

    return sensor_total_j, valve_total_j

def coap_put_confirm():
    """
    Calculates energy for confirmable CoAP PUT.

    @return: Tuple (sensor_energy_j, valve_energy_j)
    """
    sensor_tx_j = bytes_to_tx_energy(N_EXCHANGES_5MIN * SIZE_PUT_REQUEST)
    sensor_rx_j = bytes_to_rx_energy(N_EXCHANGES_5MIN * SIZE_PUT_RESPONSE)
    sensor_total_j = sensor_tx_j + sensor_rx_j

    valve_tx_j = bytes_to_tx_energy(N_EXCHANGES_5MIN * SIZE_PUT_RESPONSE)
    valve_rx_j = bytes_to_rx_energy(N_EXCHANGES_5MIN * SIZE_PUT_REQUEST)
    valve_total_j = valve_tx_j + valve_rx_j + VALVE_COMPUTE_ENERGY

    return sensor_total_j, valve_total_j

def main():
    """
    Executes all energy configurations and prints results.
    """
    configs = {
        "CoAP – Observe NON-confirmable (best EQ1a)": coap_observe_nonconfirm,
        "CoAP – Observe confirmable": coap_observe_confirm,
        "CoAP – PUT NON-confirmable": coap_put_nonconfirm,
        "CoAP – Periodic GET": coap_get_periodic,
        "CoAP – PUT confirmable": coap_put_confirm,
    }

    results = []
    for config_name, func in configs.items():
        sensor_j, valve_j = func()
        sensor_mJ = mJ(sensor_j)
        valve_mJ = mJ(valve_j)
        total_mJ = sensor_mJ + valve_mJ
        results.append((config_name, sensor_mJ, valve_mJ, total_mJ))

    results.sort(key=lambda x: x[3])

    print("{:45} | {:>13} | {:>13} | {:>13}".format(
        "CONFIGURATION", "Sensor (mJ)", "Valve (mJ)", "Total (mJ)"
    ))
    print("-" * 90)
    for (name, sm, vm, tm) in results:
        print("{:45} | {:13.3f} | {:13.3f} | {:13.3f}".format(name, sm, vm, tm))

if __name__ == "__main__":
    main()