"""R1-A bench plate, millimetres. Write binary STL beside this file."""
from math import hypot
from pathlib import Path
from struct import pack

def plate(name, width):
    outline = [(4, 0), (106, 0), (110, 4), (110, width - 4),
               (106, width), (4, width), (0, width - 4), (0, 4)]
    height = 2.4
    faces = []
    for a, b in zip(outline, outline[1:] + outline[:1]):
        lo, end = (*a, 0), (*b, 0)
        hi, top = (*a, height), (*b, height)
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = hypot(dx, dy)
        normal = (dy / length, -dx / length, 0)
        faces.extend([
            ((0, 0, -1), (55, width / 2, 0), end, lo),
            ((0, 0, 1), (55, width / 2, height), hi, top),
            (normal, lo, end, top),
            (normal, lo, top, hi),
        ])

    with Path(__file__).with_name(name).open("wb") as out:
        out.write(pack("<80sI", b"R1-A bench only, mm", len(faces)))
        for normal, a, b, c in faces:
            out.write(pack("<12fH", *normal, *a, *b, *c, 0))


plate("R1-A-strip.stl", 18)
plate("R1-A.stl", 56)
