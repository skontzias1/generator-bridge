# Bill of materials

Prices are typical online prices (USD, late 2026), not quotes. Total ≈ **$25–35** for one bridge, excluding tools.

## Electronics

| # | Qty | Part | Spec / what to search for | ≈ Price | Used in this build | Notes |
|---|---|---|---|---|---|---|
| 1 | 1 | ESP32 devkit | "ESP32-32U development board external antenna 38 pin CP2102" | $6–8 each (often 3-packs) | ESP32-32U 38-pin DevKitC clone, CP2102, 4 MB, u.FL socket | Any ESP32 devkit with GPIO16/17 broken out works. An external-antenna (32U) board helps inside a steel cabinet. |
| 2 | 1 | 2.4 GHz antenna | u.FL (IPEX) lead + antenna; or u.FL-to-SMA bulkhead pigtail + SMA antenna | $3–6 | Came with the board | **Attach before powering** a 32U board (no PCB antenna). |
| 3 | 1 | RS-232 level shifter | "MAX3232 RS232 to TTL module DB9 female" with a 4-pin header VCC/TXD/RXD/GND | $3–6 | MAX3232 module, DB9 female | Must run from 3.3 V. |
| 4 | 1 | DB9 **male** screw-terminal breakout | "DB9 male breakout screw terminal" (solderless) | $3–6 | — (bought separately) | Plugs into the MAX3232's DB9 female. Cable wires 7 and 8 go under screws 2 and 3. Both usually come with hex screw posts that collide: remove one pair. |
| 5 | 1 | Generator cable | "8 pin CPU EPS 12V power extension cable" (male–female) | $5–8 | 8-pin CPU/EPS extension, ~30 cm | Cut in the middle. One of the two plugs fits Accessory Port 1. |
| 6 | 1 pack | Female–female jumper wires | "Dupont jumper wires female female 20 cm" | $5 | Yes | 4 for ESP32↔MAX3232, 2 cut in half for power. |
| 7 | 2 | Small wire nuts (or lever connectors) | 22–18 AWG wire nuts, or WAGO 221-412 | $1 | Small wire nuts | Joins cable wires 1/2 to half-jumpers. No soldering. |

## Case and mounting

| # | Qty | Part | Spec | ≈ Price | Notes |
|---|---|---|---|---|---|
| 8 | ~140 g | PETG filament | Any PETG; printed at 245 °C | $3 | STLs in `case/stl/`. See [case.md](case.md). |
| 9 | 1 | Double-sided mounting tape | 3M VHB, ~50 × 50 mm | $1 | Or zip ties through the four ears. |
| 10 | 4 | Zip ties (optional) | ≤ 5 mm wide | — | Only if mounting by the ears. |

## Optional

| Part | When |
|---|---|
| Fused 12 V-to-USB buck converter | If the port's 5 V can't run the ESP32 reliably (restarts). Wire to the generator battery with an inline fuse. |
| 38-pin ESP32 screw-terminal base | Replaces wire nuts for VIN/GND. The case is **not** sized for one. |
| USB power bank | For the Wi-Fi test in the cabinet before wiring. |

## Tools

- Multimeter with DC volts and continuity beep (any; we used a manual-ranging meter on the 20 V range).
- Wire strippers / side cutters, small flat screwdriver, electrical tape, marker.
- A computer with USB to flash ESPHome the first time (after that, updates go over Wi-Fi).
- A 3D printer for the case (optional).

## Software (free)

| Piece | Where |
|---|---|
| ESPHome | <https://esphome.io> (standalone or the Home Assistant ESPHome app) |
| GenMon Home Assistant app | <https://github.com/jgyates/genmon-ha-addon> |
| GenMon integration | <https://github.com/jgyates/genmon-ha> (via HACS) |
| GenMon (reference, cable pinout) | <https://github.com/jgyates/genmon> |
