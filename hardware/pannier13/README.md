# Pannier 13A

**Superseded by [Pannier 14A](../pannier14/README.md), the same layout made for building 20 by hand. Nothing here has been printed, fitted or powered.** It replaces [Pannier 12A](../pannier12/README.md). This is a bench prototype. Keep it off animals.

![Pannier 12A on the left and 13A on the right, same scale, on a 107 cm neck](images/compare.jpg)

The only wires outside a pod are the ones that cross the nape. This version puts the pods as close together as the parts and the balance allow, to keep those short.

| | Pannier 11A | Pannier 12A | Pannier 13A |
| --- | ---: | ---: | ---: |
| Cable between the pods, on 75, 107 and 130 cm necks | | 253, 387, 484 mm | **106, 101, 99 mm** |
| Printed parts at the nape | | 5 | **2** |
| Pods, mm (round the neck × along it × thick) | 152 × 90 × 32 | 76 × 124 × 30 and 26 | same as 12A |
| Pod edge lift off a 107 cm neck, before 7 mm of strap and clamp | 16 mm | 2 mm | **6 mm** |
| Still pulled upright after a knock of (small, middle, large neck) | | 66°, 66°, 66° | **64°, 51°, 44°** |
| Throat weight, estimated | 568 g | 295 g | **561 g** |
| Collar, estimated | 1360 g | 1018 g | **1247 g** |
| Filament | 332 g | 236 g | **226 g** |
| Print time, same slicer profile | 13.7 h | 10.4 h | **9.4 h** |

The project target is 1.2 kg, so this is slightly over. Bought parts are partly estimated, so weigh them.

## What changed from 12A

- **Pods close to the ridge.** There is 80 mm of open strap between them on every neck. In 12A it was 240 to 470 mm.
- **One cable length for every neck.** Only the strap below the pods changes with size.
- **The cable runs straight across** in a soft tube, with no side steps.
- **One soft bridge.** It carries the cable, covers the strap at the ridge and holds down the GPS cap. It replaces two covers and two keepers.
- **A heavier throat weight.** Higher pods are more top-heavy. The bar is 1/2 in thick, not 1/4.
- **A new pod clamp shape.** The hide curves more here. One shape still fits all three necks.

The pods are the same except for the cable groove. It now slopes, so the cable enters each pod within 2° of straight.

### Why 80 mm

Each step closer gives up some balance. These are with the 1/2 in bar, from [study.py](cad/study.py):

| Open strap | Still pulled upright after a knock of (small, middle, large neck) | Pod edge lift |
| ---: | --- | ---: |
| 60 mm | 56°, 44°, 39° | 7.6 mm |
| **80 mm** | **64°, 50°, 44°** | **6.5 mm** |
| 100 mm | 73°, 56°, 49° | 5.7 mm |
| 120 mm | always, 62°, 54° | 5.0 mm |

"Pulled upright" means by at least 0.2 N, a judgement about what beats friction.

At 60 mm there is no room to sew the bridge down beside the 31 mm GPS cap.

![The collar on a model neck](images/nape.jpg)
![The bridge from below, with the GPS cap, cable and antenna lead](images/bridge-under.jpg)

## Power

One battery powers everything through one 8-core cable over the nape, as in 11A. No wire crosses the buckle.

| Pod | Holds |
| --- | --- |
| Tracker | Carrier board, tracker, GNSS receiver, LTE antenna, charger, solar panel, buzzer, vibration motor |
| Battery | 6600 mAh battery with fuse and temperature sensor, solar panel, buzzer, vibration motor |

| Core | Carries |
| --- | --- |
| Red | Battery + (fused at the battery) |
| Green and blue | Ground, doubled |
| Brown | Solar panel + from the battery pod |
| Grey | Battery temperature |
| Pink | Switched 3.3 V for the far buzzer and motor |
| White and yellow | Sound and vibration control |

This is not the pin order of the carrier's harness plug. Splice brown to the panel plug and pink to the right cue plug. Leave the harness INT pin and one BAT+ pin empty.

