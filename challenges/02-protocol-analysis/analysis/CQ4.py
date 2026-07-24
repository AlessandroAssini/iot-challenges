import pyshark
from pathlib import Path

pcap_file = str(Path(__file__).resolve().parents[1] / 'data' / 'challenge2.pcapng')
clients_with_will_to_university = set()

cap = pyshark.FileCapture(pcap_file, display_filter='mqtt.msgtype == 1')

pkt_count = 0

print("🔍 Analyzing CONNECT packets with Last Will Topic starting with 'university/'...\n")

for pkt in cap:
    pkt_count += 1
    try:
        if not hasattr(pkt, 'mqtt'):
            continue

        mqtt = pkt.mqtt

        """
        Extracts the client ID and Last Will topic from CONNECT message.

        @return: clientid and willtopic if present
        """
        clientid = mqtt.clientid if hasattr(mqtt, 'clientid') else None
        will_topic = mqtt.willtopic if hasattr(mqtt, 'willtopic') else None

        print(f"📦 Packet {pkt_count}")
        print(f"  - Client ID: {clientid}")
        print(f"  - Will Topic: {will_topic}")

        """
        Checks if the Last Will topic starts with 'university/'.

        @condition: Both client ID and Will Topic exist and topic starts with 'university/'
        @action: Adds client ID to the result set
        """
        if clientid and will_topic and will_topic.startswith("university/"):
            clients_with_will_to_university.add(clientid)
            print(f"  ✅ Match: Last Will topic for 'university/' found for client '{clientid}'")

    except Exception as e:
        """
        Handles exceptions during packet parsing.

        @param e: Exception raised while parsing
        @action: Logs the error and continues
        """
        print(f"❌ Error in packet {pkt_count}: {e}")
        continue

cap.close()

print("\n✅ Analysis completed.")
print(f"🔢 Total CONNECT packets analyzed: {pkt_count}")
print(f"✅ CQ4 - Unique clients with Will Topic starting with 'university/': {len(clients_with_will_to_university)}")
print(f"🧾 List of client IDs: {list(clients_with_will_to_university)}")
