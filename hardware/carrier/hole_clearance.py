"""Clear the copper from under the metal at the carrier's six screw holes.

    kicad-python hole_clearance.py pcb/carrier.kicad_pcb

Runs once, in place, after finish_routing.py. Standoffs and screw heads sat on tracks, with only
soldermask between. Under H4 that could short the battery line to ground; under H5, the panel
line to the cue bus. This bends the tracks round a circle at each hole, and draws the circle as
a rule area, so KiCad's DRC reports any copper that comes back.

The moves are for the A3 routing. If the board has been routed again, a line below is not
found and the script stops without saving: run it with --areas to draw only the rule areas,
and DRC shows what has to move.
"""
import math
import sys

import pcbnew

# mm from the hole's centre: to any copper on top, to tracks and vias below, and to the pour below.
# H1, H2: M3 screw heads, up to 3.0 mm, no washers. H3, H4: 5.5 mm hex standoffs, 3.18 mm to a corner.
# Below those four is a printed post. 2.5 mm covers a brass insert in it, which may touch ground, so the
# pour stays: at H3 it is all that joins the board's corner to ground.
# H5, H6: 4 mm hex standoffs, 2.31 mm to a corner, with M2 screw heads (2.0 mm) below.
KEEP = {"H1": (3.2, 2.5, 0), "H2": (3.2, 2.5, 0), "H3": (3.4, 2.5, 0), "H4": (3.4, 2.5, 0),
        "H5": (2.5, 2.5, 2.5), "H6": (2.5, 2.5, 2.5)}
F, B = pcbnew.F_Cu, pcbnew.B_Cu

