# Pannier 14C

**[Pannier 14B](../pannier14b/README.md) with the hard GPS cap back. 11 printed pieces per collar, and nothing to break out of the soft bridge. Nothing here has been printed, fitted or powered.** Keep it off animals.

**[Pannier 15A](../pannier15/README.md) moves the GPS antenna into the tracker pod.** This version stays as the fallback if the LTE radio there drowns the GPS.

**Do not print 14C as it is.** A later check of the bought parts found that the largest battery, the GPS plug's nut and the buzzer's side mouth do not fit. The fixes are in 15A only.

![Pannier 14A on the left and 14C on the right, same scale, on a 107 cm neck](images/compare.jpg)

The layout, electronics, wiring and cable seal are the same as 14A and 14B. Only the bridge and the GPS cap differ from 14B.

| | 14A | 14B | 14C |
| --- | ---: | ---: | ---: |
| Printed pieces | 14 | 10 | **11** |
| Different printed parts | 12 | 9 | **10** |
| Rib sets to break out | 0 | 3, one in soft TPU | **2, both in hard PETG** |
| Glued printed joints | 2 | 0 | **0** |
| Filament and print time, one at a time | 234 g, 10.8 h | 218 g, 9.9 h | **217 g, 9.9 h** |
| Collar, estimated | 1257 g | 1288 g | **1288 g** |
| Still pulled upright after a knock of (small, middle, large neck) | 60°, 46°, 40° | 80°, 62°, 55° | **82°, 63°, 56°** |

## Why the cap came back

![The soft bridge, the hard GPS cap and the antenna, pulled apart](images/cap.jpg)

- **14B's pocket needed ribs.** They were soft TPU in a small, deep hole, so they could tear or stick.
- **The cap prints open side up with no ribs.** It pushes up through the bridge's window from below. Its flange is trapped between the bridge and the strap, so there is no glue.
- **It holds the antenna better.** 1.6 mm of hard PETG covers it, in place of 2 mm of soft TPU that could press on it.

## The three pieces that went from 14A

| Gone | How | What it costs |
| --- | --- | --- |
| Two solar panel frames | Each lid now has a tray for its panel | Ribs to break out of each tray, and a rougher face to tape to |
| Throat tray | The strap clamps straight to the steel | The bar needs four plain holes and paint |

![The tray in a lid as it prints, with the ribs that break out in red](images/lid-ribs.jpg)
![The throat bar, strap and clamp, seen from outside](images/throat.jpg)

- **The ribs are part of the two lid files.** Print everything with supports off. They stop 0.2 mm short of the face they hold up and hang on by small tabs.
- **The bar needs no threads.** M3 × 20 screws go in from outside, through the steel, into nuts in the plastic clamp. By the drawing, their tips stop 0.9 mm or more inside the plastic on the neck side.
- **The bar is 4 1/2 in long, not 4.** Without the tray the throat was too light. That is why the collar gained 31 g.

## Can it all be printed or bought?

Yes, except two things that are made to order and one that is cut to size.

| Source | What |
| --- | --- |
| Printed on a P2S | 11 pieces per collar, supports off: 8 in PETG, 3 in TPU |
| Off the shelf | Screws, nuts, O-rings, strap, neoprene, tapes, short Qwiic cables, modules, panels, battery |
| Made to order | The [carrier board](../carrier/SPEC.md) and one cable harness, to [WIRING.csv](WIRING.csv) |
| Cut to size | The throat bar, 2 × 4 1/2 in with four 4 mm holes: two laser-cut 1/4 in plates stacked, or one 1/2 in bar drilled |

**For 20 collars:** 31 plates, 154 h of printing, 4.1 kg of PETG and 0.25 kg of TPU, from slicing every full plate ([batch.csv](print/batch.csv)). The longest plate is 8.0 h. Quantities with spares are in [BOM.csv](BOM.csv).

## How it goes together

- **Nuts, not inserts.** Thin square nuts slide into side pockets.
- **The strap holds the bridge.** It threads through two slots, like a belt loop, and traps the GPS cap. The neoprene threads on the same way.
- **The cable drops in.** A soft split boot goes round the finished cable and drops into a notch in the pod's rim. The lid's O-ring closes over it. A cable tie and rubber tape grip the cable. The boot's middle is cut open with a blade, because a printed gap would leak.
- **A stock O-ring,** AS568-047 in soft 50A silicone. An ordinary 70A ring is stiff enough to push the lid open between screws.
- **Buzzer and vibration driver are stacked** and join with a short stock cable.
- **Battery and solar plugs differ,** so they cannot be swapped.

![A tracker pod with the boot in its notch and the O-ring over it](images/tracker.jpg)
![The bridge from below, with the antenna in its cap and the strap slots](images/bridge-under.jpg)

## Build one, then three, then the rest

Do not print 20 sets first. The boot seal is new and has not been tested.

