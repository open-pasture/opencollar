# Osprey's nape cap

**Not used. The owner chose the double nose in `research-r1/osprey` on 2026-12-23.** This cap is the backup, if two antennas 27 mm apart disturb each other on the bench. It holds Osprey's second GPS antenna on the nape. Nothing here has been printed, fitted or powered.

![On the neck](images/nape.jpg)
![Pulled apart](images/apart.jpg)

| | Nape cap | Double nose |
| --- | --- | --- |
| Printed parts that differ from the common set | 3: cap (new), bridge, tracker boot | 1: tracker lid |
| Tracker lid | same on all five collars | Osprey only |
| Middle of one antenna to middle of the other | 54 to 60 mm | 27 mm |
| Second antenna to the LTE antenna | 102 to 104 mm | 80 mm |
| First antenna to the LTE antenna | 72 mm | 80 mm, LTE sticker moved |
| Sky above 10°, first and second antenna | 94 to 98%, 100% | 94 to 98%, the same for both |
| Leads outside the pods | cable and one 1.13 mm antenna lead, both covered by the bridge | cable only |
| Hard part over the ridge | 28.5 × 35.5 mm, 10.5 mm above the strap | none |
| Collar, estimated | 1345 g | 1359 g |
| Pulled home on a large neck after a knock (limit 40°) | 47°, 37° if the pods are 5% heavy | 51°, 38° |

Both need the 4 3/4 in throat bar and two Quectel YFGA025E3DM antennas. Sky and distance are geometry, not signal.

## How it goes together
1. Put the antenna in the cap, sky side first. Fill behind it with rubber tape. Its lead leaves through the notch.
2. Push the cap up through the bridge's window from below. Press the lead into its groove and the cable into the tube.
3. Press the two-lead boot onto the cable and the lead, tape and tie it as usual. The battery pod keeps the common boot.
4. Thread the strap. It traps the cap's flange, so there is no glue.
5. Join a 100 mm U.FL extension inside the tracker pod, over the cable, and plug it into the MAX-M10S adapter.

The first antenna goes in the common lid's slot. It is 3 mm smaller than the slot, so pack it with foam tape.

## Open
- **Seal:** the second lead leaves about 0.10 mm² open in the boot on the drawing, and 0.98 mm of rubber beside it. Tape has to close it. Dunk test the boot first.
- **Lead length:** the antenna's lead is 97 mm at its shortest and needs up to 92 mm on a small neck.
- **The cap is the highest hard thing on a small neck,** 4 mm above the pods. It can rub on rails.
- **The two antennas do not see the same thing,** so swap their leads part way through a trial.
- If the lead is cut, only the second receiver loses its signal.

## Checks
`python -B check.py` runs the platform's checks with the cap fitted, then the cap's own. It exits 0. Three platform rules cannot hold here and are listed in `check.py`: nothing hard over the ridge, the notch filled by the cable alone, and the nose slot holding a 25 mm antenna without tape. `platform-checks.txt` has the full output. `stl/` has only the three parts that differ. The scripts load the shared case from the `research-r1` folder, which is not in this repository yet.
