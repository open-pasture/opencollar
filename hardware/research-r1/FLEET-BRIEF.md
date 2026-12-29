# R1 fleet: brief for the five collar agents

**Goal:** five research collars, Falcon, Wren, Kestrel, Osprey and Swift, built on one Pannier 15A platform, with every part each collar ships shown to fit on the drawing.

## Read first
- `README.md` here: research missions and the fit report each collar owes.
- `allocation.csv` here: your column is the list of parts that must fit. It is the owner's approved list.
- `platform/README.md` and `platform/cad/`: Pannier 15A. `platform/` began as an exact copy, taken 2026-12-23 14:00 CT. `BASELINE.sha256` has the hashes. Original: `~/OpenCollar-crest10/hardware/pannier15`. Never edit the original.
- `~/OpenCollar-crest10/hardware/carrier/SPEC.md`: the A3 carrier board. Not ordered or tested.
- `~/OpenCollar-crest10/hardware/INVENTORY.md`: the official list of parts on hand and their sizes. It wins over other files. `bom.md` beside it is the order list. Read only.
- `PART-SIZES.md` here: sizes already read from makers' board files. Add to it if you find more.
- `~/OpenCollar/.claude/skills/cody-mode/SKILL.md`: owner's style.

## Owner's priorities, in order
1. Every part must fit.
2. Smaller, lighter, closer to the neck. Headline numbers: pod size, printed mass, collar mass, edge lift.
3. Weight on both sides of the neck, open nape, short exposed cable (80 mm between pods).
4. Built by hand, printed on a Bambu P2S without supports, or bought off the shelf. Report handwork: solder joints, splices, cures.
5. For every module say what powers it, how its wire runs, and what happens if that wire is cut.

## Fixed decisions
- The position of the IMU and the direction of its axes are the same on all five collars.
- One printed set for all five if possible. A collar-specific part needs a stated reason.
- Kit GNSS on all five. MAX-M10S only on Osprey. Cue parts only on Swift, with cue power physically disconnected for tracking trials.
- Throat is passive. No electrical stimulation.
- The 6600 mAh pack is the design case. `bom.md` still lists it as not approved: carry that as open.

## Rules
- Write only in the folder your task names. No git commands that change anything, no commits, no PRs, no ordering, no printing.
- Python: `~/pannier-venv/bin/python -B` (trimesh, manifold3d, numpy, scipy, vtk, pillow).
- Get part sizes from makers' drawings or board files. Label each one `maker`, `assumed` or `measured`. Nothing here has been measured with calipers, so do not write `measured` unless the record says so.
- "Fits" means a script checked it: no overlaps, lid closes over it, part can be put in, plug and wire room included. Name the command and its result. Label anything else unverified.
- If something does not fit, say so and show the smallest change that fixes it. Do not shrink a part or drop it to pass a check.
- Do not claim field readiness, sealing, charging safety or animal safety.
- Do the work yourself. Start no agents.
- Keep reports short and in plain words.

## Second wave: Wren, Kestrel, Osprey, Swift (added 15:30 CT)
- Falcon has built the common platform. Read `falcon/FIT.md`, `platform/EXTEND.md` and `platform/cad/parts.py` first.
- **`platform/` and `falcon/` are frozen.** Read them, never write there. If you find a fault in them, prove it and report it; do not fix it. Hashes: `PLATFORM.sha256`.
- Write only in your own folder: `wren/`, `kestrel/`, `osprey/` or `swift/`. Other agents are working beside you.
- Deliver there: `collar.py`, `FIT.md` (at most 90 lines, same layout as Falcon's, only what differs from Falcon), `images/` that you have looked at, and `changes.csv` (part, change in quantity, unit price if known, reason).
- Done means `platform/cad/verify.py ../<you>/collar.py` exits 0 with every line of your allocation column accounted for, or a plain statement of what does not fit and the smallest change that fixes it.
- The four proposed substitutions in `falcon/FIT.md` are the working assumption. The owner has not approved them yet.
