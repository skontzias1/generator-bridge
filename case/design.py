"""Generator Bridge case v3: snap-fit lid, no screws, no zip ties inside.
Run: python design.py [out_dir]   (needs numpy, trimesh, manifold3d)
Writes case_base.stl and case_lid.stl in print orientation (flat, no supports),
then runs the fit check: worst-case (largest published) stand-ins for every part must not touch the case.

Holding the parts (no hardware):
  ESP32 devkit (header pins DOWN, female jumpers on them): sits on a 12 mm wide pedestal between its two pin
    rows, four guide posts stop it sliding sideways, antenna end against the +X wall; a 45-degree leaf spring
    in the lid presses on the radio module's metal can.
  MAX3232 module + DB9 male screw breakout (plugged together): lies on the floor along the -Y wall, three side
    posts on the other side, a long leaf spring in the lid presses it down (works for 18-30 mm tall stacks).
  Generator cable: enters through a round hole formed by the wall notch + lid tongue, then weaves through
    three posts (S-bend strain relief; no tie needed).
  Lid: six snap hooks on the lid lip click into windows in the walls. Release: press each hook in through its
    window with a small screwdriver.
  Mounting: flat back for a 3M VHB pad, plus four ears with zip-tie slots.
"""
import sys, os, numpy as np, trimesh
from manifold3d import Manifold

# ---- worst-case part envelopes (mm), largest published variants + margin ----
ESP_L, ESP_W = 58.0, 29.5        # 38-pin DevKitC-32U clones: 51.5-55 x 25.5-28.5
ESP_TOP = 5.5                    # tallest item above the PCB (module can 3.2, u.FL plug + lead bend)
DUPONT = 17.0                    # female jumper housing + pin below the PCB (2.5 header + 14 housing)
ROW_SPAN = (22.86, 25.4)         # header row spacing range (0.9" and 1.0" boards)
MAX_L, MAX_W, MAX_H = 104.0, 45.0, 30.0   # MAX3232 DB9 module (~35-40) + DB9 male screw breakout (52-62) mated
NUTS = (40.0, 34.0, 30.0)        # two small wire nuts + jumper halves + slack
CABLE_D = 14.0                   # cable hole (cut 8-pin EPS extension, 4 used wires: 6-10 mm bundle)

# ---- case ----
IX, IY, IZ = 150.0, 100.0, 50.0  # inside
WALL, FLOOR, LID = 1.6, 2.4, 1.6
FIT = 0.3                        # lip clearance per side
LIP_T, LIP_H = 1.6, 12.0         # lid lip (also the snap tabs)
TAB_W, SLIT = 10.0, 1.0          # snap tab width, slit each side
BUMP, CATCH, RAMP = 1.1, 8.5, 3.5   # hook: protrusion past the lip, catch face depth below the lid, lead-in length
PED_H, PED_W, PED_X = 30.0, 12.0, (108.0, 140.0)   # ESP32 pedestal (top = PCB underside)
EAR_X, EAR_OUT, EAR_T = 18.0, 12.0, 3.0
TIE_SLOT = (5.6, 2.6)            # zip tie slot in each ear (along wall, out from wall)
SMA_D, SMA_Z, SMA_DY = 6.6, 20.0, 20.0   # SMA bulkhead hole in +X wall, offset from the ESP32 centreline
UFL_NOTCH = (5.0, 4.0)           # notch at the top of the +X wall for a thin antenna lead (w, depth)

OX, OY, OZ = IX + 2 * WALL, IY + 2 * WALL, FLOOR + IZ
YA = WALL + MAX_W / 2 + 1.0      # MAX row centreline (along -Y wall)
YB = WALL + IY - 25.0            # ESP32 / cable row centreline
ZC = FLOOR + 12.0                # cable hole centre height

def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
def cyl_z(cx, cy, d, z0, z1, n=48):
    return Manifold.cylinder(z1 - z0, d / 2, d / 2, n).translate([cx, cy, z0])
def cyl_x(x0, x1, cy, cz, d):
    return Manifold.cylinder(x1 - x0, d / 2, d / 2, 48).rotate([0, 90, 0]).translate([x0, cy, cz])
def ix(x): return WALL + x            # inside X coordinate -> world

def snap_sites():
    """(wall, position along wall) for the six hooks"""
    return [("-y", ix(IX * .25)), ("-y", ix(IX * .75)), ("+y", ix(IX * .25)), ("+y", ix(IX * .75)), ("-x", YA), ("+x", YA)]

