# Pannier 12A

**Superseded by [Pannier 13A](../pannier13/README.md), which puts the pods closer together. Nothing here has been printed, fitted or powered.** It replaces [Pannier 11A](../pannier/README.md). This is a bench prototype. Keep it off animals.

![Pannier 11A on the left and 12A on the right, same scale, on a 107 cm neck](images/compare.jpg)

| | Dimple 09D | Pannier 11A | Pannier 12A |
| --- | ---: | ---: | ---: |
| Pods, mm (round the neck × along it × thick) | 156 × 92 × 33 | 152 × 90 × 32 | **76 × 124 × 30** and **26** |
| Outline volume of both side pods | | 881 cm³ | **531 cm³** |
| Pod edge lift off a 107 cm neck, before 7 mm of strap and clamp | | 16 mm | **2 mm** |
| Throat weight, estimated | 604 g | 568 g | **295 g** |
| Collar, estimated | 1365 g | 1360 g | **1018 g** |
| Filament | 607 g | 332 g | **236 g** |
| Print time, same slicer profile | 26.2 h | 13.7 h | **10.4 h** |

The project target is 1.2 kg. Bought parts are partly estimated, so weigh them.

## What changed

- **Pods turned.** The long side runs along the neck, where the hide is nearly straight. Only 76 mm wraps round it.
- **Each pod is sized to its contents.** Its inside is the opening you can see below, with 0.8 mm over the tallest part.
- **Lower on the neck.** Each pod sits at 21% of the neck's girth from the ridge: 158, 225 and 273 mm of strap on 75, 107 and 130 cm necks. They are nearer mid-neck, so one steel bar can do the work of two.
- **GPS antenna on top.** The pods now face sideways, so the antenna moved to a small pad at the nape. It is about 35 g with its potting and stands 11 mm above the strap.
- **One clamp shape for every neck.** At this height the hide is flat enough that small, medium and large versions would differ by about 1 mm.
- **Lids close from the neck side.** No screw heads, screw holes or seal on the outside face.

![The collar on a model neck](images/nape.jpg)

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

- With one bar, the collar comes back from a knock of about 70° on all three necks. 11A needed two bars for 50 to 88°.
- The throat weight must be slid 15 to 27 mm toward the tracker pod to level the two pods. Left in the middle, the collar turns about 12°.
- A 3 in bar comes back from about 57° and saves 64 g. A 2 in bar does not work.
- With the head down, the collar is pulled along the neck far harder than the weight centres it. Strap tension has to hold it.
- Steeper panels cost some sun: about 1.56 times one level panel on a clear 21 December at 37° N. 11A had 1.64 to 1.82.
- Estimated harvest is 1.9 to 2.6 times the known 300 mAh daily load at 37° N, but only 1.1 to 1.9 times at 46° N. Reserve is still about 19 days. The target is 60.

## Test and print, in this order

1. **Balance, before printing.** Tape 210 g and 300 g to a strap at 21% of the girth either side of its middle. Try 0, 230 and 290 g at the throat, head up and head down.
2. **Measure** the GNSS patch, a plugged Qwiic lead, the MAX-M10S height and the cable. The drawing assumes 28 × 28 × 8 mm, 5.3 mm, 17 mm above the board and 6.2 mm. Also check which edges the buzzer and driver leads leave from. Those plugs are not in the drawing.
3. **Seal corner,** about 10 g and 51 min. It includes the cable groove, the weakest place: [base](stl/coupons/SealCornerBase.stl) and [shell](stl/coupons/SealCornerShell.stl).
4. **Battery pod,** about 82 g and 3.3 h: [BatteryBase](stl/BatteryBase.stl), [BatteryShell](stl/BatteryShell.stl), one [PanelFrame](stl/PanelFrame.stl) and one [PodSaddle](stl/PodSaddle.stl).
5. **The rest:** [TrackerBase](stl/TrackerBase.stl), [TrackerShell](stl/TrackerShell.stl), the second frame and saddle, [ThroatShoe](stl/ThroatShoe.stl), [ThroatSaddle](stl/ThroatSaddle.stl) and [NapePad](stl/NapePad.stl).
6. **In TPU:** two [NapeKeeper](stl/NapeKeeper.stl), [CableCover](stl/CableCover.stl) and [CableCoverB](stl/CableCoverB.stl).

