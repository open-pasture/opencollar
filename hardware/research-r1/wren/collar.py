"""R1-02 Wren: the common build, row for row. What differs is on the boards and in firmware, so no solid changes.

    cd ../platform && python -B cad/verify.py ../wren/collar.py        exits 0

SWITCHED_CARD = True adds the room for the one wire FIT.md proposes for later: a lead from the empty CUE_L
socket to the card board. It is off, because Wren must stay the same build as Falcon until the owner says yes.
"""
from loadout import Row

NAME = "Wren"
SWITCHED_CARD = False


def lead():
    """From the top of the room already kept for the socket's plug to the card board."""
    from parts import BZ, CARD_AT, CARD_Z, on_carrier, pipe
    x, y = on_carrier(29.6, 58.5)                       # CUE_L (J11) on the routed board, carrier.kicad_pcb
    return pipe([(x + 3.0, y, BZ + 4.7), (x + 3.0, y, CARD_Z - 1.5), (CARD_AT[0] + 22, 7.4, CARD_Z - 1.5)], 1.2)


if SWITCHED_CARD:
    ADD = [Row("card power lead", "tracker", (8, 27, 12), (27, -6, 9), "assumed", "one 28 AWG wire, CUE_L pin 2 to the card board",
               "Switched 3.3 V", kind="room", colour="#d9822b", shape=lead)]
