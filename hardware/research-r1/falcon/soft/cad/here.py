"""Import this first. This folder's own pods, parts and soft parts win over the platform's, and the numbers are Falcon's."""
import os
from pathlib import Path
import sys

CAD = Path(__file__).resolve().parent
OUT = CAD.parent
PLATFORM = CAD.parents[2] / "platform" / "cad"
os.environ["R1_COLLAR"] = str(OUT / "collar.py")
sys.argv = [sys.argv[0], *(a for a in sys.argv[1:] if not a.endswith(".py"))]
sys.path.insert(0, str(PLATFORM))
import loadout  # noqa: E402,F401  it puts the platform first, so this folder goes in front again

sys.path.insert(0, str(CAD))
