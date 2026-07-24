import pyshark
from pathlib import Path

pcap_file = str(Path(__file__).resolve().parents[1] / 'data' / 'challenge2.pcapng')
will_topics = set()
stream_to_clientid = {}
exact_subscribers = {}
clients_receiving_last_will = set()

print("🔍 Phase 1: Searching for Will Topics in CONNECT packets...\n")

cap = pyshark.FileCapture(pcap_file, display_filter='mqtt')

for pkt in cap:
    try:
        if not hasattr(pkt, 'mqtt') or not hasattr(pkt, 'tcp'):
            continue

        mqtt = pkt.mqtt
        stream = pkt.tcp.stream if hasattr(pkt.tcp, 'stream') else None

        """
        Extracts Will Topic and client ID from CONNECT messages.

        @condition: MQTT message type is CONNECT (1)
        @action: Adds Will Topic to set and maps stream to client ID
        """
        if hasattr(mqtt, 'msgtype') and mqtt.msgtype == '1':
            if hasattr(mqtt, 'willtopic'):
                topic = mqtt.willtopic
                will_topics.add(topic)
                clientid = mqtt.clientid if hasattr(mqtt, 'clientid') else f"UNKNOWN_STREAM_{stream}"
                if stream:
                    stream_to_clientid[stream] = clientid
                print(f"📝 Will Topic found: {topic} from client {clientid}")

    except Exception as e:
        """
        Handles exceptions during CONNECT parsing.

        @param e: Exception raised during CONNECT packet processing
        @action: Logs the error and continues
        """
        print(f"❌ Error during CONNECT: {e}")
        continue

cap.close()

print("\n🔄 Phase 2: Analyzing SUBSCRIBE and PUBLISH packets...\n")

cap = pyshark.FileCapture(pcap_file, display_filter='mqtt')

for pkt in cap:
    try:
        if not hasattr(pkt, 'mqtt') or not hasattr(pkt, 'tcp'):
            continue

        mqtt = pkt.mqtt
        stream = pkt.tcp.stream if hasattr(pkt.tcp, 'stream') else None

        """
        Processes SUBSCRIBE messages without wildcards.

        @condition: MQTT message type is SUBSCRIBE (8), topics do not contain '+' or '#'
        @action: Adds exact subscription to the map for future matching
        """
        if hasattr(mqtt, 'msgtype') and mqtt.msgtype == '8':
            clientid = stream_to_clientid.get(stream, f"UNKNOWN_STREAM_{stream}")

            for i in range(0, 10):
                topic_field = 'topic' if i == 0 else f'topic{i}'
                if hasattr(mqtt, topic_field):
                    topic_val = getattr(mqtt, topic_field)
                    if '+' in topic_val or '#' in topic_val:
                        continue
                    if topic_val in will_topics:
                        exact_subscribers.setdefault(topic_val, set()).add(clientid)
                        print(f"📥 Exact SUBSCRIBE to Will Topic '{topic_val}' from {clientid}")

        """
        Detects PUBLISH messages to a Will Topic.

        @condition: MQTT message type is PUBLISH (3) and topic matches known Will Topic
        @action: Adds matching subscribers to the final result set
        """
        if hasattr(mqtt, 'msgtype') and mqtt.msgtype == '3':
            if hasattr(mqtt, 'topic') and mqtt.topic in will_topics:
                topic = mqtt.topic
                if topic in exact_subscribers:
                    clients_receiving_last_will.update(exact_subscribers[topic])
                    print(f"📤 Last Will published to '{topic}' received by: {exact_subscribers[topic]}")

    except Exception as e:
        """
        Handles exceptions during packet parsing.

        @param e: Exception raised while parsing
        @action: Logs the error and continues
        """
        print(f"❌ Error in packet: {e}")
        continue

cap.close()

print("\n✅ Analysis completed.")
print(f"📌 Will Topics found: {list(will_topics)}")
print(f"📊 Number of unique subscribers (by stream) who received Last Will from exact subscriptions: {len(clients_receiving_last_will)}")
print(f"👥 Client IDs involved: {list(clients_receiving_last_will)}")