Use 0.2 mm layers, 4 walls, 15% infill and no supports, with every file as supplied.

## Assemble

1. Set 28 heat inserts: 14 in the tracker pod, 10 in the battery pod and 4 in the throat shoe.
2. Glue each motor to the floor. Seat each buzzer face down on its pins with a sound membrane under it. Stick a vent patch over the four small holes. Solder the leads to the driver board, then glue it on its rails.
3. Solder the near driver's lead to the carrier's spare Qwiic pads. A plug does not fit there. Screw down the carrier board, then plug in its modules. Bed the battery on thin foam between its stops.
4. Pot the GPS patch face down in the nape pad. Join its lead. Then lay the cable and the lead in the pad's groove, before anything is sewn or spliced.
5. Feed the GPS lead through the tracker's floor slot, then the cable. The other end goes into the battery pod. The jacket can end just inside, so the cores bend easily. Splice, then fill the cup round each slot with neutral-cure silicone.
6. Stick the LTE antenna inside the tracker shell. Solder each panel, bond it over its roof slot with a full ring, and glue the frame round it.
7. Lay the cord in the shell. Lower the shell on and tighten the six M3 × 12 screws from below in a cross pattern.
8. Sew the neoprene under the strap at the ridge. Sew the nape pad on top with its two keepers.
9. Cut each cover to length at the nape end, on a slant. Press the cable in and sew the cover to the strap. Seal where it meets the pad and the pod.
10. Wrap the steel bar in heat-shrink. Clamp the pods and the throat weight with M3 × 10 screws. Slide the throat weight until the pods hang level.

![A tracker pod from the neck side](images/under.jpg)

Parts are in [BOM.csv](BOM.csv).

## Not solved yet

- **Safety:** no breakaway is designed. Fit, rubbing and sealing are untested.
- **Nape pad:** it is hard, small and in the spot that rubs on feed rails. It overhangs a 44 mm strap by 6 mm on one side, so the soft neoprene under it matters. Pressure on a thin neck needs a test.
- **GPS ground:** a patch works best over a metal sheet, and this one has none. There is a flat seat to try copper foil. Compare it with the patch alone.
- **Sideways neck bends:** on a tight bend (300 mm radius) the far end of a pod could press about 3 mm into the hide. A lid screw head there stands 1.7 mm lower still.
- **Tight spots:** 0.3 mm beside the buzzer as the shell goes on and 0.8 mm over the tallest module.
- **Long seal span:** 90 mm between two lid screws beside the cable groove. 11A had 85. Leak-test a whole closed pod, not just the coupon.
- **Throat weight:** the ends of the wrapped bar face the neck, 6 mm away.
- **Charging on hold:** the charger stops near 3 °C, so a cold sunny week can still run the battery down.
- **Carrier board:** not ordered or tested.
- **Vibration left or right:** both drivers share one address, so the far side cannot buzz alone without an extra part. Sound can.
- **Before selling:** two pods joined by a bridge is close to a patented look. See [the research note](../../docs/research/collar-form-factors.md).

## Rebuild

```sh
cd hardware/pannier12
python3 -m venv ~/pannier-venv && ~/pannier-venv/bin/pip install -r cad/requirements.txt
~/pannier-venv/bin/python -B cad/build.py         # writes stl/
python3 -I print/slice.py <unpacked OrcaSlicer>   # optional, writes print/slices.csv
~/pannier-venv/bin/python -B cad/verify.py        # exits 1 if a limit is broken
~/pannier-venv/bin/python -B cad/study.py         # balance, fit, sun and wiring tables
~/pannier-venv/bin/python -B cad/render.py        # optional, also needs vtk and pillow
```

Shared dimensions are in [spec.py](cad/spec.py), pods in [pods.py](cad/pods.py), everything else in [strapkit.py](cad/strapkit.py). The license matches the rest of `hardware/` (see the root NOTICE).
