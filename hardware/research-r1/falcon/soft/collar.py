"""Falcon's slimmer, tougher pods with a soft bridge and shoes. For ../../platform/cad/loadout.py, through cad/here.py."""
NAME = "Falcon"
A, AT = 52.0, (-34.95, 20.05)
NUMBERS = {
    # slimmer: the 8.5 mm antenna and the flat battery
    "PATCH": (28.0, 28.0, 8.5), "NOSE_LOW": -4.6, "PACK": (54.6, 67.4, 11.1), "GUARD_Z": 10.0, "GUARD_AT": (-5.7, 43.0), "GROOVE_D": 1.2, "SPARE": (13.5, 18.0, 11.4),
    # tougher: thicker walls, roof and nose, in ASA
    "SHELL_WALL": {"tracker": 3.0, "battery": 3.0}, "ROOF_FILL": (2.6, 3.4, 9.0),
    "NOSE_A": A, "NOSE_AT": AT, "NOSE_Y": -1.8, "LEAD_WAY": (-36.3, -29.0, AT[1] - 2.0, 24.4),
    "SLOT_WALL": 2.6, "SLOT_ROOF": 2.2, "NOSE_R": 4.0, "NOSE_TIP": 1.5, "SLOT_MOUTH": 2.25, "NOSE_NIB": (-15.0, 4.5, 0.9), "NOSE_FLARE": 6.0, "NOSE_WEB": (4.0, 0.0),
    "CLAMP_NUT": 2.8, "CLAMP_SCREW": 12.0, "POCKET": 6.2, "POST": 7.1, "CARRIER_AT": (-30.9, -48.8),
    # the throat bar, 2 x 4.6 in: 0.1 in longer than the platform's, to carry the heavier bridge
    "BAR": (50.8, 116.84, 12.7),
}
