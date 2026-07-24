import pyshark
from collections import defaultdict
from pathlib import Path

pcap_file = str(Path(__file__).resolve().parents[1] / 'data' / 'challenge2.pcapng')
coapme_ip = '134.102.218.18'

confirmable_requests = defaultdict(set)
non_confirmable_requests = defaultdict(set)

print("🔍 Analyzing CoAP GET packets for CQ2...\n")

cap = pyshark.FileCapture(pcap_file, display_filter='coap')
count = 0

for pkt in cap:
    count += 1
    try:
        if not hasattr(pkt, 'coap') or not hasattr(pkt, 'ip'):
            continue

        ip_dst = pkt.ip.dst
        if ip_dst != coapme_ip:
            continue

        coap = pkt.coap
        code = coap.get_field_value('code')

        if code not in ['1', '0.01']:
            continue

        coap_type = int(coap.get_field_value('type'))

        """
        Extracts the URI path from CoAP packet.

        @return: URI path in the format /segment1/segment2/...
        """
        if hasattr(coap, 'opt_uri_path'):
            uri_path_str = "/" + coap.opt_uri_path.replace(",", "/")
        else:
            uri_path_str = "/"

        token = coap.get_field_value('token') or ""
        mid = getattr(coap, 'mid', None) or coap.get_field_value('id') or ""
        identifier = f"{token}_{mid}"

        if not identifier:
            continue

        """
        Categorizes the request by type.

        @condition: Confirmable (0) or Non-confirmable (1) request
        @action: Stores identifier under respective request type for the URI
        """
        if coap_type == 0:
            confirmable_requests[uri_path_str].add(identifier)
        elif coap_type == 1:
            non_confirmable_requests[uri_path_str].add(identifier)

    except Exception as e:
        """
        Handles exceptions during packet parsing.

        @param e: Exception raised during processing
        @action: Logs the error and continues with next packet
        """
        print(f"❌ Error in packet {count}: {type(e).__name__} - {e}")
        continue

cap.close()

matching_resources = 0

print("\n📊 Results per resource:\n")
for resource in sorted(set(confirmable_requests.keys()).union(non_confirmable_requests.keys())):
    x = len(confirmable_requests[resource])
    y = len(non_confirmable_requests[resource])
    match_str = "✅ MATCH!" if x == y and x > 0 else ""
    print(f"📁 {resource}: CONF={x}, NONCONF={y} {match_str}")
    if x == y and x > 0:
        matching_resources += 1

print("\n✅ Analysis completed.")
print(f"🔢 Total packets analyzed: {count}")
print(f"📌 CQ2 - Resources with X = Y > 0: {matching_resources}")