1. **Balance, before printing.** Tape 215 g and 310 g to a strap, 78 mm either side of its middle, and 50 g in the middle. Try 430, 590 and 690 g at the throat, head up and head down.
2. **Measure** the GNSS patch, the strap's thickness, the cable, a Qwiic plug and the MAX-M10S height. The drawing assumes 28 × 28 × 8, 3 to 4, 6.2, 3.1 and 17 mm.
3. **Seal corner,** 12 g and 54 min: [base](stl/coupons/SealCornerBase.stl) and [shell](stl/coupons/SealCornerShell.stl), with one [boot](stl/BootTracker.stl). Check that nuts slide in and the boot fits. Tighten a screw into the pod-clamp nut until it fails, and note the torque. Only 1.8 mm of plastic holds that nut.
4. **Tray corner,** 5 g and 22 min: [coupon](stl/coupons/TrayCorner.stl). Break the ribs out and check that the face is flat enough for foam tape. Then print one [bridge](stl/Bridge.stl) and one [cap](stl/PatchCap.stl), and check that the cap pushes in and stays.
5. **Dunk test.** Close an empty tracker pod with paper inside, a short cable and a GPS lead in the boot, and the panel slot, sound holes and vent holes taped over. Hold it under water for 30 min. The tracker boot is the harder one, because two leads pass through it.
6. **One whole collar** on the bench.
7. **Three collars,** timed. Order the other 17 carrier boards and harnesses only after these work.
8. **The other 17.**

Use 0.2 mm layers, 4 walls, 15% infill and supports off, with every file as supplied.

## Assemble

Do each step for the whole batch before the next.

**Boards**
1. Solder a plug lead to each solar panel, a motor to each driver board, and the Kit's battery lead to the carrier.
2. Cut the pull-up jumper on each buzzer. Set the second buzzer's address to 0x5B.
3. Power each set on the bench before it goes in a pod.

**Printed parts**

4. Break the ribs out of both trays. Trim the stubs. Scrape the tray flat.

**Pods**

5. Stick a sound membrane and a vent patch inside each base. Seat the buzzer face down on its pins with a drop of glue. Tape the driver on its back. Glue the motor to the floor. Join the two boards with a 50 mm Qwiic cable.
6. Slide nuts into the carrier posts and screw the carrier down. Plug in the modules. Bed the battery on thin foam between its stops.
7. Stick the LTE antenna inside the tracker shell, its lower edge bent onto the slope. Bond each panel into its tray with 0.64 mm foam tape: a full ring round the wire slot, and strips to the edges.

**Nape**

8. Join the GPS lead to the patch and shrink the joint. Press the patch, sky side first, into the cap. Fill behind it with rubber tape.
9. Push the cap up through the bridge's window from below. Press the lead into its groove and the cable into the tube.
10. Cut each boot open along its underside, joining its two printed slits. Lay the bridge flat. Put the [spacer](stl/tools/BootSpacer1070.stl) for the cow's neck, or the next smaller size, beside the tube. Press the boots on against its feet, with the GPS lead beside the cable in the tracker boot. Work a little rubber tape into the cut and between the two leads.
11. In each boot's inner sleeve only, wrap one turn of 7 mm rubber tape round the leads. Tighten a cable tie over it.
12. Cut the neoprene with the [template](stl/tools/PadTemplate.stl).
13. Thread the plain end of the strap **up** through the first neoprene slit, over the bridge's end bar, **down** through its slot, under the GPS cap, **up** through the second slot, over the bar, and **down** through the second slit.

**Join**

14. Clamp both bases to the strap, 1 mm from each end of the neoprene. That sets the 80 mm between pods. Tighten the screws until just snug, about 0.25 N m.
15. Push the boots down into their notches. Plug everything in.
16. Lay the O-rings in the shells. Lower the shells on and tighten the six M3 × 16 screws from below in a cross pattern.
17. Slide four nuts into the throat clamp. Put it on the neck side of the strap and the steel on the outside. Join them with M3 × 20 screws from outside. **Never use longer ones,** they point at the neck. Slide it until the pods hang level.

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
- **Ribs:** whether they break out cleanly is untested. If the tray corner comes out badly, use a flat lid with no rim, which needs none but leaves the panel's edges unguarded.
- **Panel bond:** the tray's face prints over ribs, so it will be rougher than 14A's. Water under the panel can reach the wire slot. Include a bonded panel in a second dunk test.
- **Throat bar:** bare steel edges face the animal's chest. Round them, paint the bar, and seal the joint between stacked plates. The grip on the strap is untested, and shaking could loosen the screws.
- **Lid stiffness:** lid screws are up to 92 mm apart. By estimate a 50A ring keeps about 14% squeeze at the middle of that run, from 27% at the screws.
- **Balance:** a large neck gives 55°, above the 40° limit I chose. It drops to 38° if the parts above the throat are 5% heavier, and to 31° if the throat is also 5% lighter. Weigh the finished parts.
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
cd hardware/pannier14c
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
