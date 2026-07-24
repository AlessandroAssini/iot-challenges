import pyshark
from pathlib import Path

pcap_file = str(Path(__file__).resolve().parents[1] / 'data' / 'challenge2.pcapng')
mosquitto_ips = {'5.196.78.28'}

pkt_count = 0
valid_publish = 0

print("🔍 Starting CQ6 analysis (retain = True, QoS = 0, IP = Mosquitto)...\n")

cap = pyshark.FileCapture(pcap_file, display_filter='mqtt')

for pkt in cap:
    pkt_count += 1
    try:
        if not hasattr(pkt, 'mqtt'):
            continue

        mqtt = pkt.mqtt

        """
        Extracts destination IP address from packet.

        @return: IPv4 or IPv6 destination IP address
        """
        ip_dst = None
        if hasattr(pkt, 'ip'):
            ip_dst = pkt.ip.dst
        elif hasattr(pkt, 'ipv6'):
            ip_dst = pkt.ipv6.dst

        if ip_dst not in mosquitto_ips:
            continue

        """
        Filters valid MQTT PUBLISH packets.

        @condition: msgtype == 3 (PUBLISH), QoS = 0, Retain = True
        @action: Increments counter and logs valid publish info
        """
        if hasattr(mqtt, 'msgtype') and mqtt.msgtype == '3':
            qos = int(mqtt.qos)
            retain = mqtt.retain.lower() == 'true'

            if qos == 0 and retain:
                valid_publish += 1
                print(f"✅ Valid PUBLISH: IP={ip_dst}, QoS={qos}, Retain={retain}")

    except Exception as e:
        """
        Handles packet processing errors.

        @param e: Exception during packet processing
        @action: Logs error and continues
        """
        print(f"❌ Error in packet {pkt_count}: {e}")
        continue

cap.close()

print("\n📊 Analysis completed.")
print(f"🔢 Total MQTT packets analyzed: {pkt_count}")
print(f"📦 Valid PUBLISH to Mosquitto (QoS=0, Retain=True): {valid_publish}")
