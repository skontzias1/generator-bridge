# Generator Bridge

A ~$25 Wi-Fi bridge that connects a **Generac Evolution** controller's RS-232 accessory port to
[GenMon](https://github.com/jgyates/genmon) (and from there to Home Assistant). An ESP32 running ESPHome
relays the serial port over TCP; a MAX3232 module converts RS-232 to 3.3 V logic. No soldering.

```
Generator ── 8-pin cable ── DB9 screw block ── MAX3232 ── ESP32 ))) Wi-Fi ))) GenMon / Home Assistant
              wire 1 (+5 V) and 2 (GND) also power the ESP32
```

- Firmware: [`esphome/generator-bridge.yaml`](esphome/generator-bridge.yaml) (built-in `uart_tcp`, port 6638, 9600 baud).
- Step-by-step animated guide: [`docs/build-guide.html`](docs/build-guide.html) (open in a browser).
- Snap-fit printed case, no screws: [`case/`](case).

Based on the GenMon project's [cable page](https://github.com/jgyates/genmon/wiki/3.1--Making-a-Cable) and
[gregmac/Genmon-ESP32-Serial-Bridge](https://github.com/gregmac/Genmon-ESP32-Serial-Bridge).
GenMon side: [jgyates/genmon-ha-addon](https://github.com/jgyates/genmon-ha-addon) (Home Assistant app, supports
serial over TCP) and [jgyates/genmon-ha](https://github.com/jgyates/genmon-ha) (integration).

> ⚠️ You work inside a generator that can start by itself. Set it to **OFF** and pull the controller fuse before
> touching anything; house-power wiring in the cabinet stays live. Touch only Accessory Port 1. When done,
> put the fuse back and set **AUTO**, or it will not start in an outage. Use at your own risk.

## Parts

| Part | Used in this build | Notes |
|---|---|---|
| ESP32 devkit | ESP32-32U 38-pin DevKitC clone, CP2102, 4 MB, u.FL socket + external antenna | Any ESP32 devkit with GPIO16/17 works. The case is sized for 38-pin boards up to 58 × 29.5 mm. |
| RS-232 level shifter | MAX3232 module with DB9 **female** socket and 4-pin header (VCC/TXD/RXD/GND) | Powered from the ESP32's 3V3 pin. |
| Generator cable | 8-pin CPU/EPS 12 V power **extension** cable, cut in the middle | One of the two plugs fits Accessory Port 1 (we had to trim an extra latch clip). |
| DB9 **male** screw-terminal breakout | Generic | Plugs into the MAX3232 socket; wires 7 and 8 go under its screws 2 and 3. |
| Female-female jumper wires | 4 for ESP32↔MAX3232, 2 cut in half for power | |
| Small wire nuts (or lever connectors) | Wire nuts | Join cable wires 1/2 to half-jumpers. No soldering. |
| Multimeter, electrical tape | Any DC-volt meter | Check the port before connecting. |
| Optional | u.FL-to-SMA bulkhead pigtail, 3M VHB pad, PETG for the case | |

## Wiring

| From | To | Why |
|---|---|---|
| ESP32 **3V3** | MAX3232 VCC | Never VIN/5V: the module's logic must be 3.3 V for the ESP32 |
| ESP32 GND | MAX3232 GND | |
| ESP32 **GPIO17** (TX2 / D17) | MAX3232 RXD | ESP32 transmits |
| ESP32 **GPIO16** (RX2 / D16) | MAX3232 TXD | ESP32 receives |
| Cable wire **1** (+5 V) | ESP32 **VIN** (or 5V) | Powers the bridge from the port |
| Cable wire **2** (GND) | ESP32 GND | |
| Cable wire **7** (controller RX) | DB9 screw **2** | |
| Cable wire **8** (controller TX) | DB9 screw **3** | Swap 2/3 if there is no data (see Troubleshooting) |
| Cable wires 3–6 | Tape off | Unused |

Wire numbers are the plug's cavity numbers (look at the plug face, latch up: top row 5 6 7 8, bottom row 1 2 3 4).
Labels on ESP32 boards vary (`5V` vs `VIN`, `17` vs `TX2` vs `D17`): **go by the labels printed on your board.**

## Build, step by step

1. **Flash the ESP32** (indoors, USB). Antenna on before power. Copy `esphome/secrets.yaml.example` to
   `esphome/secrets.yaml`, fill it in, set `genmon_host` in the YAML to the IP of the machine running GenMon, then
   `esphome run esphome/generator-bridge.yaml`. Give the bridge a DHCP reservation.
2. **Wi-Fi test at the generator.** Power the ESP32 from a USB power bank inside the closed cabinet and read the
   `WiFi Signal` sensor. Aim for −75 dBm or stronger.
3. **Four jumpers** ESP32↔MAX3232 (table above).
4. **Echo test** (indoors, USB power). Plug the DB9 screw block into the MAX3232, put a short wire between screws
   2 and 3, add your PC's IP to `allowed_ips` temporarily, then `nc <bridge-ip> 6638` and type: text should echo back.
   Remove the short wire and the PC IP afterwards.
5. **Make the cable.** Cut the extension cable in the middle; keep both halves (the plugs differ, only one fits).
   Identify wires 1, 2, 7, 8 with a continuity (beep) test, number them with tape, tape off the rest, strip 6 mm.
6. **Make it safe.** Controller to OFF, pull the controller fuse (7.5 A on ours; check your manual).
7. **Swap the plugs.** Unplug whatever is in Accessory Port 1 (e.g. a Mobile Link harness; this ends its cloud
   monitoring), plug your cable in until it clicks, fuse back in.
8. **Measure before connecting** (black probe on battery −, DC volts): see the readings below. Stop if they differ.
9. **Final wiring, fuse out.** Wires 1/2: cut a jumper in half, strip 15 mm, fold the thin end double, twist with the
   cable wire, wire nut, tug-test, tape; female ends onto VIN and GND. Wires 7/8 under DB9 screws 2/3. Fuse in.
10. **GenMon.** Point GenMon's serial-over-TCP setting at `<bridge-ip>:6638` and confirm it identifies the controller.
11. **Finish.** Case on, mount away from the exhaust side, lid closed, controller to **AUTO**, green Ready light.

## Measured port readings (Evolution controller, generator OFF, fuse in)

| Wire | Expected | Measured |
|---|---|---|
| 1 (+5 V) | about +5 V | **+3.5 V**; still ran the ESP32 via VIN |
| 2 (GND) | 0 V | 0 V |
| 7 (controller RX) | about 0 V | 0 V |
| 8 (controller TX) | −5 to −10 V (RS-232 idle) | −5 V |

Wi-Fi in the closed steel cabinet: −69 dBm on a power bank; −79 to −81 dBm once powered from the port
(external antenna inside the case). If yours restarts or drops out, see Troubleshooting.

## Troubleshooting

| Symptom | Fix |
|---|---|
| Weak or no Wi-Fi | Antenna lead clicked onto the u.FL socket? Route the antenna outside the case (SMA bulkhead). |
| ESP32 light off | Recheck wires 1/2 and their wire nuts. VIN to GND should read 3.5–5 V. |
| ESP32 keeps restarting | Port power too weak. Use a fused 12 V-to-USB adapter on the generator battery instead of wire 1. |
| Online, no generator data | Fuse out, swap the wires on DB9 screws 2 and 3. Check TXD/RXD on the MAX3232 are not swapped. |
| Garbled echo, `0x00`/`0xFF` junk | RX jumper not on GPIO16: a floating pin picks up crosstalk. |
| Echo works only when you hold the wire | Poor contact. Use the screw block; a paperclip in the bare DB9 socket does not hold. |
| Errors only when the engine runs | Loose screw or plug; re-tighten. |
| Undo everything | Fuse out, unplug your cable, plug the original harness back in, fuse in, AUTO. |

## Lessons learned

- **Make a parts list first.** The first guide had none; the DB9 screw block was missed and stalled the build.
- **The two halves of a cut extension cable have different plugs** (one has a double latch). Only one fits the
  port; keep both until you've tried. Trimming an extra latch clip was needed on ours.
- **Paperclips or bare wires in a DB9 socket don't hold contact.** Buy the screw-terminal breakout.
- **Check pin labels on your actual board.** Ours printed `VIN`, `TX2`/`RX2`, `D18`-style names and had 3V3 on the
  opposite side from the reference drawing.
- **Measure the port first.** "+5 V" read +3.5 V on ours. It still powered the ESP32, but Wi-Fi was weaker than on
  a power bank.
- **Prove the data path on the bench** with the echo test before going to the generator.

## Case

`case/design.py` builds a snap-fit enclosure (no screws, no zip ties inside) and runs a fit check against the
largest published sizes of each part. Print both STLs flat in PETG, no supports.

![Case](docs/images/case_overview.png)

- ESP32 sits on a pedestal between its pin rows (pins down, jumpers either side); a leaf spring in the lid
  presses its radio module. The MAX3232 + DB9 block lies along one wall under a second leaf spring.
- Generator cable: 14 mm hole (wall notch + lid tongue) and an S-bend through three posts as strain relief.
- Antenna: 6.6 mm SMA bulkhead hole, or a notch for a thin u.FL lead.
- Lid: six snap hooks; release by pressing each hook through its window with a small screwdriver.
- Mount: flat back for a VHB pad, or zip ties through the four ears.
- Inside 150 × 100 × 50 mm; about 140 g PETG. Change sizes at the top of `design.py` and re-run.

## License

Code (ESPHome YAML, CAD scripts): MIT, see [LICENSE](LICENSE).
Documentation, build guide, images and STL files: CC BY 4.0, see [LICENSE-docs.md](LICENSE-docs.md).
Not affiliated with Generac. Generac, Evolution and Mobile Link are trademarks of their owners.
