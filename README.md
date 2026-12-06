# Generator Bridge

**Turn a Generac standby generator into a Home Assistant device, for about $25 and no soldering.**

A small ESP32 box plugs into the Generac **Evolution** controller's Accessory Port, takes its power from that port,
and relays the controller's RS-232 serial line over Wi-Fi. [GenMon](https://github.com/jgyates/genmon) reads it
and the [genmon-ha](https://github.com/jgyates/genmon-ha) integration exposes everything to Home Assistant:

- **Is it running? Is the power out?** Generator Running, System In Outage, Utility Power Present, Transfer To Generator
- **Health:** Battery Voltage, Utility Voltage, Output Voltage/Frequency, RPM, Active Alarms, Switch In Auto
- **Upkeep:** Total Run Hours, oil/air filter/spark plug/battery service due, exercise schedule
- **Alerts** you build on top: outage + generator running, generator failed to start, controller alarm, left out
  of AUTO, weak battery, bridge offline

It replaces (or stands in for) a cloud monitor such as Mobile Link: local only, no subscription.

![Architecture](docs/images/architecture.svg)

| | |
|---|---|
| ![Overview](docs/images/steps/00-what-you-are-building.svg) | ![Case](docs/images/case_overview.png) |

## Contents

| Path | What |
|---|---|
| [`docs/bill-of-materials.md`](docs/bill-of-materials.md) | Parts, prices, what we used, tools |
| [`docs/build-steps.md`](docs/build-steps.md) | Step-by-step build with pictures |
| [`docs/build-guide.html`](docs/build-guide.html) | Same steps, animated (download and open in a browser) |
| [`docs/home-assistant.md`](docs/home-assistant.md) | GenMon app + integration setup, entity list, safety settings, example alerts |
| [`docs/case.md`](docs/case.md) | Snap-fit printed case: fit, printing, assembly |
| [`esphome/`](esphome) | ESPHome config (`uart_tcp` serial server, port 6638) + secrets template |
| [`case/`](case) | Parametric case CAD (Python) and STLs |

## How it works

- The controller's Accessory Port 1 is an 8-pin socket (same shape as a PC "CPU/EPS 12 V" plug). Pin 1 gives
  +5 V, pin 2 ground, pins 7/8 are RS-232 receive/transmit (pinout from GenMon's
  [cable page](https://github.com/jgyates/genmon/wiki/3.1--Making-a-Cable)).
- A MAX3232 module converts RS-232 (±5–10 V) to the ESP32's 3.3 V logic.
- The ESP32 runs ESPHome's built-in `uart_tcp` server: a raw TCP socket on port 6638 at 9600 baud. It has no
  generator logic; only your GenMon host may connect (`allowed_ips`).
- GenMon (as a Home Assistant app) uses "serial over TCP" to talk Modbus to the controller, decodes it, and pushes
  entities to Home Assistant through the genmon-ha integration.

Inspired by [gregmac/Genmon-ESP32-Serial-Bridge](https://github.com/gregmac/Genmon-ESP32-Serial-Bridge) and the
ESPHome example in [skipfire/genmon-addon](https://github.com/skipfire/genmon-addon/tree/main/ESP32); this version
adds a solderless build, port-power, a printable case and a beginner guide.

> ⚠️ **Safety.** You work inside a generator that can start by itself. Set the controller to **OFF** and pull its fuse
> before touching anything; house-power wiring in the cabinet stays live, so touch only Accessory Port 1. Finish in
> **AUTO**, or it won't start in an outage. Keep the engine Start/Stop/Transfer buttons disabled in Home Assistant
> unless you really want remote control. Use at your own risk; not affiliated with or endorsed by Generac.

## Project status

| Item | Status |
|---|---|
| ESPHome firmware, Wi-Fi, Home Assistant device | Working |
| Serial path ESP32 → MAX3232 → DB9 (loopback echo over TCP) | Passed |
| Bridge powered from the controller's port | Working (port read +3.5 V, ESP32 runs) |
| Wi-Fi from inside the closed cabinet | −69 dBm on a power bank; −79 to −81 dBm on port power |
| GenMon reading the controller end to end | **Working** (Evolution, air-cooled; 0 CRC errors) |
| Printed case | Printed and installed |

## Parts (summary)

ESP32 devkit with external antenna · MAX3232 RS-232 module (DB9 female) · DB9 male screw-terminal breakout ·
8-pin CPU/EPS extension cable · female jumpers · 2 small wire nuts · optional printed case + VHB tape.
Full list with prices: [bill of materials](docs/bill-of-materials.md).

## Wiring

![Final wiring](docs/images/steps/09-final-wiring-fuse-out.svg)

| From | To | Why |
|---|---|---|
| ESP32 **3V3** | MAX3232 VCC | Never VIN/5V: the module's logic must match the ESP32's 3.3 V |
| ESP32 GND | MAX3232 GND | |
| ESP32 **GPIO17** (TX2 / D17) | MAX3232 TXD | ESP32 transmits (our module; see note) |
| ESP32 **GPIO16** (RX2 / D16) | MAX3232 RXD | ESP32 receives |
| Cable wire **1** (+5 V) | ESP32 **VIN** (or 5V) | Powers the bridge from the port |
| Cable wire **2** (GND) | ESP32 GND | |
| Cable wire **7** (controller RX) | DB9 screw **2** | |
| Cable wire **8** (controller TX) | DB9 screw **3** | Swap 2/3 if there is no data |
| Cable wires 3–6 | Tape off | Unused |

Wire numbers are the plug's cavity numbers (plug face, latch up: top row 5 6 7 8, bottom row 1 2 3 4).
Labels on ESP32 boards vary (`5V`/`VIN`, `17`/`TX2`/`D17`): **go by the labels printed on your board.**
MAX3232 modules vary too: ours labels its pins by what to connect (TX2 → TXD). If the echo test gets nothing
back, swap the two data jumpers.

## Quick start

1. Copy `esphome/secrets.yaml.example` → `esphome/secrets.yaml`, fill it in, set `genmon_host` in
   `esphome/generator-bridge.yaml`, flash with `esphome run esphome/generator-bridge.yaml`.
2. Wire and test on the bench (jumpers + echo test), make the cable, measure the port, connect:
   [build steps](docs/build-steps.md).
3. Install GenMon + genmon-ha, point GenMon at `<bridge-ip>:6638`, disable the engine control buttons:
   [Home Assistant setup](docs/home-assistant.md).
4. Print the case and mount it: [case](docs/case.md).

## Measured port readings (Evolution controller, generator OFF, fuse in)

| Wire | Expected | Measured |
|---|---|---|
| 1 (+5 V) | about +5 V | **+3.5 V**; still ran the ESP32 via VIN |
| 2 (GND) | 0 V | 0 V |
| 7 (controller RX) | about 0 V | 0 V |
| 8 (controller TX) | −5 to −10 V (RS-232 idle) | −5 V |

## Troubleshooting

| Symptom | Fix |
|---|---|
| Weak or no Wi-Fi | Antenna clicked onto the u.FL socket? Route the antenna outside the case (SMA bulkhead). |
| ESP32 light off | Recheck wires 1/2 and their wire nuts. VIN to GND should read 3.5–5 V. |
| ESP32 keeps restarting | Port power too weak. Use a fused 12 V-to-USB adapter on the generator battery instead of wire 1. |
| Online, no generator data | First run the echo test (short screws 2–3). No echo: swap the TXD/RXD jumpers, check the DB9 plug is fully seated. Echo OK: swap the wires on DB9 screws 2 and 3. |
| GenMon can't connect | `genmon_host` must be the GenMon host's IP; only one client at a time; port 6638. |
| Garbled echo, `0x00`/`0xFF` junk | RX jumper not on GPIO16: a floating pin picks up crosstalk. |
| Echo works only when you hold the wire | Poor contact. Use the screw block; a paperclip in a bare DB9 socket doesn't hold. |
| Errors only when the engine runs | Loose screw or plug; re-tighten. |
| Logbook flooded by GenMon | Disable the clock/uptime sensors ([details](docs/home-assistant.md#recommended-right-after-setup)). |
| Undo everything | Fuse out, unplug your cable, plug the original harness back in, fuse in, AUTO. |

## Lessons learned

- **Make a parts list first.** Our first guide had none; the DB9 screw block was missed and stalled the build.
- **The two halves of a cut extension cable have different plugs** (one has a double latch). Only one fits the
  port; keep both until you've tried. We had to trim an extra latch clip.
- **Paperclips or bare wires in a DB9 socket don't hold contact.** Buy the screw-terminal breakout.
- **Two DB9s with hex screw posts won't mate.** The posts collide and the plug stops short with the pins barely
  touching. Unscrew one connector's posts; hold the pair with the case or a zip tie.
- **MAX3232 TXD/RXD labels are not standard.** Ours needed TX2 → TXD, RX2 → RXD. One lucky echo in the wrong
  direction cost us a day; require 3 clean echoes in a row.
- **Test the bridge side before blaming the generator.** A paperclip on screws 2–3 splits the fault in half.
- **The controller's utility sense can blip** (0 V for 6 s while we worked in the cabinet). Put a minimum outage
  length on any "power restored" alert.
- **Check pin labels on your actual board.** Ours printed `VIN`, `TX2`/`RX2` and `D18`-style names, with 3V3 on
  the opposite side from the reference drawing.
- **Measure the port first.** "+5 V" read +3.5 V on ours. It still powered the ESP32, but Wi-Fi was weaker than
  on a power bank.
- **Prove the data path on the bench** with the echo test before going to the generator.
- **Disable the engine control buttons** as soon as the integration creates them.

## License

Code (ESPHome YAML, CAD scripts): MIT, see [LICENSE](LICENSE).
Documentation, build guide, images and STL files: CC BY 4.0, see [LICENSE-docs.md](LICENSE-docs.md).
Generac, Evolution and Mobile Link are trademarks of Generac Power Systems; this project is not affiliated with them.
