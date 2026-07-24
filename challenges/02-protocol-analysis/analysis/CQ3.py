import pyshark
from pathlib import Path

pcap_file = str(Path(__file__).resolve().parents[1] / 'data' / 'challenge2.pcapng')
hivemq_ips = {'35.158.43.69', '35.158.34.213', '18.192.151.104'}

stream_to_clientid = {}
clients_with_wildcard = set()
wildcard_topics = set()

pkt_count = 0
wildcard_found = 0

print("🔍 Starting MQTT analysis...\n")

cap = pyshark.FileCapture(pcap_file, display_filter='mqtt')

for pkt in cap:
    pkt_count += 1
    try:
        if not hasattr(pkt, 'mqtt') or not hasattr(pkt, 'ip'):
            continue

        mqtt = pkt.mqtt
        ip_dst = pkt.ip.dst
        stream = pkt.tcp.stream if hasattr(pkt, 'tcp') and hasattr(pkt.tcp, 'stream') else None

        """
        Maps TCP stream to client ID based on CONNECT messages.

        @condition: MQTT message type is CONNECT (msgtype == '1')
        @action: Associates stream ID with client ID
        """
        if hasattr(mqtt, 'msgtype') and mqtt.msgtype == '1':
            clientid = mqtt.clientid if hasattr(mqtt, 'clientid') else None
            if stream and clientid:
                stream_to_clientid[stream] = clientid

        """
        Detects subscriptions to wildcard topics directed to HiveMQ.

        @condition: MQTT message type is SUBSCRIBE (msgtype == '8') and destination is HiveMQ
        @action: Extracts topics and tracks client ID if '#' is present
        """
        if hasattr(mqtt, 'msgtype') and mqtt.msgtype == '8':
            if ip_dst not in hivemq_ips:
                continue

            clientid = stream_to_clientid.get(stream, f"UNKNOWN_STREAM_{stream}")

            for i in range(0, 10):
                topic_field = 'topic' if i == 0 else f'topic{i}'
                if hasattr(mqtt, topic_field):
                    topic_val = getattr(mqtt, topic_field)
                    if '#' in topic_val:
                        clients_with_wildcard.add(clientid)
                        wildcard_topics.add(topic_val)
                        wildcard_found += 1

    except Exception as e:
        """
        Handles errors during packet processing.

        @param e: Exception raised while parsing the packet
        @action: Logs the error and continues to next packet
        """
        print(f"❌ Error in packet {pkt_count}: {e}")
        continue

cap.close()

print("\n✅ Analysis completed.")
print(f"🔢 Total MQTT packets analyzed: {pkt_count}")
print(f"🔁 Total SUBSCRIBE messages with '#' topic to HiveMQ: {wildcard_found}")
print(f"✅ CQ3 - Unique clients using '#' to HiveMQ: {len(clients_with_wildcard)}")
print(f"🧾 List of client IDs: {list(clients_with_wildcard)}")

print("\n📚 Full list of wildcard topics found:")
for t in sorted(wildcard_topics):
    print(f"• {t}")
