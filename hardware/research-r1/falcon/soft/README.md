# Falcon with soft parts

**Falcon's current design, chosen by Cody on December 29, 2026.** It replaces the platform's lids with bars, its bridge, saddles and neoprene. Only the three ASA fit pieces have been printed, on December 29: Cody reports that they fit well and the real antenna goes in. Nothing else here has been printed, powered or tested. **Keep it off animals.** It has no breakaway.

![The whole collar](images/collar-3q.jpg)

## What changed from the platform

- **Panels:** each one sticks to the flat lid with the maker's own gasket. No bars, and nothing to break out.
- **Pods:** slimmer and tougher. The tracker pod is 30.9 mm tall, was 33.8. Walls are 3.0 mm, and the roof is mostly 2.6. They are meant for ASA, which stands sun better than PETG.
- **Battery:** a flat 83 g cell in place of the 155 g pack. About a quarter less battery life.
- **Bridge:** soft TPU, locked at both pods by four tabs under the existing clamp screws. The strap runs through it and takes the pull. The wire is closed in all round, and its slit is underneath.
- **Shoes:** a TPU pad under each pod, with a hard plate inside that clamps the strap. Its lower ends are blunt and rounded.
- **Nose cap:** a TPU cover for scuffs. It does not make the nose stronger.
- **Throat bar:** 4.6 in long, was 4.5, to balance the heavier bridge.

![The bridge from the front](images/ridge-front.jpg)
![Cut through the bridge at the ridge](images/bridge-cut.jpg)
![The soft side that lies on the neck](images/ridge-under.jpg)

What to buy and print is in [BOM.csv](BOM.csv). Anything not listed there stays as in the [platform's BOM](../../platform/BOM.csv).

## Weight and balance

| Part | Estimate |
| --- | ---: |
| Tracker pod with its shoe | 256 g |
| Battery pod with its shoe | 242 g |
| Bridge and wire | 48 g |
| Throat bar and clamp | 594 g |
| **Whole collar, with 130 g of strap** | **1270 g** |

By calculation, the collar swings home from a 40° knock on all three neck sizes, even with 5% more weight above and 5% less at the throat. The large neck is right at that limit. The model has no friction, hair or movement.

**The throat weight has to stay.** Without it, the model rolls the pods under the throat.

## Print

Use 0.2 mm layers. Print each file as supplied.

| Files | Material | Settings |
| --- | --- | --- |
| Bases and shells | ASA | 4 walls, 15% fill, no supports, 6 mm brim |
| ShoePlate, ThroatSaddle | PETG or ASA | 6 walls, 40% fill, no supports |
| SoftBridge | TPU 95A | 2 walls, 12% gyroid, tree supports under the two tabs on the wire's side |
| PodShoe | TPU 95A | 2 walls, 12% gyroid, no supports |
| Boot, NoseCap | TPU 95A | 4 walls, 15% fill, no supports |

12% is a starting guess. The softness squares decide it.

**Print these first:**
1. [SealCornerBase](stl/coupons/SealCornerBase.stl), [SealCornerShell](stl/coupons/SealCornerShell.stl) and [NoseSlot](stl/coupons/NoseSlot.stl) in ASA: 18 g and 54 min. Check the seal, the nut and the real antenna. Measure the shrinkage. **Printed December 29. They fit; the shrinkage was not reported.**
2. The [three squares](stl/tests/) in TPU: 11 g and 1 h 2 min. One, two and three notches mean 8, 14 and 22% gyroid. The slicer needs that set for each square.

Then follow the [test plan](TEST-PLAN.md).

## Not known yet

- **Bridge strength:** about 40 kg per pod end, a rough estimate from an assumed 10 MPa. It needs a pull test.
- **ASA in the cold:** we found no impact figure.
- **Antenna:** 8.5 mm thick, measured by Cody, and it fits the printed slot. Its length and width were not measured; the drawing assumes 28 x 28 mm.
- **Wire length:** one length does not suit all three necks. Two do.
- **Battery:** no cell is chosen by part number, and its protection, plug and polarity are not checked.
- **GPS** through the thicker nose and its cap is not tested.
- **Patent:** the idea of a soft cover over the strap came from looking at Halter's collar. Its look is protected by [USD1089882S1](https://patents.google.com/patent/USD1089882S1/en). Get a proper check before selling any.
- **The other four collars** still use the platform's old lids. Move them only after Falcon's parts fit.

## Rebuild

```sh
cd hardware/research-r1/falcon/soft
PY="$HOME/pannier-venv/bin/python -B"       # venv with ../../platform/cad/requirements.txt
$PY cad/build.py                            # writes stl/, except stl/tests/
$PY cad/check.py > checks.txt               # exits 1 if a check fails
```

The numbers are in [collar.py](collar.py) and [soft.py](cad/soft.py). `cad/pods.py` and `cad/parts.py` are changed copies of the platform's. Everything else comes from [../../platform/cad](../../platform/cad).