def window(side, p):
    z0, z1 = OZ - CATCH - RAMP - 0.5, OZ - CATCH + 0.2
    w = TAB_W + 1.0
    if side == "-y": return box(p - w / 2, p + w / 2, -1, WALL + 0.01, z0, z1)
    if side == "+y": return box(p - w / 2, p + w / 2, OY - WALL - 0.01, OY + 1, z0, z1)
    if side == "-x": return box(-1, WALL + 0.01, p - w / 2, p + w / 2, z0, z1)
    return box(OX - WALL - 0.01, OX + 1, p - w / 2, p + w / 2, z0, z1)

def leaf(xr, y, w, L, t, dirx, pad_h):
    """45-degree leaf spring hanging from the lid underside (assembled orientation), root at x=xr, tip toward dirx.
    Returns (solid, pad bottom z, tip x)."""
    s = Manifold.cube([L + 2, w, t]).translate([-2, -w / 2, 0])
    s = s.rotate([0, 45, 0])                            # descends as x grows
    if dirx < 0: s = s.mirror([1, 0, 0])
    s = s.translate([xr, y, OZ + 1.0]) ^ box(-50, OX + 50, -50, OY + 50, OZ - 80, OZ + LID - 0.05)   # stays inside the lid plate
    d = L / np.sqrt(2)
    tipx = xr + dirx * d
    # pad: wedge under the leaf tip (its upper face lies on the leaf, so it prints without overhang)
    from manifold3d import CrossSection
    zt = OZ + 1.0 - d                                     # leaf underside at the tip (approx.)
    W = 12.0
    prof = [[0, zt - pad_h], [W, zt - pad_h], [W, zt + 1.5], [0, zt + W + 1.5]]   # x measured back from the tip
    pad = Manifold.extrude(CrossSection([prof]), w).rotate([90, 0, 0]).translate([0, y + w / 2, 0])
    pad = pad.mirror([1, 0, 0]).translate([tipx, 0, 0]) if dirx > 0 else pad.translate([tipx, 0, 0])
    return s + pad, OZ + 1.0 - d - pad_h, tipx

# leaf springs (shared by lid() and fit_check())
ESP_X1 = ix(IX)                                     # antenna end of the ESP32 against the +X wall
ESP_PCB_Z = FLOOR + PED_H
ESP_CAN_Z = ESP_PCB_Z + 1.6 + 3.2                   # top of the module can
def esp_leaf():  # pad free 1.5 mm below the can top; can centre ~10-12 mm from the board's antenna end
    L = (OZ + 1.0 - (ESP_CAN_Z - 1.5) - 2.0) * np.sqrt(2)
    return leaf(ESP_X1 - 13 - L / np.sqrt(2), YB, 8.0, L, 1.4, 1, 2.0)
MAX_PAD_FREE = FLOOR + 15.0                         # stacks 18-30 mm tall get 3-15 mm of preload
def max_leaf():
    L = (OZ + 1.0 - MAX_PAD_FREE - 2.0) * np.sqrt(2)
    return leaf(ix(28) + L / np.sqrt(2), YA, 12.0, L, 1.4, -1, 2.0)

def base():
    m = box(0, OX, 0, OY, 0, OZ) - box(WALL, OX - WALL, WALL, OY - WALL, FLOOR, OZ + 1)
    # ears with zip-tie slots, flush with the floor underside (flat back for VHB)
    for sy in (-1, 1):
        for xc in (ix(IX * .2), ix(IX * .8)):
            y0, y1 = (-EAR_OUT, 0.01) if sy < 0 else (OY - 0.01, OY + EAR_OUT)
            m += box(xc - EAR_X / 2, xc + EAR_X / 2, y0, y1, 0, EAR_T)
            yc = -EAR_OUT / 2 - 1 if sy < 0 else OY + EAR_OUT / 2 + 1
            m -= box(xc - TIE_SLOT[0] / 2, xc + TIE_SLOT[0] / 2, yc - TIE_SLOT[1] / 2, yc + TIE_SLOT[1] / 2, -1, EAR_T + 1)
    # snap windows
    for s, p in snap_sites():
        m -= window(s, p)
    # cable hole: U-notch from the top of the -X wall (the lid tongue closes it to a round hole)
    m -= box(-1, WALL + 1, YB - CABLE_D / 2, YB + CABLE_D / 2, ZC, OZ + 1) + cyl_x(-1, WALL + 1, YB, ZC, CABLE_D)
    # S-bend strain relief posts
    for k, (x, dy) in enumerate(((14, 8.5), (30, -8.5), (46, 8.5))):
        m += cyl_z(ix(x), YB + dy, 7.0, FLOOR - 0.01, FLOOR + 26)
    # ESP32 pedestal + guide posts
    m += box(ix(PED_X[0]), ix(PED_X[1]), YB - PED_W / 2, YB + PED_W / 2, FLOOR - 0.01, ESP_PCB_Z)
    for x in (ix(104), ix(141)):
        for sy in (-1, 1):
            yc = YB + sy * (ESP_W / 2 + 0.6 + 1.5)
            m += box(x - 1.5, x + 1.5, yc - 1.5, yc + 1.5, FLOOR - 0.01, ESP_PCB_Z + 1.6 + 3.0)
    # MAX3232 side posts (the -Y wall is the other side)
    for x in (12, 50, 88):
        yc = WALL + MAX_W + 1.0 + 1.5
        m += box(ix(x) - 1.5, ix(x) + 1.5, yc - 1.5, yc + 1.5, FLOOR - 0.01, FLOOR + 12)
    # SMA bulkhead hole and thin-lead notch in the +X wall
    m -= cyl_x(OX - WALL - 1, OX + 1, YB - SMA_DY, FLOOR + SMA_Z, SMA_D)
    m -= box(OX - WALL - 1, OX + 1, YB + 6 - UFL_NOTCH[0] / 2, YB + 6 + UFL_NOTCH[0] / 2, OZ - UFL_NOTCH[1], OZ + 1)
    # vents: vertical slots in both long walls, below the lip; drain holes in the floor corners
    for x in np.linspace(ix(40), ix(110), 6):
        for y0, y1 in ((-1, WALL + 1), (OY - WALL - 1, OY + 1)):
            m -= box(x - 1.0, x + 1.0, y0, y1, FLOOR + 14, FLOOR + 30)
    for x, y in ((ix(6), WALL + 6), (ix(IX - 6), WALL + 6), (ix(IX - 6), OY - WALL - 6)):
        m -= cyl_z(x, y, 3.0, -1, FLOOR + 1, 24)
    return m

