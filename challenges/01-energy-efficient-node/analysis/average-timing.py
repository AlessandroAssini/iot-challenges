import re
import numpy as np

# Log grezzo fornito dall'utente
data = """

1

rst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)
configsip: 0, SPIWP:0xee
clk_drv:0x00,q_drv:0x00,d_drv:0x00,cs0_drv:0x00,hd_drv:0x00,wp_drv:0x00
mode:DIO, clock div:2
load:0x3fff0030,len:1156
load:0x40078000,len:11456
ho 0 tail 12 room 4
load:0x40080400,len:2972
entry 0x400805dc
0 event: Boot
330 event: Sensor Reading On
Measured Distance (cm): 405
24838 event: Sensor Reading Off
213395 event: WiFi On
214441 event: TX On
215124 event: TX Off
Send status: OK
Message received: FREE
323005 event: WiFi Off
325225 event: Entering Sleep Mode
ets Jul 29 2019 12:21:46

2

rst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)
configsip: 0, SPIWP:0xee
clk_drv:0x00,q_drv:0x00,d_drv:0x00,cs0_drv:0x00,hd_drv:0x00,wp_drv:0x00
mode:DIO, clock div:2
load:0x3fff0030,len:1156
load:0x40078000,len:11456
ho 0 tail 12 room 4
load:0x40080400,len:2972
entry 0x400805dc
0 event: Boot
398 event: Sensor Reading On
Measured Distance (cm): 405
24843 event: Sensor Reading Off
213555 event: WiFi On
214603 event: TX On
215286 event: TX Off
Send status: OK
Message received: FREE
323165 event: WiFi Off
325383 event: Entering Sleep Mode
ets Jul 29 2019 12:21:46

3

rst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)
configsip: 0, SPIWP:0xee
clk_drv:0x00,q_drv:0x00,d_drv:0x00,cs0_drv:0x00,hd_drv:0x00,wp_drv:0x00
mode:DIO, clock div:2
load:0x3fff0030,len:1156
load:0x40078000,len:11456
ho 0 tail 12 room 4
load:0x40080400,len:2972
entry 0x400805dc
0 event: Boot
296 event: Sensor Reading On
Measured Distance (cm): 405
24802 event: Sensor Reading Off
213847 event: WiFi On
214812 event: TX On
215469 event: TX Off
Send status: OK
Message received: FREE
322832 event: WiFi Off
325051 event: Entering Sleep Mode
ets Jul 29 2019 12:21:46

4

rst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)
configsip: 0, SPIWP:0xee
clk_drv:0x00,q_drv:0x00,d_drv:0x00,cs0_drv:0x00,hd_drv:0x00,wp_drv:0x00
mode:DIO, clock div:2
load:0x3fff0030,len:1156
load:0x40078000,len:11456
ho 0 tail 12 room 4
load:0x40080400,len:2972
entry 0x400805dc
0 event: Boot
398 event: Sensor Reading On
Measured Distance (cm): 405
24900 event: Sensor Reading Off
213512 event: WiFi On
214558 event: TX On
215241 event: TX Off
Send status: OK
Message received: FREE
323122 event: WiFi Off
325340 event: Entering Sleep Mode
ets Jul 29 2019 12:21:46

6

rst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)
configsip: 0, SPIWP:0xee
clk_drv:0x00,q_drv:0x00,d_drv:0x00,cs0_drv:0x00,hd_drv:0x00,wp_drv:0x00
mode:DIO, clock div:2
load:0x3fff0030,len:1156
load:0x40078000,len:11456
ho 0 tail 12 room 4
load:0x40080400,len:2972
entry 0x400805dc
0 event: Boot
398 event: Sensor Reading On
Measured Distance (cm): 405
24890 event: Sensor Reading Off
213515 event: WiFi On
214562 event: TX On
215244 event: TX Off
Send status: OK
Message received: FREE
323126 event: WiFi Off
325345 event: Entering Sleep Mode
ets Jul 29 2019 12:21:46

6

rst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)
configsip: 0, SPIWP:0xee
clk_drv:0x00,q_drv:0x00,d_drv:0x00,cs0_drv:0x00,hd_drv:0x00,wp_drv:0x00
mode:DIO, clock div:2
load:0x3fff0030,len:1156
load:0x40078000,len:11456
ho 0 tail 12 room 4
load:0x40080400,len:2972
entry 0x400805dc
0 event: Boot
329 event: Sensor Reading On
Measured Distance (cm): 405
24837 event: Sensor Reading Off
213394 event: WiFi On
214443 event: TX On
215126 event: TX Off
Send status: OK
Message received: FREE
323005 event: WiFi Off
325223 event: Entering Sleep Mode
ets Jul 29 2019 12:21:46


7

rst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)
configsip: 0, SPIWP:0xee
clk_drv:0x00,q_drv:0x00,d_drv:0x00,cs0_drv:0x00,hd_drv:0x00,wp_drv:0x00
mode:DIO, clock div:2
load:0x3fff0030,len:1156
load:0x40078000,len:11456
ho 0 tail 12 room 4
load:0x40080400,len:2972
entry 0x400805dc
0 event: Boot
398 event: Sensor Reading On
Measured Distance (cm): 405
24895 event: Sensor Reading Off
213346 event: WiFi On
214313 event: TX On
214982 event: TX Off
Send status: OK
Message received: FREE
322341 event: WiFi Off
324559 event: Entering Sleep Mode
ets Jul 29 2019 12:21:46

8

rst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)
configsip: 0, SPIWP:0xee
clk_drv:0x00,q_drv:0x00,d_drv:0x00,cs0_drv:0x00,hd_drv:0x00,wp_drv:0x00
mode:DIO, clock div:2
load:0x3fff0030,len:1156
load:0x40078000,len:11456
ho 0 tail 12 room 4
load:0x40080400,len:2972
entry 0x400805dc
0 event: Boot
296 event: Sensor Reading On
Measured Distance (cm): 405
24801 event: Sensor Reading Off
213846 event: WiFi On
214826 event: TX On
215494 event: TX Off
Send status: OK
Message received: FREE
322831 event: WiFi Off
325050 event: Entering Sleep Mode
ets Jul 29 2019 12:21:46

9

rst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)
configsip: 0, SPIWP:0xee
clk_drv:0x00,q_drv:0x00,d_drv:0x00,cs0_drv:0x00,hd_drv:0x00,wp_drv:0x00
mode:DIO, clock div:2
load:0x3fff0030,len:1156
load:0x40078000,len:11456
ho 0 tail 12 room 4
load:0x40080400,len:2972
entry 0x400805dc
0 event: Boot
394 event: Sensor Reading On
Measured Distance (cm): 405
24892 event: Sensor Reading Off
213137 event: WiFi On
214101 event: TX On
214758 event: TX Off
Send status: OK
Message received: FREE
322121 event: WiFi Off
324341 event: Entering Sleep Mode
ets Jul 29 2019 12:21:46

10

rst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)
configsip: 0, SPIWP:0xee
clk_drv:0x00,q_drv:0x00,d_drv:0x00,cs0_drv:0x00,hd_drv:0x00,wp_drv:0x00
mode:DIO, clock div:2
load:0x3fff0030,len:1156
load:0x40078000,len:11456
ho 0 tail 12 room 4
load:0x40080400,len:2972
entry 0x400805dc
0 event: Boot
398 event: Sensor Reading On
Measured Distance (cm): 405
24845 event: Sensor Reading Off
213552 event: WiFi On
214601 event: TX On
215284 event: TX Off
Send status: OK
Message received: FREE
323162 event: WiFi Off
325380 event: Entering Sleep Mode
ets Jul 29 2019 12:21:46
"""

# Pattern regex per catturare gli eventi e i loro timestamp
event_pattern = re.compile(r"(\d+) event: (.+)")

events = {
    "Boot": [],
    "Sensor Reading On": [],
    "Sensor Reading Off": [],
    "WiFi On": [],
    "TX On": [],
    "TX Off": [],
    "WiFi Off": [],
    "Entering Sleep Mode": []
}

# Analizza i log ed estrae i tempi per ogni evento
for match in event_pattern.finditer(data):
    timestamp, event = int(match.group(1)), match.group(2)
    if event in events:
        events[event].append(timestamp)

# Calcola la media per ogni evento
average_times = {event: int(np.mean(times)) if times else None for event, times in events.items()}

# Stampa i risultati
print("=======================")
for event, avg_time in average_times.items():
    print(f"{event}: {avg_time} µs")
print("=======================")