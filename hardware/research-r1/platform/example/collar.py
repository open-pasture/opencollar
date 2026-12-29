"""The hook, proved: Falcon with one more board, in the battery pod's cue place. Not a real part.

    python -B ../cad/verify.py collar.py        exits 0
"""
from loadout import Row

NAME = "Falcon"
ADD = [Row("example board", "battery", (24, 20, 5), (-7, -43, 7.5), "assumed", "made up to prove the hook",
           "Switched 3.3 V, harness core 6", item="", grams=3, step=4, i2c=0x45, pins=(22,))]