def lid(assembled=False):
    """Built in the assembled position (plate on top of the walls, lip pointing down), then flipped to print plate-down."""
    m = box(0, OX, 0, OY, OZ, OZ + LID)
    a = WALL + FIT
    lip = box(a, OX - a, a, OY - a, OZ - LIP_H, OZ + 0.01) - box(a + LIP_T, OX - a - LIP_T, a + LIP_T, OY - a - LIP_T, OZ - LIP_H - 1, OZ + 1)
    # slits that free each snap tab, and the hook bump on each tab
    for s, p in snap_sites():
        for d in (-1, 1):
            c = p + d * (TAB_W / 2 + SLIT / 2)
            if s in ("-y", "+y"): lip -= box(c - SLIT / 2, c + SLIT / 2, -1, OY + 1, OZ - LIP_H - 1, OZ - 0.6)
            else: lip -= box(-1, OX + 1, c - SLIT / 2, c + SLIT / 2, OZ - LIP_H - 1, OZ - 0.6)
        zt, zc = OZ - CATCH - RAMP, OZ - CATCH            # ramp from the tip (zero) up to the catch face (full)
        prof = [[0, zt], [BUMP, zc], [BUMP, zc + 0.01], [0, zc + 0.01]]
        from manifold3d import CrossSection
        wedge = Manifold.extrude(CrossSection([prof]), TAB_W)   # x = outward, y = z, extruded along local z
        if s == "-y":  b = wedge.rotate([90, 0, 0]).rotate([0, 0, -90]).translate([p - TAB_W / 2, a, 0])
        elif s == "+y": b = wedge.rotate([90, 0, 0]).rotate([0, 0, 90]).translate([p + TAB_W / 2, OY - a, 0])
        elif s == "-x": b = wedge.rotate([90, 0, 0]).rotate([0, 0, 180]).translate([a, p - TAB_W / 2, 0])
        else:          b = wedge.rotate([90, 0, 0]).translate([OX - a, p + TAB_W / 2, 0])
        lip += b
    # gaps in the lip for the cable tongue and the antenna lead notch
    lip -= box(-1, a + LIP_T + 1, YB - CABLE_D / 2 - 1, YB + CABLE_D / 2 + 1, OZ - LIP_H - 1, OZ + 1)
    lip -= box(OX - a - LIP_T - 1, OX + 1, YB + 6 - UFL_NOTCH[0] / 2 - 0.5, YB + 6 + UFL_NOTCH[0] / 2 + 0.5, OZ - LIP_H - 1, OZ + 1)
    m += lip
    # tongue that closes the cable notch down to a round hole
    t = box(0.05, WALL - 0.05, YB - CABLE_D / 2 + 0.2, YB + CABLE_D / 2 - 0.2, ZC, OZ + 0.01) - cyl_x(-1, WALL + 1, YB, ZC, CABLE_D)
    m += t
    m += esp_leaf()[0] + max_leaf()[0]
    if assembled: return m
    return m.rotate([180, 0, 0]).translate([0, OY, OZ + LID])

def to_mesh(m):
    g = m.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)

