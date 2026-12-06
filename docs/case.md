# Case

![Case overview](images/case_overview.png)
![Lid and print layout](images/case_lid_and_print.png)

Snap-fit enclosure: **no screws, no zip ties inside.** Two parts, `case/stl/case_base.stl` and
`case/stl/case_lid.stl`, both already in print orientation.

## Size and fit

- Inside 150 × 100 × 50 mm; outside 153 × 103 × 54 mm, 127 mm across the mounting ears.
- Sized for the **largest published versions** of each part, plus margin. `case/design.py` checks these
  worst-case blocks against the case every time it runs and must print `FIT CHECK PASS`:

| Part | Worst case used (mm) | Typical range |
|---|---|---|
| ESP32 38-pin devkit, pins down, jumper plugs on the pins | PCB 58 × 29.5; 17 below; 5.5 above | 51.5–55 × 25.5–28.5; pin rows 22.86 or 25.4 apart |
| MAX3232 DB9 module + DB9 male screw breakout, plugged together | 104 × 45 × 30 | module 35–40 long; breakout 52–62 × 33–42 × 20–22 |
| Two wire nuts + jumper halves | 40 × 34 × 30 | — |
| Generator cable | 14 mm hole | 6–10 mm bundle |

## How things are held

- **ESP32:** sits on a 12 mm wide, 30 mm tall pedestal between its two pin rows, so the jumper plugs hang down
  either side. Four posts stop sideways movement; the antenna end goes against the antenna wall. A leaf spring in
  the lid presses lightly on the radio module's metal can (clear of the antenna plug and the buttons).
- **MAX3232 + DB9 block:** lies along the long wall, three posts on the open side. A long leaf spring in the lid
  presses it down; it adapts to stacks 18–30 mm tall.
- **Generator cable:** the wall notch plus the lid tongue form a round 14 mm hole. Weave the cable through the
  three posts inside (S-bend) so a pull on the cable doesn't reach the screw terminals.
- **Antenna:** 6.6 mm hole for an SMA bulkhead, or the small notch at the top of the same wall for a thin u.FL lead.
- **Lid:** six hooks click into windows in the walls. To open, press each hook in through its window with a small
  screwdriver and lift.

## Printing

| Setting | Value |
|---|---|
| Material | PETG (heat near the engine; PLA can soften) |
| Nozzle / bed | 245 °C / 80 °C (textured PEI) |
| Layer | 0.2 mm |
| Walls / infill | 3 walls, 15 % infill |
| Supports | None |
| Brim | 10 mm outer brim helps the large flat base stay down |
| Plate | Both parts fit one 256 × 256 mm plate (Bambu A1); slice them separately on smaller beds |
| Time / material | ≈ 8 h 50 min, ≈ 140 g with slow, careful accelerations; faster on default profiles |

Overhangs are only the 1.1 mm hook catches and short bridges over the wall windows and vents. The leaf springs
print at 45°.

## Assembly

1. Push the DB9 screw block into the MAX3232's socket until the frames touch (if both have hex screw posts,
   remove one pair first; the lid spring holds the unlocked plug). Lay the pair along the long wall, screw
   terminals toward the cable hole.
2. Put the ESP32 (jumpers on) onto the pedestal, antenna end against the antenna wall, pins straddling the pedestal.
3. Route the antenna out through the SMA hole or the notch.
4. Lay the generator cable into the wall notch and weave it through the three posts. Wire nuts go in the space
   between the posts and the ESP32.
5. Press the lid on until all six hooks click. The springs should just touch the boards.
6. Mount with a VHB pad on the flat back (clean both surfaces with alcohol) or zip ties through the ears. Keep it
   away from the exhaust side of the engine.

## Changing the design

Edit the parameters at the top of `case/design.py`, then:

```bash
pip install numpy trimesh manifold3d matplotlib
python case/design.py case/stl          # writes the STLs and runs the fit check
python case/render.py docs/images/case_overview.png docs/images/case_lid_and_print.png
```

If your ESP32's pins point **up**, the pedestal design doesn't apply: lower `PED_H` and make sure the jumpers
clear the lid.