- **If the cable is cut,** the battery pod goes silent. The tracker runs from its own panel in daylight, may brown out during LTE peaks, and stops at night.
- **If the GPS lead is cut,** everything else still works but position is lost.
- Firmware must treat either as a fault and stop all cues. That is not written yet.
- The carrier limits the far buzzer and motor to about 250 mA, so sound and vibration must take turns.

![Inside the tracker pod](images/tracker.jpg)
![Inside the battery pod](images/battery.jpg)

## Balance and sun, from models

[study.py](cad/study.py) uses a smooth oval neck with no friction or movement.

- For small knocks the collar centres itself harder than 12A: 1.0 to 1.7 N at 10° against about 0.5 N.
- **For big knocks it is weaker.** Past about 64°, 51° and 44° on small, middle and large necks there is almost no pull either way, so it may stay where it was pushed. 12A held to 66°.
- With 5% more mass above the throat those become 54°, 41° and 35°. If the throat is also 5% light, 49°, 36° and 30°. Weigh the finished parts.
- A 5 in bar pulls it upright from any knock in the model, but adds 129 g and needs a longer throat holder.
- The throat weight must be slid 7 to 10 mm toward the tracker pod to level the two pods.
- If the throat weight is lost, the collar turns upside down.
- With the head down, the collar is pulled along the neck far harder than the weight centres it. Strap tension has to hold it.
- Flatter panels gain some sun: 1.82 to 1.87 times one level panel on a clear 21 December at 37° N. 12A had 1.56.
- Estimated harvest is 2.5 to 3.1 times the known 300 mAh daily load at 37° N, and 1.4 to 2.1 times at 46° N. Reserve is still about 19 days. The target is 60.

## Test and print, in this order

1. **Balance, before printing.** Tape 210 g and 300 g to a strap, 78 mm either side of its middle, and 50 g in the middle. Try 430, 560 and 690 g at the throat, head up and head down.
2. **Measure** the GNSS patch, a plugged Qwiic lead, the MAX-M10S height and the cable. The drawing assumes 28 × 28 × 8 mm, 5.3 mm, 17 mm above the board and 6.2 mm. Also check which edges the buzzer and driver leads leave from. Those plugs are not in the drawing.
3. **Seal corner,** about 10 g and 51 min. It includes the cable groove, the weakest place: [base](stl/coupons/SealCornerBase.stl) and [shell](stl/coupons/SealCornerShell.stl).
4. **Battery pod,** about 84 g and 3.4 h: [BatteryBase](stl/BatteryBase.stl), [BatteryShell](stl/BatteryShell.stl), one [PanelFrame](stl/PanelFrame.stl) and one [PodSaddle](stl/PodSaddle.stl).
5. **The rest:** [TrackerBase](stl/TrackerBase.stl), [TrackerShell](stl/TrackerShell.stl), the second frame and saddle, [ThroatShoe](stl/ThroatShoe.stl), [ThroatSaddle](stl/ThroatSaddle.stl) and [PatchCap](stl/PatchCap.stl).
6. **In TPU:** one [Bridge](stl/Bridge.stl).

Use 0.2 mm layers, 4 walls, 15% infill and no supports, with every file as supplied.

## Assemble

The bridge and cable must be fitted on a curve. Work over a former about 15 to 17 cm across, such as a drain pipe, and leave the collar on it until the silicone has cured.