# Board mm from the top-left corner. Old lines are matched by their two ends.
OLD_TRACKS = [
    ("EXT_SCL", F, (45.55, 48.04), (46.51, 47.08)), ("EXT_SCL", F, (46.51, 47.08), (56.83, 47.08)),
    ("EXT_SCL", F, (56.83, 47.08), (56.95, 47.20)),
    ("EXT_SCL", B, (48.23, 45.36), (48.23, 28.10)), ("EXT_SCL", B, (45.55, 48.04), (48.23, 45.36)),
    ("EXT_SCL", B, (45.55, 48.04), (41.63, 51.96)), ("EXT_SCL", B, (41.63, 51.96), (41.05, 51.96)),
    ("SOLAR_A", B, (48.85, 46.44), (48.85, 29.80)), ("SOLAR_A", B, (42.87, 52.41), (48.85, 46.44)),
    ("SOLAR_A", B, (42.87, 53.37), (42.87, 52.41)),
    ("GNSS_RESET_N", B, (53.37, 47.09), (53.37, 38.76)), ("GNSS_RESET_N", B, (46.48, 53.97), (53.37, 47.09)),
    ("GNSS_RESET_N", B, (21.34, 53.97), (46.48, 53.97)),
    ("EXT_SDA", B, (30.23, 45.90), (30.23, 47.33)), ("EXT_SDA", B, (30.23, 47.33), (30.68, 47.78)),
    ("EXT_SDA", B, (30.68, 47.78), (30.68, 51.85)), ("EXT_SDA", B, (30.68, 51.85), (30.61, 51.92)),
    ("ISET_SENSE", F, (25.21, 48.97), (27.09, 48.97)),
    ("ISET_SENSE", B, (21.74, 43.83), (26.89, 48.97)), ("ISET_SENSE", B, (26.89, 48.97), (27.09, 48.97)),
    # H1
    ("EXT_INT", F, (4.581, 20.847), (12.499, 20.847)), ("EXT_INT", F, (12.499, 20.847), (14.56, 22.908)),
    ("EXT_INT", F, (14.56, 22.908), (21.188, 22.908)),
    ("CHG_CE", F, (12.536, 21.888), (12.879, 21.888)), ("CHG_CE", F, (12.879, 21.888), (14.419, 23.428)),
    ("CHG_CE", F, (14.419, 23.428), (21.504, 23.428)), ("CHG_CE", B, (12.536, 17.992), (12.536, 21.888)),
    ("FLASH_CS", F, (3.077, 27.17), (12.771, 27.17)), ("FLASH_CS", F, (12.771, 27.17), (16.086, 23.855)),
    ("FLASH_CS", F, (16.086, 23.855), (21.646, 23.855)),
    ("FLASH_MOSI", F, (12.652, 27.901), (5.068, 27.901)), ("FLASH_MOSI", F, (14.375, 26.178), (12.652, 27.901)),
    ("FLASH_MOSI", F, (21.46, 26.178), (14.375, 26.178)),
    ("FLASH_SCK", F, (7.609, 28.478), (12.063, 28.478)), ("FLASH_SCK", B, (12.063, 28.478), (12.595, 27.946)),
    ("FLASH_SCK", B, (12.595, 27.946), (13.547, 27.946)), ("FLASH_SCK", F, (13.547, 27.946), (14.511, 26.982)),
    ("FLASH_SCK", F, (14.511, 26.982), (15.876, 26.982)), ("FLASH_SCK", F, (15.876, 26.982), (16.266, 27.372)),
    ("FLASH_SCK", B, (16.266, 27.372), (16.266, 28.739)), ("FLASH_SCK", B, (16.266, 28.739), (16.945, 29.418)),
    ("3V3", F, (11.962, 29.5), (12.801, 28.662)), ("3V3", F, (12.801, 28.662), (14.987, 28.662)),
    ("3V3", F, (14.987, 28.662), (16.0, 29.675)),
    ("FLASH_MISO", F, (8.051, 28.974), (10.124, 28.974)), ("FLASH_MISO", F, (10.124, 28.974), (10.315, 29.166)),
    ("FLASH_MISO", B, (10.315, 29.166), (10.315, 29.513)), ("FLASH_MISO", B, (10.315, 29.513), (11.783, 30.981)),
    ("EXT_FAULT", F, (10.956, 26.37), (8.117, 26.37)), ("EXT_FAULT", B, (10.956, 29.338), (10.956, 26.37)),
    ("EXT_FAULT", B, (14.26, 32.642), (10.956, 29.338)),
    ("EXT_EN", B, (10.577, 21.323), (9.73, 22.17)), ("EXT_EN", B, (9.73, 22.17), (9.73, 31.467)),
    ("EXT_EN", B, (9.73, 31.467), (12.048, 33.785)),
    ("I2C_SCL", B, (9.084, 19.408), (9.084, 30.541)), ("I2C_SCL", B, (9.084, 30.541), (6.511, 33.114)),
    # H2
    ("EXT_SDA", F, (11.675, 41.5), (14.222, 44.047)), ("EXT_SDA", F, (14.222, 44.047), (15.202, 44.047)),
    ("EXT_SDA", F, (15.202, 44.047), (16.912, 45.757)),
    ("EXT_3V3", F, (10.95, 43.9), (5.0, 43.9)), ("EXT_3V3", B, (12.95, 41.9), (10.95, 43.9)),
    ("IMU_INT1", F, (13.24, 44.843), (6.484, 44.843)), ("IMU_INT1", F, (14.707, 46.31), (13.24, 44.843)),
    ("IMU_INT1", F, (25.779, 46.31), (14.707, 46.31)),
    ("GNSS_EXTINT", F, (9.427, 48.985), (7.421, 48.985)), ("GNSS_EXTINT", F, (9.579, 49.137), (9.427, 48.985)),
    ("GNSS_EXTINT", F, (13.382, 49.137), (9.579, 49.137)), ("GNSS_EXTINT", F, (15.806, 46.713), (13.382, 49.137)),
    ("GNSS_EXTINT", F, (25.368, 46.713), (15.806, 46.713)),
    ("VIN_SENSE", F, (9.458, 49.832), (9.192, 49.566)), ("VIN_SENSE", F, (15.228, 49.832), (9.458, 49.832)),
    ("VIN_SENSE", F, (15.228, 53.003), (15.228, 49.832)),
    ("VIN_SENSE", B, (9.192, 47.235), (4.491, 42.534)), ("VIN_SENSE", B, (9.192, 49.566), (9.192, 47.235)),
    ("N$4", F, (11.675, 52.0), (13.097, 50.578)), ("N$4", F, (13.097, 50.578), (14.496, 50.578)),
    ("N$4", B, (14.496, 49.426), (14.496, 50.578)),
    ("3V3", B, (14.594, 41.72), (14.594, 48.452)), ("3V3", B, (14.594, 48.452), (13.821, 49.225)),
    ("3V3", B, (13.821, 49.225), (13.821, 51.175)), ("3V3", B, (13.821, 51.175), (14.218, 51.572)),
    ("3V3", F, (14.218, 53.607), (14.218, 51.572)),
    ("VBAT_SENSE", B, (9.793, 45.111), (7.14, 42.458)), ("VBAT_SENSE", B, (9.793, 52.586), (9.793, 45.111)),
    ("VBAT_SENSE", B, (10.546, 53.34), (9.793, 52.586)),
    ("EXT_FAULT", B, (14.26, 39.503), (14.26, 36.468)), ("EXT_FAULT", B, (10.23, 43.533), (14.26, 39.503)),
    ("EXT_FAULT", B, (10.23, 52.178), (10.23, 43.533)), ("EXT_FAULT", B, (10.375, 52.324), (10.23, 52.178)),
    ("GND", F, (9.0, 52.225), (9.0, 51.55)),
    # H3
    ("FG_ALRT", F, (54.237, 0.893), (41.095, 0.893)), ("FG_ALRT", F, (60.78, 7.437), (54.237, 0.893)),
    ("FG_ALRT", F, (60.78, 10.945), (60.78, 7.437)),
    ("SOLAR_B", F, (48.72, 4.014), (56.521, 4.014)), ("SOLAR_B", F, (56.521, 4.014), (58.207, 5.7)),
    ("SOLAR_B", B, (58.207, 27.502), (58.207, 5.7)),
    # H4
    ("BAT_PACK", F, (56.95, 32.331), (62.738, 26.544)), ("BAT_PACK", F, (62.738, 26.544), (62.738, 24.95)),
    ("SOLAR_A", F, (57.95, 28.4), (59.3, 27.05)), ("SOLAR_A", F, (57.95, 28.8), (57.95, 28.4)),
    ("SOLAR_A", F, (55.95, 30.8), (57.95, 28.8)), ("SOLAR_A", B, (59.3, 27.05), (61.1, 25.25)),
]
# Vias: from, to. None: no longer needed.
VIAS = [
    ("EXT_SCL", (45.55, 48.04), (45.10, 47.85)),
    ("ISET_SENSE", (27.09, 48.97), (26.00, 48.97)),
    ("GND", (51.19, 46.19), (51.30, 45.70)),          # in the way of EXT_SCL's new path
    ("GND", (28.69, 51.19), (29.20, 51.65)),          # was under H6's screw head
    ("CHG_CE", (12.536, 21.888), (15.35, 22.5)),
    ("EXT_FAULT", (10.956, 26.37), (9.42, 26.40)),
    ("FLASH_MISO", (10.315, 29.166), (9.72, 29.10)),
    ("FLASH_SCK", (12.063, 28.478), (10.82, 28.52)),
    ("FLASH_SCK", (13.547, 27.946), None),             # the clock now crosses below in one piece
    ("FLASH_SCK", (16.266, 27.372), None),
    ("GND", (11.375, 21.636), (7.6, 23.5)),
    ("EXT_3V3", (10.95, 43.9), (11.25, 43.04)),
    ("VIN_SENSE", (9.192, 49.566), (8.70, 49.566)),
    ("N$4", (14.496, 50.578), (14.6, 51.34)),
    ("3V3", (14.218, 51.572), (14.218, 52.0)),
    ("GND", (9.0, 51.55), (8.72, 51.55)),
    ("SOLAR_B", (58.207, 5.7), (57.9, 5.7)),
    ("GND", (58.7, 3.7), (58.55, 3.6)),
    ("SOLAR_A", (59.3, 27.05), (59.27, 27.02)),
    ("GND", (58.7, 28.7), (57.0, 30.9)),              # in the way of BAT_PACK's new path
    ("GND", (63.7, 28.7), (63.9, 27.2)),
    ("GND", (63.7, 33.7), (63.8, 33.8)),
    ("GND", (61.2, 33.7), (61.2, 34.1)),
]
# Ground's way over FLASH_SCK, which would cut the pour below in two.
NEW_VIAS = [("GND", (16.20, 26.95)), ("GND", (15.70, 28.20))]
NEW_TRACKS = [
    ("EXT_SCL", F, .25, [(45.10, 47.85), (46.90, 46.05), (50.41, 46.05), (51.56, 47.20), (56.95, 47.20)]),
    ("EXT_SCL", B, .25, [(48.23, 28.10), (48.23, 45.12), (45.30, 48.05), (41.39, 51.96), (41.05, 51.96)]),
    ("EXT_SCL", B, .25, [(45.10, 47.85), (45.30, 48.05)]),
    ("SOLAR_A", B, .5, [(48.85, 29.80), (48.85, 45.33), (42.87, 51.31), (42.87, 53.37)]),
    ("GNSS_RESET_N", B, .25, [(53.37, 38.76), (53.37, 49.85), (49.25, 53.97), (21.34, 53.97)]),
    ("EXT_SDA", B, .25, [(30.23, 45.90), (31.72, 47.39), (31.72, 50.81), (30.61, 51.92)]),
    ("ISET_SENSE", F, .25, [(25.21, 48.97), (26.00, 48.97)]),
    ("ISET_SENSE", B, .25, [(21.74, 43.83), (26.00, 48.09), (26.00, 48.97)]),
    # H1
    ("EXT_INT", F, .25, [(4.581, 20.847), (12.499, 20.847), (12.85, 21.198), (15.60, 21.198), (17.31, 22.908), (21.188, 22.908)]),
    ("CHG_CE", B, .25, [(12.536, 17.992), (12.536, 20.90), (14.136, 22.50), (15.35, 22.50)]),
    ("CHG_CE", F, .25, [(15.35, 22.50), (16.278, 23.428), (21.504, 23.428)]),
    ("FLASH_CS", F, .25, [(3.077, 27.17), (10.121, 27.17), (11.727, 27.835), (13.771, 27.835), (15.725, 25.881),
                          (15.725, 24.20), (16.07, 23.855), (21.646, 23.855)]),
    ("FLASH_MOSI", F, .25, [(5.068, 27.901), (10.841, 27.901), (11.647, 28.235), (13.937, 28.235), (15.994, 26.178), (21.46, 26.178)]),
    ("FLASH_SCK", F, .25, [(7.609, 28.478), (10.778, 28.478), (10.82, 28.52)]),
    ("FLASH_SCK", B, .25, [(10.82, 28.52), (11.74, 27.60), (16.20, 27.60), (16.60, 28.00), (16.60, 29.073), (16.945, 29.418)]),
    ("3V3", F, .4, [(11.962, 29.5), (12.35, 29.112)]),
    ("3V3", F, .3, [(12.35, 29.112), (12.737, 28.725), (14.20, 28.725)]),      # a 2 mm neck between C8 and FLASH_MOSI
    ("3V3", F, .4, [(14.20, 28.725), (15.05, 28.725), (16.0, 29.675)]),
    ("FLASH_MISO", F, .25, [(8.051, 28.974), (9.594, 28.974), (9.72, 29.10)]),
    ("FLASH_MISO", B, .25, [(9.72, 29.10), (11.601, 30.981), (11.783, 30.981)]),
    ("EXT_FAULT", F, .25, [(8.117, 26.37), (9.39, 26.37), (9.42, 26.40)]),
    ("EXT_FAULT", B, .25, [(9.42, 26.40), (9.42, 27.95), (11.00, 29.53), (11.148, 29.53), (14.26, 32.642)]),
    ("EXT_EN", B, .25, [(10.577, 21.323), (8.84, 23.06), (8.84, 30.577), (12.048, 33.785)]),
    ("I2C_SCL", B, .25, [(9.084, 19.408), (9.084, 22.20), (8.44, 22.844), (8.44, 31.185), (6.511, 33.114)]),
    ("GND", F, .4, [(16.20, 26.95), (15.70, 28.20)]),
    # H2
    ("EXT_SDA", F, .25, [(11.675, 41.5), (12.90, 42.725), (13.465, 42.725), (16.497, 45.757), (16.912, 45.757)]),
    ("EXT_3V3", F, .4, [(5.0, 43.9), (9.34, 43.90), (10.20, 43.04), (11.25, 43.04)]),
    ("EXT_3V3", B, .4, [(12.95, 41.9), (11.81, 43.04), (11.25, 43.04)]),
    ("IMU_INT1", F, .25, [(6.484, 44.843), (9.795, 44.843), (10.998, 43.64), (13.782, 43.64), (16.452, 46.31), (25.779, 46.31)]),
    ("GNSS_EXTINT", F, .25, [(7.421, 48.985), (9.623, 48.985), (10.998, 50.36), (13.782, 50.36), (17.429, 46.713), (25.368, 46.713)]),
    ("VIN_SENSE", F, .25, [(15.228, 49.832), (15.228, 50.76), (15.228, 53.003)]),
    ("VIN_SENSE", F, .25, [(15.228, 50.76), (9.894, 50.76), (8.70, 49.566)]),
    ("VIN_SENSE", B, .25, [(8.70, 49.566), (8.70, 46.743), (4.491, 42.534)]),
    ("N$4", B, .25, [(14.496, 49.426), (14.496, 51.236), (14.60, 51.34)]),
    ("N$4", F, .25, [(14.60, 51.34), (14.46, 51.20), (12.475, 51.20), (11.675, 52.0)]),
    ("3V3", B, .4, [(14.594, 41.72), (14.594, 43.50), (15.12, 44.026), (15.12, 48.10), (13.821, 49.399), (13.821, 51.603), (14.218, 52.0)]),
    ("3V3", F, .4, [(14.218, 52.0), (14.218, 53.607)]),
    ("VBAT_SENSE", B, .25, [(7.14, 42.458), (9.33, 44.648), (9.33, 52.123), (10.546, 53.34)]),
    ("EXT_FAULT", B, .25, [(14.26, 36.468), (14.26, 39.19), (9.74, 43.71), (9.74, 51.689), (10.375, 52.324)]),
    ("GND", F, .4, [(9.0, 52.225), (9.0, 51.83), (8.72, 51.55)]),
    # H3
    ("FG_ALRT", F, .25, [(41.095, 0.893), (53.993, 0.893), (58.52, 5.42), (58.52, 6.506), (60.78, 8.766), (60.78, 10.945)]),
    ("SOLAR_B", F, .5, [(48.72, 4.014), (56.214, 4.014), (57.90, 5.70)]),
    ("SOLAR_B", B, .5, [(57.90, 5.70), (58.207, 6.007), (58.207, 27.502)]),
    # H4
    ("BAT_PACK", F, .5, [(62.738, 24.95), (62.738, 26.70), (60.624, 26.70), (58.40, 28.924), (58.40, 30.881), (56.95, 32.331)]),
    ("SOLAR_A", F, .5, [(59.27, 27.02), (57.60, 28.69), (57.60, 29.15), (55.95, 30.8)]),
    ("SOLAR_A", B, .5, [(59.27, 27.02), (61.1, 25.25)]),
]

