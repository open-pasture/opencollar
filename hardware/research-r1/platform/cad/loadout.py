"""Which collar is being built, and how a collar folder adds to the platform without editing it.

With no argument every script here builds R1-01 Falcon, the common loadout. Name a collar file to build another:

    python -B verify.py ../../osprey/collar.py        (or set R1_COLLAR to that path)

The file may define any of these. ../EXTEND.md explains them.
    NAME     "Osprey". Its first letter picks the rows of parts.py that carry it.
    ADD      [Row, ...]: more parts. A row with the name of a platform row replaces it.
    DROP     {"row name", ...}: platform rows this collar leaves out.
    NUMBERS  {"MODULES": 18.0, ...}: constants of spec.py or pods.py to override before anything is built.
    NOTES    {"allocation.csv component": "where it is or what replaces it"}, for parts with no row.
    reshape  reshape(name, solid) -> solid: a last change to a printed part, in its pod's frame.
"""
from dataclasses import dataclass
import importlib.util
import os
from pathlib import Path
import sys

PLATFORM = Path(__file__).resolve().parent.parent


@dataclass
class Row:
    """One thing inside or on a pod. Position is the pod frame of spec.py: at = centre X, centre Y, lowest Z."""
    name: str
    pod: str                      # tracker or battery
    size: tuple                   # X, Y, Z as it lies in the pod
    at: tuple
    label: str = "assumed"        # how the size is known: maker, assumed or measured
    source: str = ""              # whose number it is
    power: str = ""               # what feeds it
    collars: str = "FWKOS"        # first letters of the collars that carry it
    item: str = ""                # component in ../../allocation.csv. Empty: not on that list
    grams: float = 0.0            # estimate, never weighed
    kind: str = "part"            # part, or room: space kept for plugs, wires and glue
    ride: str = "base"            # base: lifts straight out of it. shell: goes on with the lid. through: crosses, or is wired to both
    step: int = 0                 # order it goes into the base; 0 does not go in from above
    shape: object = None          # function giving the solid in the pod frame. None: a plain box
    colour: str = "#8a8f98"
    i2c: int = None               # bus address, if it is on one
    pins: tuple = ()              # nRF9151 port 0 pins it uses

    def solid(self):
        from shape import box
        return self.shape() if self.shape else box(*self.at, *self.size)


def _find():
    named = [a for a in sys.argv[1:] if a.endswith(".py")]
    path = named[0] if named else os.environ.get("R1_COLLAR")
    if not path:
        return None, None
    path = Path(path).resolve()
    here = importlib.util.spec_from_file_location("this_collar", path)
    mod = importlib.util.module_from_spec(here)
    sys.path.insert(0, str(PLATFORM / "cad"))
    here.loader.exec_module(mod)
    return path, mod


FILE, _mod = _find()
_get = lambda k, d: getattr(_mod, k, d)
NAME = _get("NAME", "Falcon")
ADD, DROP, NUMBERS = _get("ADD", []), set(_get("DROP", ())), dict(_get("NUMBERS", {}))
NOTES = dict(_get("NOTES", {}))
_reshape = _get("reshape", None)
FOLDER = FILE.parent if FILE else PLATFORM.parent / "falcon"          # reports and pictures go here
OWN_SHAPE = bool(set(NUMBERS) - {"BAR"} or _reshape)                   # it prints parts of its own. The throat bar is steel
STL = FOLDER / "stl" if OWN_SHAPE else PLATFORM / "stl"
_used = set()


def tune(names):
    """Put this collar's NUMBERS over the constants of the module that calls it with globals()."""
    for k in NUMBERS.keys() & names.keys():
        names[k] = NUMBERS[k]
        _used.add(k)


def unused():
    """NUMBERS that match no constant: a typing mistake."""
    return sorted(set(NUMBERS) - _used)


def reshape(name, solid):
    return _reshape(name, solid) if _reshape else solid


def rows(table):
    """The platform's rows for this collar, with its own changes."""
    own = {r.name: r for r in ADD}
    keep = [own.pop(r.name, r) for r in table if (NAME[0] in r.collars or r.name in own) and r.name not in DROP]
    return keep + list(own.values())
