# Pannier 15A

**[Pannier 14C](../pannier14c/README.md) with the GPS antenna built into the tracker pod. 10 printed pieces per collar, and one cable outside the pods. Nothing here has been printed, fitted or powered.** Keep it off animals.

![Pannier 14C on the left and 15A on the right, same scale, on a 107 cm neck](images/compare.jpg)

The O-rings, saddles, throat and electronics are the same as 14C. The lids, bases, bridge and cable boot are new. The battery pod is 1 mm taller, because the largest battery did not fit 14C's.

| | 14A | 14C | 15A |
| --- | ---: | ---: | ---: |
| Printed pieces | 14 | 11 | **10** |
| Different printed parts | 12 | 10 | **8** |
| Leads outside the pods | 2 | 2 | **1** |
| Hard parts on top of the ridge | 1 | 1 | **0** |
| Filament and print time, one at a time | 234 g, 10.8 h | 217 g, 9.9 h | **216 g, 9.8 h** |
| Collar, estimated | 1257 g | 1288 g | **1286 g** |
| Still pulled upright after a knock of (small, middle, large neck) | 60°, 46°, 40° | 82°, 63°, 56° | **179°, 69°, 62°** |

## The nose

![The tracker pod with the antenna sliding into its nose](images/nose.jpg)

- **It cancels the pod's lean.** The pods lean 59°, 47° and 41° on the three necks. The slot leans 50° the other way, so the antenna faces 9°, 3° and 9° off straight up.
- **Sky view:** by calculation it sees 94%, 98% and 94% of the sky above 10°. That counts what no pod hides within 80° of straight out from the antenna. It is not a signal test.
- **The antenna slides in from below,** outside the pod's seal. Its thin lead goes straight from its upper edge into the pod. Rubber tape and silicone close the hole and the mouth, which faces down.
- **It adds no part and no seal ring.** The nose is all in the lid, outside 14C's O-ring.
- **It stands 21.5 mm out and 31.4 mm wide,** over the strap. On the drawing it clears the neoprene by 2 mm and the strap by 7 mm or more.

![A cut through the nose and pod, with the antenna in gold](images/nose-cut.jpg)

## Do the bought parts fit?

On the drawing, yes, at the largest size each source gives. No real part has been tried in a print.

