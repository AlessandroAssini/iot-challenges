import pyshark
from pathlib import Path

pcap_file = str(Path(__file__).resolve().parents[1] / 'data' / 'challenge2.pcapng')
local_ips = {'127.0.0.1', '::1'}
mqttsn_port = '1885'

pkt_count = 0
mqttsn_to_local = 0

print("🔍 Starting CQ7 analysis: packets to port 1885 directed to the local broker...\n")

cap = pyshark.FileCapture(pcap_file, display_filter='udp.port == 1885')

for pkt in cap:
    pkt_count += 1
    try:
        """
        Extracts the destination IP address from the packet.

        @return: IPv4 or IPv6 destination IP address if present
        """
        ip_dst = None
        if hasattr(pkt, 'ip'):
            ip_dst = pkt.ip.dst
        elif hasattr(pkt, 'ipv6'):
            ip_dst = pkt.ipv6.dst

        """
        Counts packets sent to the local MQTT-SN broker.

        @condition: Destination IP matches known local addresses
        @action: Increments the counter and logs the event
        """
        if ip_dst in local_ips:
            mqttsn_to_local += 1
            print(f"📦 {pkt.ip.src} → {ip_dst} (UDP port 1885)")

    except Exception:
        """
        Silently handles any exception during packet parsing.

        @action: Continues with next packet
        """
        continue

cap.close()

print("\n📊 Analysis completed.")
print(f"🔢 Total packets to port 1885: {pkt_count}")
print(f"📦 CQ7 – MQTT-SN packets to local broker: {mqttsn_to_local}")
