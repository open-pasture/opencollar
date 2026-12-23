# Crest 10A

**Superseded by [Pannier 11A](../pannier/README.md), which hangs the weight on both sides of the neck. Nothing here was printed, fitted or powered.**

![Crest pod on top, an ear pod on each side, steel weight at the throat](images/collar.jpg)

Crest 10A replaces the three matching pods of [Dimple 09D](../alpha/README.md) with one electronics pod, two small cue pods and a dead weight. It is an unpowered bench prototype. Keep it off animals.

## Why start over

| | Dimple 09D | Crest 10A |
| --- | ---: | ---: |
| Weight below the neck for each gram above it (project rule is 1.8 or more) | 0.96 | **1.89** |
| Filament, same slicer profile | 607 g | **240 g** |
| Print time, same slicer profile | 26.2 h | **9.2 h** |
| Wide overhang that needs support | 352 cm² | **13 cm²** |
| Lid screws passing through sealed space | 12 | **0** |
| Longest gap between lid screws | 130 mm | **88 mm** |
| Printed pieces | 10 | 11 |
| Collar mass, estimated | 1365 g | 1400 g |

These come from CAD and the slicer ([compare.csv](cad/compare.csv)), not from a scale or a printer. The balance rule is in [COLLAR-FIRST-PRINCIPLES](../../docs/COLLAR-FIRST-PRINCIPLES.md).

09D also has no mounts for electronics. Crest 10A is built around the [carrier board](../carrier/SPEC.md), so the owned modules plug in.

## The parts

| Part | Size, mm | What it does |
| --- | --- | --- |
| Crest pod | 88 × 174 × 32.2 | Carrier board, battery, both antennas and one solar panel |
| Two ear pods | 42 × 73 × 13 | A buzzer and a vibration motor on each side, same print for both |
| Throat shoe | 72 × 108 × 22 | Three pieces of 2 × 1/4 in steel bar, held in by the strap |
| Two saddles | 74 × 76 × 11 | Arched clamp on the neck side of the crest pod and throat shoe |

Axes: X follows the strap, Y follows the spine and Z points away from the neck. The crest pod is long along the spine and narrow across it.

![Inside the crest pod, with the red seal cord passing inside every screw](images/open.jpg)

- The red cord is the seal. It runs inside all six lid screws, so a loose screw is not a leak.
- The GNSS patch faces straight up beside the panel, 128 mm from the LTE antenna.
- No wire crosses the buckle or the adjustable part of the strap. Only two short cue cables leave the pod.

![Everything in the crest pod, pulled apart](images/stack.jpg)

## Print and check, in this order

Use PETG, 0.2 mm layers, 4 walls and 15% infill, with every file as supplied and no supports. The lid has one 35 mm bridge over the GNSS patch. Sag there is harmless up to 1 mm.

1. **One ear pod set**, about 21 g and 75 min: [EarBody](stl/EarBody.stl), [EarLid](stl/EarLid.stl), [EarKeeper](stl/EarKeeper.stl). Check the insert fit, the buzzer fit and the grip on your strap.
2. **Seal corner**, about 7 g and 43 min: [body](stl/coupons/SealCornerBody.stl) and [lid](stl/coupons/SealCornerLid.stl). Lay 2 mm cord in the groove and close it with one screw. The faces should meet with no gap.
3. **Throat**: [ThroatShoe](stl/ThroatShoe.stl) and one [Saddle](stl/Saddle.stl). Weigh it with the steel in. The estimate is 830 g.
4. **Crest**: [CrestBody](stl/CrestBody.stl), [CrestLid](stl/CrestLid.stl) and the second Saddle. Measure the real battery, patch and board against the pockets before you print these.

Stop and record the measurement if a step does not fit.

## Assemble

1. Set 22 heat inserts: 14 in the crest body, 4 in the throat shoe and 2 in each ear body.
2. Screw the carrier board to its four posts. Put the battery on its rails and the patch on its shelf, each on thin foam. Stick the LTE antenna to the end wall beside the board.
3. Pass each cue cable through its side hole and fill the hole with neutral-cure silicone.
4. Bond the panel into the lid with a full ring of adhesive. That bond also seals the wire slot under the panel.
5. Lay the cord, close the lid and tighten the six M3 × 8 screws in a cross pattern.
6. Clamp the pods to the strap with M3 × 12 screws. Turn the second ear pod half a turn so its cable faces the crest.

The full list is in [BOM.csv](BOM.csv).

## Not solved yet

**Blocks use on an animal**
- The strap has no tested breakaway or safe release.
- Fit, sealing, wear, radio range and rocking are untested. The pod is 174 mm long along the spine, and the project aimed for about 130 mm.
- The collar is about 1.40 kg. The project target is 1.2 kg.

**Blocks power**
- Battery charging stays on hold. The charger allows about 3 to 47 °C. Check that against the limits of the exact battery.
- The carrier board has not been ordered or tested.

**Limits to know about**
- The 4400 mAh battery lasts about 12 days with no sun at 300 mAh a day. The target is 60 days.
- One panel gives an estimated 350 mAh on a winter day, only slightly more than that use.
- Both vibration drivers use the same fixed address, so both sides buzz together. The two sounders can still play left or right. Separate vibration needs an address switch.
- The patch size is estimated from a photo. The GNSS antenna plug must fit in 10 mm.
- The Kit's USB port is not reachable while the Kit is plugged in.
- There is no space set aside for a pulse module and no stimulus hardware.
- After you size the strap, slide the throat shoe back to the lowest point.

## Rebuild

```sh
cd hardware/crest
python3 -m venv ~/crest-venv && ~/crest-venv/bin/pip install -r cad/requirements.txt
~/crest-venv/bin/python -B cad/crest.py          # writes stl/
python3 -I print/slice.py <unpacked OrcaSlicer>  # optional, writes print/slices.csv
~/crest-venv/bin/python -B cad/verify.py         # exits 1 if a limit is broken
~/crest-venv/bin/python -B cad/render.py         # optional, also needs vtk and pillow
```

Every dimension is a named value at the top of [crest.py](cad/crest.py). The license matches the rest of `hardware/` (see the root NOTICE).
