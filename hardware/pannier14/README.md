# Pannier 14A

**The version of [Pannier 13A](../pannier13/README.md) for building 20 by hand. Nothing here has been printed, fitted or powered.** Keep it off animals.

Superseded by [Pannier 14C](../pannier14c/README.md), which has 11 printed pieces, not 14.

![Pannier 13A on the left and 14A on the right, same scale, on a 107 cm neck](images/compare.jpg)

Same layout, balance and electronics as 13A. What changed is how it goes together.

| Handwork per collar | 13A | 14A |
| --- | ---: | ---: |
| Heat-set inserts | 28 | **0** (28 nuts slide in from the side) |
| Hand stitches through the strap | 24, plus the neoprene seam | **0** |
| Cable cores to splice | 8 | **0** |
| Wet silicone seals and curing time | 3 places, about a day | **0** |
| Solder joints | about 34 | **about 10** |
| Screw sizes | 3 | 3 |
| Work at the bench (a guess, not timed) | 3 to 5 h | **about 2 h** |

| | 13A | 14A |
| --- | ---: | ---: |
| Cable between the pods on 75, 107 and 130 cm necks | 106, 101, 99 mm | **113, 106, 102 mm** |
| Still pulled upright after a knock of (small, middle, large neck) | 64°, 51°, 44° | **60°, 46°, 40°** |
| Collar, estimated | 1247 g | **1257 g** |
| Filament and print time, one at a time | 226 g, 9.4 h | **234 g, 10.8 h** |

## Can it all be printed or bought?

Yes, except two things that are made to order and one that is cut to size.

| Source | What |
| --- | --- |
| Printed on a P2S | 14 parts per collar, no supports: 11 in PETG, 3 in TPU |
| Off the shelf | Screws, nuts, O-rings, strap, neoprene, tapes, short Qwiic cables, modules, panels, battery |
| Made to order | The [carrier board](../carrier/SPEC.md) and one cable harness, to [WIRING.csv](WIRING.csv) |
| Cut to size | 4 in of 2 × 1/2 in steel bar |

**For 20 collars:** 43 plates, 163 h of printing, 4.5 kg of PETG and 0.25 kg of TPU, from slicing every full plate ([batch.csv](print/batch.csv)). The longest plate is 7.4 h. Quantities with spares are in [BOM.csv](BOM.csv).

## What changed from 13A

- **Nuts, not inserts.** Thin square nuts slide into side pockets.
- **The strap holds the bridge.** It threads through two slots, like a belt loop, and traps the GPS cap. The neoprene threads on the same way.
- **The cable drops in.** A soft split boot goes round the finished cable and drops into a notch in the pod's rim. The lid's O-ring closes over it. A cable tie and rubber tape grip the cable. The boot's middle is cut open with a blade, because a printed gap would leak.
- **A stock O-ring,** AS568-047, not cut cord. Use soft 50A silicone. An ordinary 70A ring is stiff enough to push the lid open between screws.
- **Buzzer and vibration driver are stacked** and join with a short stock cable.
- **Battery and solar plugs differ,** so they cannot be swapped.

![A tracker pod with the boot in its notch and the O-ring over it](images/tracker.jpg)
![The bridge from below, with the strap slots](images/bridge-under.jpg)

## Build one, then three, then the rest

Do not print 20 sets first. The boot seal is new and has not been tested.

1. **Balance, before printing.** Tape 210 g and 305 g to a strap, 78 mm either side of its middle, and 50 g in the middle. Try 430, 560 and 690 g at the throat, head up and head down.
2. **Measure** the GNSS patch, the strap's thickness, the cable, a Qwiic plug and the MAX-M10S height. The drawing assumes 28 × 28 × 8, 3 to 4, 6.2, 3.1 and 17 mm.
3. **Seal corner,** 12 g and 54 min: [base](stl/coupons/SealCornerBase.stl) and [shell](stl/coupons/SealCornerShell.stl), with one [boot](stl/BootTracker.stl). Check that nuts slide in and the boot fits. Tighten a screw into the pod-clamp nut until it fails, and note the torque. Only 1.8 mm of plastic holds that nut.
4. **Dunk test.** Close an empty tracker pod with paper inside, a short cable and a GPS lead in the boot, and the panel slot, sound holes and vent holes taped over. Hold it under water for 30 min. The tracker boot is the harder one, because two leads pass through it.
5. **One whole collar** on the bench.
6. **Three collars,** timed. Order the other 17 carrier boards and harnesses only after these work.
7. **The other 17.**

Use 0.2 mm layers, 4 walls, 15% infill and no supports, with every file as supplied.

## Assemble

Do each step for the whole batch before the next.

**Boards**
1. Solder a plug lead to each solar panel, a motor to each driver board, and the Kit's battery lead to the carrier.
2. Cut the pull-up jumper on each buzzer. Set the second buzzer's address to 0x5B.
3. Power each set on the bench before it goes in a pod.

**Pods**

4. Stick a sound membrane and a vent patch inside each base. Seat the buzzer face down on its pins with a drop of glue. Tape the driver on its back. Glue the motor to the floor. Join the two boards with a 50 mm Qwiic cable.
5. Slide nuts into the carrier posts and screw the carrier down. Plug in the modules. Bed the battery on thin foam between its stops.
6. Stick the LTE antenna inside the tracker shell, its lower edge bent onto the slope. Bond each panel over its roof slot with a full ring of tape. Glue the frame round it.