def stand_ins():
    """Worst-case envelopes in the assembled position (for the fit check and pictures)."""
    p = {}
    x0 = ESP_X1 - ESP_L
    pcb = box(x0, ESP_X1, YB - ESP_W / 2, YB + ESP_W / 2, ESP_PCB_Z, ESP_PCB_Z + 1.6)
    top = box(ESP_X1 - 20, ESP_X1, YB - 9, YB + 9, ESP_PCB_Z + 1.6, ESP_PCB_Z + 1.6 + 3.2)       # module can
    top += box(x0 + 8, ESP_X1 - 20, YB - 12, YB + 12, ESP_PCB_Z + 1.6, ESP_PCB_Z + 1.6 + ESP_TOP - 2)  # other parts
    top += box(ESP_X1 - 4, ESP_X1, YB + 5, YB + 9, ESP_PCB_Z + 1.6, ESP_PCB_Z + 1.6 + ESP_TOP)       # u.FL plug
    under = None
    for span in ROW_SPAN:
        for sy in (-1, 1):
            r = box(x0 + 1, ESP_X1 - 1, YB + sy * span / 2 - 1.3, YB + sy * span / 2 + 1.3, ESP_PCB_Z - DUPONT, ESP_PCB_Z)
            under = r if under is None else under + r
    p["esp32"] = pcb + top + under
    p["max3232"] = box(ix(1), ix(1 + MAX_L), WALL + 0.5, WALL + 0.5 + MAX_W, FLOOR, FLOOR + MAX_H)
    p["nuts"] = box(ix(52), ix(52 + NUTS[0]), YB - NUTS[1] / 2, YB + NUTS[1] / 2, FLOOR, FLOOR + NUTS[2])
    p["cable"] = cyl_x(-15, ix(8), YB, ZC, 10.0)
    return p

def fit_check():
    """Every worst-case part must clear base and lid (springs excluded: they are meant to touch)."""
    b = base(); lr = lid(True) - esp_leaf()[0] - max_leaf()[0]
    ok = True
    for n, s in stand_ins().items():
        for cn, c in (("base", b), ("lid", lr)):
            v = (s ^ c).volume()
            if v > 0.5: ok = False; print(f"  CLASH {n} vs {cn}: {v:.1f} mm3")
    # springs vs fixed case parts and vs each other
    for nm, sp in (("esp spring", esp_leaf()[0]), ("max spring", max_leaf()[0])):
        v = (sp ^ b).volume()
        if v > 0.5: ok = False; print(f"  CLASH {nm} vs base: {v:.1f} mm3")
    # spring preload: pad bottom vs part top
    e_pad, m_pad = esp_leaf()[1], max_leaf()[1]
    print(f"  ESP32 spring pad free at z={e_pad - FLOOR:.1f} above floor; module can top {ESP_CAN_Z - FLOOR:.1f} -> preload {ESP_CAN_Z - e_pad:.1f} mm")
    print(f"  MAX3232 spring pad free at z={m_pad - FLOOR:.1f}; stack 18-{MAX_H:.0f} mm -> preload {18 - (m_pad - FLOOR):.1f}-{MAX_H - (m_pad - FLOOR):.1f} mm")
    # snap tab strain (cantilever, root at the lid): eps = 1.5 t y / L^2
    print(f"  snap tab strain {1.5 * LIP_T * BUMP / LIP_H ** 2 * 100:.1f}% (PETG ok below ~2.5%)")
    Ls = [(OZ + 1.0 - (ESP_CAN_Z - 1.5) - 2.0) * np.sqrt(2), (OZ + 1.0 - MAX_PAD_FREE - 2.0) * np.sqrt(2)]
    for nm, L, dv in (("esp", Ls[0], 4.0), ("max", Ls[1], MAX_H - (m_pad - FLOOR))):
        print(f"  {nm} leaf L={L:.1f} mm, deflection {dv:.1f} mm vertical -> strain {1.5 * 1.4 * dv * np.sqrt(2) / L ** 2 * 100:.1f}%")
    print("FIT CHECK", "PASS" if ok else "FAIL")
    return ok

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    for name, m in (("base", base()), ("lid", lid())):
        t = to_mesh(m); p = os.path.join(out, f"case_{name}.stl"); t.export(p)
        print(f"{name}: {np.round(t.extents, 1)} mm, volume {t.volume / 1000:.1f} cm3, watertight {t.is_watertight}, {len(t.faces)} faces -> {p}")
    print(f"inside {IX} x {IY} x {IZ} mm; outside {OX:.1f} x {OY:.1f} x {OZ + LID:.1f} mm (+ears {OY + 2 * EAR_OUT:.1f} across)")
    sys.exit(0 if fit_check() else 1)
