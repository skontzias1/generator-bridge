# Build, step by step

The same steps as an animated page: download [build-guide.html](build-guide.html) and open it in a browser
(arrow keys step through). Allow about 2 hours, plus printing.

> ⚠️ The generator can start by itself. Before touching anything inside: controller to **OFF**, controller fuse
> **out**. House-power wiring in the cabinet stays live: touch only Accessory Port 1. Finish in **AUTO**.

![Overview](images/steps/00-what-you-are-building.svg)

## Indoors

### 1. Flash the ESP32

![Flash](images/steps/01-load-the-software.svg)

- Clip the antenna on first (a 32U board has no PCB antenna).
- Copy `esphome/secrets.yaml.example` to `esphome/secrets.yaml` and fill it in. Set `genmon_host` in
  `generator-bridge.yaml` to your GenMon host's IP.
- `esphome run esphome/generator-bridge.yaml` with the board on USB. Later updates go over Wi-Fi.
- Reserve its IP in your router and add it to Home Assistant (ESPHome integration).

### 2. Wi-Fi test, lid closed (at the generator)

![Wi-Fi test](images/steps/02-wi-fi-test-lid-closed.svg)

- Run the ESP32 from a USB power bank inside the cabinet, close the lid, wait a minute, read **WiFi Signal**.
- Aim for −75 dBm or stronger. Weaker: move the antenna, or route it outside the case.

### 3. Four jumper wires

![Jumpers](images/steps/03-four-jumper-wires.svg)

| ESP32 | MAX3232 |
|---|---|
| 3V3 | VCC (**never** VIN/5V) |
| GND | GND |
| GPIO17 (TX2 / D17) | TXD |
| GPIO16 (RX2 / D16) | RXD |

Go by the labels printed on your board; positions differ between boards. MAX3232 modules don't agree on what
"TXD"/"RXD" mean: ours names the ESP32 pin to connect (TX2 → TXD). If the echo test gets nothing back, swap
the two data jumpers and try again.

### 4. Echo test

![Echo test](images/steps/04-echo-test.svg)

- Push the DB9 screw block into the MAX3232 socket until the frames touch. If both connectors have hex screw
  posts, they hit each other and the plug never seats: unscrew the posts on one of them first.
- Short wire from screw 2 to screw 3, both screws tight.
- Temporarily add your computer's IP to `allowed_ips`, re-flash, then `nc <bridge-ip> 6638` and type.
  Each line should come straight back.
- Nothing back at all: swap the TXD/RXD jumpers at the module.
- Garbage (`0x00`/`0xFF`) or fragments: the RX jumper isn't on GPIO16, or the contact is poor.
- Pass means 3 of 3 clean echoes in a row. One lucky echo isn't a pass: ours "passed" once in the wrong direction.
- Remove the short wire and your computer's IP afterwards. Tape-label TXD/RXD so they stay as tested.

### 5. Make the cable

![Cable](images/steps/05-make-the-cable.svg)

- Cut the extension cable in the **middle** and keep both halves: the plugs differ and only one fits the port.
- Plug face, latch up: top row 5 6 7 8, bottom row 1 2 3 4. Find wires **1, 2, 7, 8** with a continuity beep,
  number them with tape, tape off 3–6. Strip 6 mm.

## At the generator

### 6. Make it safe

![Safe](images/steps/06-make-it-safe.svg)

Controller to **OFF**, then pull the controller fuse (7.5 A on ours; check your manual).

### 7. Swap the plugs

![Port](images/steps/07-swap-the-plugs.svg)

Unplug whatever is in **Accessory Port 1** (for example a Mobile Link harness; that ends its cloud monitoring),
tape it aside, plug your cable in until it clicks. You may need to trim an extra latch clip. Fuse back in.

### 8. Measure before connecting

![Measure](images/steps/08-measure-before-connecting.svg)

Black probe on battery −, meter on DC volts:

| Wire | Expect | Measured on ours |
|---|---|---|
| 1 | about +5 V | +3.5 V (still ran the ESP32) |
| 2 | 0 V | 0 V |
| 7 | about 0 V | 0 V |
| 8 | −5 to −10 V | −5 V |

Anything else: stop and recheck the pinout.

### 9. Final wiring (fuse out)

![Final wiring](images/steps/09-final-wiring-fuse-out.svg)

- Wires 1 and 2: cut a female jumper in half, strip 15 mm, fold the thin end double, twist with the cable wire,
  wire nut, tug-test, tape. Female ends onto **VIN** (1) and **GND** (2).
- Wire 7 under DB9 screw **2**, wire 8 under screw **3**. Tug each.
- Fuse back in. The ESP32 should come online in Home Assistant within a minute.

### 10. Finish

![Finish](images/steps/10-finish.svg)

- Point GenMon at `<bridge-ip>:6638` ([home-assistant.md](home-assistant.md)) and check it identifies the controller.
- Boards into the case ([case.md](case.md)), lid on, mount it away from the exhaust side.
- Controller to **AUTO**; the green Ready light should be on. Close the cabinet.
