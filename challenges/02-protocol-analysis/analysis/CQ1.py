import pyshark
from pathlib import Path

pcap_file = str(Path(__file__).resolve().parents[1] / 'data' / 'challenge2.pcapng')
local_coap_server_ip = '127.0.0.1'
put_requests = {}
unsuccessful_puts = set()
cap = pyshark.FileCapture(pcap_file, display_filter='coap')

count = 0
print("🔍 Analyzing CoAP packets for CQ1...\n")

def parse_code(code_str):
    """
    Converts a numeric CoAP code to dot notation format.

    @param code_str: CoAP code as string (e.g., '68' or '2.04')
    @return: CoAP code in dot notation (e.g., '2.04')
    """
    if '.' in code_str:
        return code_str
    try:
        val = int(code_str)
        major = val >> 5
        minor = val & 0b11111
        return f"{major}.{minor:02d}"
    except:
        return code_str

for pkt in cap:
    count += 1
    try:
        if not hasattr(pkt, 'coap'):
            continue

        coap = pkt.coap
        raw_code = coap.get_field_value('code')
        coap_type = int(coap.get_field_value('type'))
        token = coap.get_field_value('token') or "None"

        msg_id = getattr(coap, 'mid', None) or coap.get_field_value('id')
        msg_id = str(msg_id) if msg_id else None
        if not msg_id:
            continue

        ip_src = pkt.ip.src if hasattr(pkt, 'ip') else None
        ip_dst = pkt.ip.dst if hasattr(pkt, 'ip') else None
        code = parse_code(raw_code)

        if raw_code in ['3', '0.03'] and coap_type == 0 and ip_dst == local_coap_server_ip:
            """
            Stores Confirmable PUT requests sent to the local CoAP server.

            @condition: CoAP code is PUT and type is Confirmable (0)
            @action: Add Message ID and metadata to put_requests
            """
            put_requests[msg_id] = {'token': token, 'src_ip': ip_src}
            print(f"📨 PUT request found → MID: {msg_id}")

        elif ip_src == local_coap_server_ip and '.' in code:
            """
            Matches server responses to known PUT requests by Message ID.
            If response code is 4.xx or 5.xx, marks it as unsuccessful.

            @condition: Response originates from local server
            @action: Check for error codes and log accordingly
            """
            if msg_id in put_requests:
                if code.startswith("4.") or code.startswith("5."):
                    unsuccessful_puts.add(msg_id)
                    print(f"⚠️  Error {code} in response to PUT MID: {msg_id}")
                else:
                    print(f"🔁 Response {code} received for PUT MID: {msg_id}")

    except Exception as e:
        """
        Handles exceptions during packet processing.

        @param e: Exception encountered during processing
        @action: Logs error and continues with next packet
        """
        print(f"❌ Error in packet {count}: {e}")
        continue

cap.close()

print("\n✅ Analysis completed.")
print(f"🔢 Total packets analyzed: {count}")
print(f"✅ CQ1 - Number of Confirmable PUTs with 4.xx or 5.xx response: {len(unsuccessful_puts)}")