1. Set 28 heat inserts: 14 in the tracker pod, 10 in the battery pod and 4 in the throat shoe.
2. **GPS lead first.** Start with the bare tracker base. Push the lead's small U.FL end out through the floor slot from inside. The large SMA end does not fit through, so it stays in the pod.
3. Join the U.FL end to the patch. Pot the patch face down in the cap. Push the cap up through the bridge's window from below and lay the lead in its groove. Press the middle of the cable into the tube.
4. Sew the bridge to the strap at the ridge. Then fix the neoprene under the strap, over those stitches, with its own seam round the edge. No thread should touch the hide.
5. Lay the strap over the former. Feed the cable ends into the two bases. Clamp the bases to the strap with 80 mm of strap between them.
6. Set **106 mm of cable** between the pods. That suits every neck. Leave a loop of about 20 mm of loose cores inside each pod. Fill the cup round each slot, and the gaps at the ends of the tube, with neutral-cure silicone. Let it cure.
7. Glue each motor to the floor. Seat each buzzer face down on its pins with a sound membrane under it. Stick a vent patch over the four small holes. Solder the leads to the driver board, then glue it on its rails.
8. Solder the near driver's lead to the carrier's spare Qwiic pads. A plug does not fit there. Screw down the carrier board, then plug in its modules and the GPS lead. Bed the battery on thin foam between its stops. Splice the cable.
9. Stick the LTE antenna inside the tracker shell. Solder each panel, bond it over its roof slot with a full ring, and glue the frame round it.
10. Lay the cord in the shell. Lower the shell on and tighten the six M3 × 12 screws from below in a cross pattern.
11. Paint the steel bar and wrap it in heat-shrink. The pocket has 1 mm a side for this. Clamp the throat weight with M3 × 10 screws. Slide it until the pods hang level.

![A tracker pod from the neck side](images/under.jpg)

Parts are in [BOM.csv](BOM.csv).

## Not solved yet

- **Safety:** no breakaway is designed. Fit, rubbing and sealing are untested.
- **Weight near the ridge:** both pods now rest on the upper neck, and their clamps end 40 mm from the ridge. Pressure there needs a test, thin necks first.
- **Nape cap:** it is hard and sits on the ridge, about 20 mm above the hide with the neoprene under it. The pods beside it are about as high on a large neck and lower on the others, so it can rub on feed rails.
- **GPS view:** the pods hide up to 3° of sky to each side of the antenna. Test reception against an open patch.
- **Laying it flat:** the cable is set for a curve and is about 25 mm longer than the strap under it. Do not press the collar flat. It would bow the bridge up and work the silicone.
- **Tube ends:** the tube prints straight and is bent over the neck. Slots make it about 4 times softer, but its last 12 mm past the stitches is held only by the cable and silicone, which grips TPU poorly. A few mm of bare cable may show there.
- **GPS ground:** a patch works best over a metal sheet, and this one has none. There is a flat seat to try copper foil. Compare it with the patch alone.
- **Sideways neck bends:** on a tight bend (300 mm radius) the far end of a pod could press about 3 mm into the hide. A lid screw head there stands 1.7 mm lower still.
- **Tight spots:** 0.3 mm beside the buzzer as the shell goes on and 0.8 mm over the tallest module.
- **Long seal span:** 90 mm between two lid screws beside the cable groove. 11A had 85. Leak-test a whole closed pod, not just the coupon.
- **Throat weight:** it hangs 22 mm below the hide. The ends of the wrapped bar face the neck, 6 mm away.
- **Charging on hold:** the charger stops near 3 °C, so a cold sunny week can still run the battery down.
- **Carrier board:** not ordered or tested.
- **Vibration left or right:** both drivers share one address, so the far side cannot buzz alone without an extra part. Sound can.
- **Before selling:** two pods joined by a bridge is close to a patented look. See [the research note](../../docs/research/collar-form-factors.md).

## Rebuild

```sh
cd hardware/pannier13
python3 -m venv ~/pannier-venv && ~/pannier-venv/bin/pip install -r cad/requirements.txt
~/pannier-venv/bin/python -B cad/build.py         # writes stl/
python3 -I print/slice.py <unpacked OrcaSlicer>   # optional, writes print/slices.csv
~/pannier-venv/bin/python -B cad/verify.py        # exits 1 if a limit is broken
~/pannier-venv/bin/python -B cad/study.py         # balance, fit, sun and wiring tables
~/pannier-venv/bin/python -B cad/render.py        # optional, also needs vtk and pillow
~/pannier-venv/bin/python -B cad/compare_image.py # optional, the picture at the top
```

Shared dimensions are in [spec.py](cad/spec.py), pods in [pods.py](cad/pods.py), everything else in [strapkit.py](cad/strapkit.py). The license matches the rest of `hardware/` (see the root NOTICE).