**Nape**

7. Join the GPS lead to the patch and shrink the joint. Press the patch face down into the cap and fill behind it with rubber tape.
8. Push the cap up through the bridge's window from below. Press the lead into its groove and the cable into the tube.
9. Cut each boot open along its underside, joining its two printed slits. Lay the bridge flat. Put the [spacer](stl/tools/BootSpacer1070.stl) for the cow's neck, or the next smaller size, beside the tube. Press the boots on against its feet, with the GPS lead beside the cable in the tracker boot. Work a little rubber tape into the cut and between the two leads.
10. In each boot's inner sleeve only, wrap one turn of 7 mm rubber tape round the leads. Tighten a cable tie over it.
11. Cut the neoprene with the [template](stl/tools/PadTemplate.stl).
12. Thread the plain end of the strap **up** through the first neoprene slit, over the bridge's end bar, **down** through its slot, under the GPS cap, **up** through the second slot, over the bar, and **down** through the second slit.

**Join**

13. Clamp both bases to the strap, 1 mm from each end of the neoprene. That sets the 80 mm between pods. Tighten the screws until just snug, about 0.25 N m.
14. Push the boots down into their notches. Plug everything in.
15. Lay the O-rings in the shells. Lower the shells on and tighten the six M3 × 16 screws from below in a cross pattern.
16. Clamp the wrapped steel bar at the throat with M3 × 16 screws. Slide it until the pods hang level.

![Inside the battery pod](images/battery.jpg)
![A tracker pod from the neck side](images/under.jpg)

## Power

One battery powers everything through one 8-core cable over the nape. No wire crosses the buckle. Pins and colours are in [WIRING.csv](WIRING.csv).

| Pod | Holds |
| --- | --- |
| Tracker | Carrier board, tracker, GNSS receiver, LTE antenna, charger, solar panel, buzzer, vibration motor |
| Battery | 6600 mAh battery with fuse and temperature sensor, solar panel, buzzer, vibration motor |

- **If the cable is cut,** the battery pod goes silent. The tracker runs from its own panel in daylight, may brown out during LTE peaks, and stops at night.
- **If the GPS lead is cut,** everything else still works but position is lost.
- Firmware must treat either as a fault and stop all cues. That is not written yet.
- One 250 mA limit covers both buzzers and both motors together. Sound and vibration must take turns. Check on the bench that both motors can start at once.
- Ground is doubled. Battery + is one core, not the two the carrier allows for, because the cable's other cores are all in use.
- The 2 A fuse is a proposal.

## Not solved yet

- **Battery choice:** this uses the 6600 mAh pack, which [bom.md](../bom.md) lists as not approved. The plan of record, two 18650 cells, needs a different battery pod.
- **The boot seal** is TPU on PETG with rubber tape. Water could creep along printed layer lines. If the dunk test fails, smear silicone grease on the boot, then try a cast silicone boot.
- **Lid stiffness:** lid screws are up to 92 mm apart. By estimate a 50A ring keeps 12 to 14% squeeze at the middle of that run, from 27% at the screws.
- **Balance:** 40° on a large neck is right at the limit I chose. It drops to 33° if the parts above the throat are 5% heavier, and to 28° if the throat is also 5% lighter. Weigh the finished parts.
- **Neoprene ends:** only 5.5 mm of neoprene lies outside each slit. It may tear. Use nylon-faced sheet.
- **Bridge bars:** two 1.4 mm TPU bars press into the neoprene beside the ridge. Check the hide there.
- **Cable slack:** up to 7 mm spare on necks between two spacer sizes. It can bow up.
- **Safety:** the strap's own buckle closes the collar. No breakaway is designed. Fit, rubbing and pressure near the ridge are untested, thin necks first.
- **Nape cap:** hard, and about 20 mm above the hide. It can rub on feed rails.
- **GPS:** the patch has no metal ground sheet. Compare it with an open patch.
- **If the throat weight is lost,** the collar turns upside down.
- **Charging on hold:** the charger stops near 3 °C. Reserve without sun is about 19 days. The target is 60.
- **Carrier board:** not ordered or tested. Order one or two first.
- **Vibration left or right:** both drivers share one address, so the far side cannot buzz alone. Sound can.
- **Before selling:** two pods joined by a bridge is close to a patented look. See [the research note](../../docs/research/collar-form-factors.md).

## Rebuild

```sh
cd hardware/pannier14
python3 -m venv ~/pannier-venv && ~/pannier-venv/bin/pip install -r cad/requirements.txt
~/pannier-venv/bin/python -B cad/build.py         # writes stl/
python3 -I print/slice.py <unpacked OrcaSlicer>   # optional, writes print/slices.csv
python3 -I print/batch.py <unpacked OrcaSlicer>   # optional, writes print/batch.csv for 20
~/pannier-venv/bin/python -B cad/verify.py        # exits 1 if a limit is broken
~/pannier-venv/bin/python -B cad/study.py         # balance, fit, sun and wiring tables
~/pannier-venv/bin/python -B cad/render.py        # optional, also needs vtk and pillow
~/pannier-venv/bin/python -B cad/compare_image.py # optional, the picture at the top
```

Shared dimensions are in [spec.py](cad/spec.py), pods in [pods.py](cad/pods.py), everything else in [strapkit.py](cad/strapkit.py). The license matches the rest of `hardware/` (see the root NOTICE).