| Part | Size used, mm | Closest gap, mm | Where the size comes from |
| --- | --- | --- | --- |
| Battery, Adafruit 353 | 70 × 56.5 × 19 | 0.2 to its stops | [Maker's drawing](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7152/2375_ICR18650%206600mAh%203.7V%2020190416.pdf), largest. Adafruit lists 69 × 54 × 18 |
| Solar panel, P124 | 113.5 × 66.5 × 3.1 | 0.2 to the tray's sides | [Maker's drawing](https://voltaicsystems.com/content/P124_dwg.pdf), largest |
| GPS plug on the MAX-M10S | 9.2 across the nut | 0.75 to the lid | [Jack](https://www.farnell.com/cad/3970612.pdf) and [plug](https://www.pasternack.com/images/ProductPDF/PE4589.pdf) of the same type. SparkFun does not name its jack |
| MAX-M10S, Kit, motion sensor | 17 above the carrier | 0.8 to the lid | Board files, plus 11 mm of socket and pin |
| Buzzer | 9 round, 2.7 high, with a side mouth | 1.9 of air before the mouth | [Board file and maker's drawing](https://github.com/sparkfun/SparkFun_Qwiic_Buzzer) |
| Vibration driver | 25.8 × 17.8 × 4.6 | 1.1 to the base | [Adafruit](https://www.adafruit.com/product/2305) |
| LTE antenna | 42 × 11 × 1 | on the wall | Scaled from a photo, about 40 to 44 × 10 |
| GPS antenna, 1575R-A | 28 × 28 × 8 | 0.3 at the sides | **28 from a photo, 8 is a guess. No data sheet found** |

## Lids and throat

![The tray in a lid as it prints, with the ribs that break out in red](images/lid-ribs.jpg)
![The throat bar, strap and clamp, seen from outside](images/throat.jpg)

- **The ribs are part of the two lid files.** Print everything with supports off. They stop 0.2 mm short of the face they hold up and hang on by small tabs.
- **The bar needs no threads.** M3 × 20 screws go in from outside, through the steel, into nuts in the plastic clamp. By the drawing, their tips stop 0.9 mm or more inside the plastic on the neck side.
- **The bar is 4 1/2 in long, not 4.** Without the tray the throat was too light. That is why the collar gained 31 g.

## Can it all be printed or bought?

Yes, except two things that are made to order and one that is cut to size.

| Source | What |
| --- | --- |
| Printed on a P2S | 10 pieces per collar, supports off: 7 in PETG, 3 in TPU |
| Off the shelf | Screws, nuts, O-rings, strap, neoprene, tapes, short Qwiic cables, modules, panels, battery |
| Made to order | The [carrier board](../carrier/SPEC.md) and one cable harness, to [WIRING.csv](WIRING.csv). [One-page sheet for quotes](harness/harness-sheet.pdf) and [wire list](harness/wire-list.csv), drawn by [sheet.py](harness/sheet.py) |
| Cut to size | The throat bar, 2 × 4 1/2 in with four 4 mm holes: two laser-cut 1/4 in plates stacked, or one 1/2 in bar drilled |

**For 20 collars:** 30 plates, 155 h of printing, 4.1 kg of PETG and 0.25 kg of TPU, from slicing every full plate ([batch.csv](print/batch.csv)). The longest plate is 7.8 h. Quantities with spares are in [BOM.csv](BOM.csv).

## How it goes together

- **Nuts, not inserts.** Thin square nuts slide into side pockets.
- **The strap holds the bridge.** It threads through two slots, like a belt loop. The neoprene threads on the same way.
- **The cable drops in.** The same soft split boot fits both pods. It goes round the finished cable and drops into a notch in the pod's rim. The lid's O-ring closes over it. A cable tie and rubber tape grip the cable. The boot's middle is cut open with a blade, because a printed gap would leak.
- **A stock O-ring,** AS568-047 in soft 50A silicone. An ordinary 70A ring is stiff enough to push the lid open between screws.
- **Buzzer and vibration driver are stacked** and join with a short stock cable.
- **Battery and solar plugs differ,** so they cannot be swapped.

![A tracker pod with the boot in its notch and the O-ring over it](images/tracker.jpg)
![The bridge from below, with the cable and the strap slots](images/bridge-under.jpg)

## Build one, then three, then the rest

Do not print 20 sets first. The boot seal is new and has not been tested.

1. **Balance, before printing.** Tape 240 g and 310 g to a strap, 78 mm either side of its middle, and 25 g in the middle. Try 430, 590 and 690 g at the throat, head up and head down.
2. **GPS beside the radio, before printing.** Tape the GPS and LTE antennas 73 mm apart, middle to middle, as in the pod. Compare the satellite signal with LTE sending and silent, then again at 100 mm, as in 14C. If LTE hurts it, build 14C.
3. **Measure** the GNSS patch, the strap's thickness, the cable, a Qwiic plug and the MAX-M10S height. The drawing assumes 28 × 28 × 8, 3 to 4, 6.2, 3.1 and 17 mm. Measure the antenna's lead too: it must be about 100 mm long, and the one in the parts photo looks like 44.
4. **Seal corner,** 12 g and 54 min: [base](stl/coupons/SealCornerBase.stl) and [shell](stl/coupons/SealCornerShell.stl), with one [boot](stl/Boot.stl). Check that nuts slide in and the boot fits. Tighten a screw into the pod-clamp nut until it fails, and note the torque. Only 1.8 mm of plastic holds that nut.
5. **Nose,** 6 g and 45 min: [coupon](stl/coupons/NoseSlot.stl). Check that the real antenna slides in, that its plug goes through the hole, and that it still hears satellites through the plastic.
6. **Tray corner,** 5 g and 22 min: [coupon](stl/coupons/TrayCorner.stl). Break the ribs out and check that the face is flat enough for foam tape. Then print one [bridge](stl/Bridge.stl).
7. **Dunk test.** Close an empty tracker pod with paper inside, a short cable in the boot, the antenna sealed in the nose, and the panel slot, sound holes and vent holes taped over. Hold it under water for 30 min. The nose's lead hole is the new risk.
8. **One whole collar** on the bench.
9. **Three collars,** timed. Order the other 17 carrier boards and harnesses only after these work.
10. **The other 17.**

Use 0.2 mm layers, 4 walls, 15% infill and supports off, with every file as supplied.

## Assemble

Do each step for the whole batch before the next.

**Boards**
1. Solder a plug lead to each solar panel, a motor to each driver board, the pin strips to the MAX-M10S and motion sensor, and the Kit's battery lead to the carrier. Check + and − on every battery plug with a meter: the maker's drawing marks it as reversed.
2. Cut the pull-up jumper on each buzzer. Set the second buzzer's address to 0x5B.
3. Power each set on the bench before it goes in a pod.

**Printed parts**

4. Break the ribs out of both trays. Trim the stubs. Scrape the tray flat.

**Pods**

5. Stick two 12 mm ePTFE stickers inside each base, one over the sound holes and one over the vent holes. Lay a foam ring on the printed wall round the holes, so the buzzer's side mouth is inside it. Seat the buzzer face down on its pins with a drop of glue. Tape the driver on its back. Glue the motor to the floor. Join the two boards with a 50 mm Qwiic cable.
6. Feed the GPS lead up the groove in the nose's slot and through the hole into the lid. Slide the antenna in after it, sky side toward the outer face, until it stops. Fill the hole from inside with silicone. Pack the mouth with rubber tape and close it with silicone. Let it cure.
7. Slide nuts into the carrier posts and screw the carrier down. Plug in the modules. Screw the SMA adapter onto the MAX-M10S. Bed the battery on thin foam between its stops, with foam strips where it is loose: packs vary by up to 2.5 mm.
8. Stick the LTE antenna inside the tracker shell, its lower edge bent onto the slope. Bond each panel into its tray with 0.64 mm foam tape: a full ring round the wire slot, and strips to the edges.

**Nape**

9. Press the cable into the bridge's tube.
10. Cut each boot open along its underside, joining its two printed slits. Lay the bridge flat. Put the [spacer](stl/tools/BootSpacer1070.stl) for the cow's neck, or the next smaller size, beside the tube. Press the boots on against its feet. Work a little rubber tape into the cut.
11. In each boot's inner sleeve only, wrap one turn of 7 mm rubber tape round the cable. Tighten a cable tie over it.
12. Cut the neoprene with the [template](stl/tools/PadTemplate.stl).
13. Thread the plain end of the strap **up** through the first neoprene slit, over the bridge's end bar, **down** through its slot, under the bridge, **up** through the second slot, over the bar, and **down** through the second slit.

**Join**

14. Clamp both bases to the strap, 1 mm from each end of the neoprene. That sets the 80 mm between pods. Tighten the screws until just snug, about 0.25 N m.
15. Push the boots down into their notches. Plug everything in. Snap the GPS lead onto the SMA adapter last, because it ties the lid to the base.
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
- **The GPS lead is inside the tracker pod,** so nothing outside can cut it.
- Firmware must treat a cut cable as a fault and stop all cues. That is not written yet.
- One 250 mA limit covers both buzzers and both motors together. Sound and vibration must take turns. Check on the bench that both motors can start at once.
- Ground is doubled. Battery + is one core, not the two the carrier allows for, because the cable's other cores are all in use.
- The 2 A fuse is a proposal.

## Not solved yet

- **Battery choice:** this uses the 6600 mAh pack, which [bom.md](../bom.md) lists as not approved. The plan of record, two 18650 cells, needs a different battery pod.
- **GPS beside LTE:** the two antennas are 73 mm apart, middle to middle, where 14C has about 100. LTE sending can drown GPS. Test it first.
- **GPS lead length:** it runs from the lid to an adapter on the base, and needs about 100 mm to be plugged in with the lid open. That length is an estimate. For a short lead, add a 100 mm SMA male to SMA female cable between the MAX-M10S and the adapter.
- **Sound:** the buzzer's mouth faces sideways and the sound turns down through a vent sticker that no maker rates for sound. How loud it is outside is untested. Test it against bare holes.
- **GPS lead hole:** a hole through the pod's wall that only silicone and tape seal. Silicone may not hold to PETG under flexing. Scuff the plastic first.
- **The boot seal** is TPU on PETG with rubber tape. Water could creep along printed layer lines. If the dunk test fails, smear silicone grease on the boot, then try a cast silicone boot.
- **Ribs:** whether they break out cleanly is untested. If the tray corner comes out badly, use a flat lid with no rim, which needs none but leaves the panel's edges unguarded.
- **Panel bond:** the tray's face prints over ribs, so it will be rougher than 14A's. Water under the panel can reach the wire slot. Include a bonded panel in a second dunk test.
- **Throat bar:** bare steel edges face the animal's chest. Round them, paint the bar, and seal the joint between stacked plates. The grip on the strap is untested, and shaking could loosen the screws.
- **Lid stiffness:** lid screws are up to 94 mm apart. By estimate a 50A ring keeps about 14% squeeze at the middle of that run, from 27% at the screws.
- **Balance:** a large neck gives 62°, above the 40° limit I chose. It drops to 40° if the parts above the throat are 5% heavier, and to 33° if the throat is also 5% lighter. Weigh the finished parts.
- **Neoprene ends:** only 5.5 mm of neoprene lies outside each slit. It may tear. Use nylon-faced sheet.
- **Bridge bars:** two 1.4 mm TPU bars press into the neoprene beside the ridge. Check the hide there.
- **Cable size:** the igus cable is 6.5 mm across at most, and the drawing uses 6.2. The pods and bridge pass every check at both sizes. Measure the real cable, then set `CABLE` in `cad/spec.py` before printing boots. It bends to about 33 mm on a small neck, and the maker allows 26.
- **Cable slack:** up to 7 mm spare on necks between two spacer sizes. It can bow up.
- **Safety:** the strap's own buckle closes the collar. No breakaway is designed. Fit, rubbing and pressure near the ridge are untested, thin necks first.
- **The nose sticks out** toward the ridge and can catch on rails or another cow. Its strength is untested. Layers run across it, so a hard knock could snap it off.
- **GPS:** the patch has no metal ground sheet. Compare it with an open patch.
- **If the throat weight is lost,** the collar turns upside down.
- **Charging on hold:** the charger stops near 3 °C. Reserve without sun is about 19 days. The target is 60.
- **Carrier board:** not ordered or tested. Order one or two first.
- **Vibration left or right:** both drivers share one address, so the far side cannot buzz alone. Sound can.
- **Before selling:** two pods joined by a bridge is close to a patented look. See [the research note](../../docs/research/collar-form-factors.md).

## Rebuild

```sh
cd hardware/pannier15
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