mm, nm = pcbnew.ToMM, pcbnew.FromMM


def circle(b, ref, layers, r, tracks, pour):
    c = b.FindFootprintByReference(ref).GetPosition()
    z = pcbnew.ZONE(b)
    z.SetIsRuleArea(True)
    z.SetZoneName(f"{ref} screw metal")
    on = pcbnew.LSET()
    for layer in layers:
        on.AddLayer(layer)
    z.SetLayerSet(on)
    z.SetDoNotAllowTracks(tracks); z.SetDoNotAllowVias(tracks); z.SetDoNotAllowZoneFills(pour)
    z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    o, n = z.Outline(), 72
    o.NewOutline()
    for k in range(n):                                # drawn round the circle, so its flats don't cut in
        a, q = 2 * math.pi * k / n, nm(r) / math.cos(math.pi / n)
        o.Append(c.x + round(q * math.cos(a)), c.y + round(q * math.sin(a)))
    b.Add(z)


def areas(b):
    for ref, (top, below, pour) in KEEP.items():
        if top == below == pour:
            circle(b, ref, (F, B), top, True, True)
        else:
            circle(b, ref, (F,), top, True, True)
            circle(b, ref, (B,), below, True, False)


def move(b):
    box = b.GetBoardEdgesBoundingBox().Centre()
    x0, y0 = round(mm(box.x) - 32.5, 3), round(mm(box.y) - 29.25, 3)
    V = lambda p: pcbnew.VECTOR2I(nm(x0 + p[0]), nm(y0 + p[1]))
    near = lambda q, p: math.hypot(mm(q.x) - x0 - p[0], mm(q.y) - y0 - p[1]) < 0.02
    tracks = list(b.GetTracks())
    real = {}                                         # the exact ends that other copper joins

    drop = []
    for net, layer, p, q in OLD_TRACKS:
        hit = [t for t in tracks if t.GetClass() == "PCB_TRACK" and t.GetNetname() == net and t.GetLayer() == layer
               and (near(t.GetStart(), p) and near(t.GetEnd(), q) or near(t.GetStart(), q) and near(t.GetEnd(), p))]
        if len(hit) != 1:
            sys.exit(f"{net} {p} to {q}: found {len(hit)}, expected 1. Not this routing, nothing saved")
        for e in (hit[0].GetStart(), hit[0].GetEnd()):
            for r in (p, q):
                if near(e, r):
                    real[net, r] = pcbnew.VECTOR2I(e.x, e.y)
        drop += hit
    moves = []
    for net, p, q in VIAS:
        hit = [t for t in tracks if t.GetClass() == "PCB_VIA" and t.GetNetname() == net and near(t.GetPosition(), p)]
        if len(hit) != 1:
            sys.exit(f"{net} via at {p}: found {len(hit)}, expected 1. Not this routing, nothing saved")
        moves.append((hit[0], q))
    for v, q in moves:
        if q:
            v.SetPosition(V(q))
        else:
            b.Delete(v)
    for net, p in NEW_VIAS:
        v = pcbnew.PCB_VIA(next(t for t in tracks if t.GetClass() == "PCB_VIA" and t.GetNetname() == net))
        v.SetPosition(V(p))
        b.Add(v)
    for net, layer, w, pts in NEW_TRACKS:
        ends = [real.get((net, p)) or V(p) for p in pts]
        for p, q in zip(ends, ends[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(p); t.SetEnd(q); t.SetWidth(nm(w)); t.SetLayer(layer); t.SetNet(b.FindNet(net))
            b.Add(t)
    for t in drop:
        b.Delete(t)

    print(f"moved {len(drop)} tracks and {len(moves)} vias, added {len(NEW_VIAS)}")


def main(path, only_areas=False):
    b = pcbnew.LoadBoard(path)
    if any(z.GetIsRuleArea() and z.GetZoneName().endswith("screw metal") for z in b.Zones()):
        sys.exit("the rule areas are already here, nothing saved")
    if not only_areas:
        move(b)
    areas(b)
    b.BuildConnectivity()
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(path, b)
    print("rule areas drawn at", ", ".join(KEEP))


if __name__ == "__main__":
    main(sys.argv[1], "--areas" in sys.argv)
