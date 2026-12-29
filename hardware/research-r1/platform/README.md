# R1 platform

**The shared base of the five R1 research collars, adapted from Pannier 15A. The first case print, for Falcon, failed (reported December 27, 2026). Nothing here has been fitted or powered.** Keep it off animals.

> **The lids with loose bars were rejected** on December 29, 2026. Do not print them. Falcon's current case, bridge and shoes are in [../falcon/soft](../falcon/soft/README.md). This platform still describes the older parts, which the other four collars use on paper.

With no argument, every script here builds the common loadout, R1-01 Falcon. Wren and Kestrel are the same build. Osprey and Swift add parts from their own folders: see [EXTEND.md](EXTEND.md). Falcon's fit report is [../falcon/FIT.md](../falcon/FIT.md).

![Inside the tracker pod](../falcon/images/tracker-plan.jpg)
![Inside the battery pod](../falcon/images/battery-plan.jpg)

What changed from 15A:

- **Every bought part is one row** in [parts.py](cad/parts.py): size, whose number it is, place, collars that carry it, and power source.
- **The tracker pod's free end** now holds the SHT40, both current monitors and the microSD board on printed posts. 15A had a buzzer and motor there.
- **The battery pod** keeps 15A's cue place, for Swift. Its sound holes are printed closed. Four posts above it hold a space for the charge guard.
- **The Kit's own GNSS** uses the patch in the nose, over a 100 mm extension lead. The MAX-M10S is Osprey's only.
- **One harness core changed:** blue now carries the second thermistor, not a second ground.
- **Taken over from 15A's edit of 14:31 CT on 2026-12-23,** after the snapshot in `BASELINE.sha256`: the igus cable and 12 mm vent stickers, with a slightly wider wall round the buzzer.
- **The lids are flat outside,** so nothing has to be broken out of them. Four small bars frame each solar panel. The tracker pod is 3.2 mm taller, 33.8 in all, because its nose has to end level with the flat face.
- Pod outline, saddles, bridge, throat, O-rings and boots are the same as 15A.

| | 15A | R1 Falcon |
| --- | ---: | ---: |
| Printed pieces, different ones | 10, 8 | **18, 10** |
| Filament and print time, one at a time | 216 g, 9.8 h | **212 g, 11.6 h** |
| Collar, estimated | 1286 g | **1299 g** |

## The nose

![The tracker pod with the antenna sliding into its nose](images/nose.jpg)

- **It cancels the pod's lean.** The pods lean 59°, 47° and 41° on the three necks. The slot leans 50° the other way, so the antenna faces 9°, 3° and 9° off straight up.
- **Sky view:** by calculation it sees 94%, 98% and 94% of the sky above 10°. That counts what no pod hides within 80° of straight out from the antenna. It is not a signal test.
- **The antenna slides in from below,** outside the pod's seal. Its thin lead goes straight from its upper edge into the pod. Rubber tape and silicone close the hole and the mouth, which faces down.
- **It adds no part and no seal ring.** The nose is all in the lid, outside 14C's O-ring.
- **It stands 21.5 mm out and 31.4 mm wide,** over the strap. On the drawing it clears the neoprene by 2 mm and the strap by 7 mm or more.

![A cut through the nose and pod, with the antenna in gold](images/nose-cut.jpg)

## Do the bought parts fit?

On the drawing, yes, at the largest size each source gives. No real part has been tried in a print. Every part's size, source and smallest gap is in [../falcon/fit.csv](../falcon/fit.csv), written by `verify.py`.

## Lids and throat

![A lid with its panel and frame](images/lid.jpg)
![The four bars, the panel and the flat lid apart](images/lid-parts.jpg)
![The edge of the panel, cut through: the frame's flange lies under it](images/frame-cut.jpg)
![The throat bar, strap and clamp, seen from outside](images/throat.jpg)

- **Each lid prints on one flat face,** supports off. Nothing to break out or scrape.
- **The panel holds its own frame down.** Each bar has a 0.4 mm flange that lies under the panel's edge. Knobs join the four bars into a ring, so none can slide out. The largest panel the maker allows, 66.5 × 113.5 mm, still goes in. Both lids use the same bars: two [rails](stl/PanelRail.stl) and two [ends](stl/PanelEnd.stl) each.
- **Bars, not a one-piece frame,** because two of those do not fit on a plate with the rest of a collar.
- **The bar needs no threads.** M3 × 20 screws go in from outside, through the steel, into nuts in the plastic clamp. By the drawing, their tips stop 0.9 mm or more inside the plastic on the neck side.
- **The bar is 4 1/2 in long, not 4.** Without the tray the throat was too light. That is why the collar gained 31 g.

## Can it all be printed or bought?

Yes, except two things that are made to order and one that is cut to size.

| Source | What |
| --- | --- |
| Printed on a P2S | 18 pieces per collar, supports off: 15 in PETG, 8 of them small frame bars, and 3 in TPU |
| Off the shelf | Screws, nuts, O-rings, strap, neoprene, tapes, short Qwiic cables, modules, panels, battery |
| Made to order | The carrier board (`hardware/carrier/SPEC.md` in the 15A checkout) and one cable harness, to [WIRING.csv](WIRING.csv) |
| Cut to size | The throat bar, 2 × 4 1/2 in with four 4 mm holes: two laser-cut 1/4 in plates stacked, or one 1/2 in bar drilled |

**For five collars:** 12 plates, 39 h of printing, 1.00 kg of PETG and 0.06 kg of TPU, from slicing every full plate ([batch.csv](print/batch.csv)). The longest plate is 6.6 h. Quantities with spares are in [BOM.csv](BOM.csv).

## How it goes together

- **Nuts, not inserts.** Thin square nuts slide into side pockets.
- **The strap holds the bridge.** It threads through two slots, like a belt loop. The neoprene threads on the same way.
- **The cable drops in.** The same soft split boot fits both pods. It goes round the finished cable and drops into a notch in the pod's rim. The lid's O-ring closes over it. A cable tie and rubber tape grip the cable. The boot's middle is cut open with a blade, because a printed gap would leak.
- **A stock O-ring,** AS568-047 in soft 50A silicone. An ordinary 70A ring is stiff enough to push the lid open between screws.
- **Battery and solar plugs differ,** so they cannot be swapped.

![The bridge from below, with the cable and the strap slots](images/bridge-under.jpg)

## Build one, then the other four

Do not print five sets first. The boot seal is new and has not been tested.

1. **Balance, before printing.** Tape 240 g and 310 g to a strap, 78 mm either side of its middle, and 25 g in the middle. Try 430, 590 and 690 g at the throat, head up and head down.
2. **GPS beside the radio, before printing.** Tape the GPS and LTE antennas 73 mm apart, middle to middle, as in the pod. Compare the satellite signal with LTE sending and silent, then again at 100 mm, as in 14C. If LTE hurts it, the antennas must move apart, as in 14C.
3. **Measure** the GNSS patch and its lead, the strap's thickness, the cable, and a Qwiic plug with its wires turned. The drawing assumes 28 × 28 × 8 with 44, 3 to 4, 6.2, and 5.3 mm past the board.
4. **Seal corner,** 12 g and 54 min: [base](stl/coupons/SealCornerBase.stl) and [shell](stl/coupons/SealCornerShell.stl), with one [boot](stl/Boot.stl). Check that nuts slide in and the boot fits. Tighten a screw into the pod-clamp nut until it fails, and note the torque. Only 1.8 mm of plastic holds that nut.
5. **Nose,** 6 g and 45 min: [coupon](stl/coupons/NoseSlot.stl). Check that the real antenna slides in, that its plug goes through the hole, and that it still hears satellites through the plastic.
6. **Panel frame.** Join four bars on a flat lid and try the real panel in them. Then print one [bridge](stl/Bridge.stl).
7. **Dunk test.** Close an empty tracker pod with paper inside, a short cable in the boot, the antenna sealed in the nose, and the panel slot and vent holes taped over. Hold it under water for 30 min. The nose's lead hole is the new risk.
8. **One whole collar** on the bench.
9. **The other four.** Order their carrier boards and harnesses only after the first works.

Use 0.2 mm layers, 4 walls, 15% infill and supports off, with every file as supplied.

- **0.1 mm layers at the O-ring groove's floor,** which is 1.3 mm deep: a height range from 17.4 to 17.6 mm on the tracker lid and 11.6 to 11.8 mm on the battery lid. Without it the groove prints 1.2 mm deep.
- **Brims that hold.** In OrcaSlicer a brim gap of 0 still leaves air, because elephant foot compensation pulls the part back from it. Set the compensation to 0 on the lids and bars, or turn on "Brim follows compensated outline". Expect to trim every brim with a blade.

## Assemble

Do each step for all five before the next.

**Boards**
1. Solder a plug lead to each solar panel, the pin strip to the IMU, and the Kit's battery lead to the carrier. Check + and − on every battery plug with a meter: the maker's drawing marks it as reversed.
2. Close the VBUS jumper on both INA228 boards, and A0 on the solar one.
3. Solder the microSD loom to the card board, with its 10 kΩ resistor and two capacitors, and then to the top of the Kit's pads. See [WIRING.csv](WIRING.csv).
4. Power each set on the bench before it goes in a pod.

**Printed parts**

5. Trim the brims. Cut the two lids' and the bars' flush, so that the frame lies flat.

**Pods**

6. Stick a vent patch inside each base.
7. Feed the GPS patch's lead up the groove in the nose's slot and through the hole into the lid. Slide the antenna in after it, sky side toward the outer face, until it stops. Fill the hole from inside with silicone. Pack the mouth with rubber tape and close it with silicone. Let it cure.
8. Tracker pod, in this order: carrier (M3 × 5), SIM, Kit, IMU, battery INA228 (M2 × 4), SHT40, two spacers and the solar INA228 (M2 × 12 through all three), microSD board (M2 × 6). Join the Qwiic leads as you go.
9. Battery pod: bed the pack on thin foam between its stops, with foam strips where it is loose. Packs vary by up to 2.5 mm. Set both thermistors on its round shoulders in silicone. The charge guard goes on its posts last.
10. Stick the LTE antenna inside the tracker shell, its lower edge bent onto the slope. For each panel, join four bars into a frame and lay it level with the edge of the lid's flat face. Cover the face inside the flanges with 0.64 mm foam tape: a full ring round the wire slot, and strips out to the flanges, **never on them**. Feed the wires through and press the panel down. For a collar that goes outdoors, first bed the bars' flanges in a thin smear of the silicone, kept off the tape's area. Press them flat, wipe off the excess and clean the tape's area with alcohol: only 0.24 mm is left between flange and panel. It holds the frame and keeps water out. Skip it only on the bench.

**Nape**

11. Press the cable into the bridge's tube.
12. Cut each boot open along its underside, joining its two printed slits. Lay the bridge flat. Put the [spacer](stl/tools/BootSpacer1070.stl) for the cow's neck, or the next smaller size, beside the tube. Press the boots on against its feet. Work a little rubber tape into the cut.
13. In each boot's inner sleeve only, wrap one turn of 7 mm rubber tape round the cable. Tighten a cable tie over it.
14. Cut the neoprene with the [template](stl/tools/PadTemplate.stl).
15. Thread the plain end of the strap **up** through the first neoprene slit, over the bridge's end bar, **down** through its slot, under the bridge, **up** through the second slot, over the bar, and **down** through the second slit.

**Join**

16. Clamp both bases to the strap, 1 mm from each end of the neoprene. That sets the 80 mm between pods. Tighten the screws until just snug, about 0.25 N m.
17. Push the boots down into their notches. Plug everything in. Screw the red core and the panel wires into the INA228 clamps. Snap the GPS lead's two halves together last, because they tie the lid to the base.
18. Lay the O-rings in the shells. Lower the shells on and tighten the six M3 × 16 screws from below in a cross pattern.
19. Slide four nuts into the throat clamp. Put it on the neck side of the strap and the steel on the outside. Join them with M3 × 20 screws from outside. **Never use longer ones,** they point at the neck. Slide it until the pods hang level.

![A tracker pod from the neck side](images/under.jpg)

## Power

One battery powers everything through one 8-core cable over the nape. No wire crosses the buckle. Pins and colours are in [WIRING.csv](WIRING.csv).

| Pod | Holds |
| --- | --- |
| Tracker | Carrier board with the charger, Connect Kit, both antennas, IMU, SHT40, microSD, battery and solar INA228, solar panel |
| Battery | 6600 mAh battery with fuse, two thermistors, space for a charge guard, solar panel. On Swift the cue parts |

- **If the cable is cut,** the battery pod goes silent. The tracker runs from its own panel in daylight, may brown out during LTE peaks, and stops at night. It keeps logging to the card while it has power. Charging stops, because the charger's thermistor line is open.
- **The GPS lead is inside the tracker pod,** so nothing outside can cut it.
- Firmware must treat a cut cable as a fault and stop all cues. That is not written yet.
- **One core each way:** battery + and ground are single cores. 15A had two grounds. At 0.5 A the charger's hot limit then acts about 2 °C late with 26 AWG cores.
- The 2 A fuse is a proposal.

## Not solved yet

- **Battery choice:** this uses the 6600 mAh pack, which `bom.md` lists as not approved. The plan of record, two 18650 cells, needs a different battery pod.
- **GPS beside LTE:** the two antennas are 73 mm apart, middle to middle, where 14C has about 100. LTE sending can drown GPS. Test it first.
- **Cable size:** the igus cable is 6.5 mm across at most, and the drawing uses 6.2. Measure it, then set `CABLE` in [spec.py](cad/spec.py) before printing boots.
- **GPS lead length:** the patch's own 44 mm lead cannot reach the Kit. The extension's joint adds loss that nobody has measured.
- **Sound, on Swift only:** the buzzer's mouth faces sideways and the sound turns down through a membrane. How loud it is outside is untested.
- **GPS lead hole:** a hole through the pod's wall that only silicone and tape seal. Silicone may not hold to PETG under flexing. Scuff the plastic first.
- **The boot seal** is TPU on PETG with rubber tape. Water could creep along printed layer lines. If the dunk test fails, smear silicone grease on the boot, then try a cast silicone boot.
- **Panel frame:** never printed or fitted. The panel keeps the bars from lifting more than 0.24 mm. Their knobs are only 0.4 mm thick, so the panel and the silicone carry a hard knock, not they.
- **Panel bond:** the tape covers 57 × 104 mm of the lid, less the slot. Water under the panel can reach the wire slot. Include a bonded panel in a second dunk test.
- **Throat bar:** bare steel edges face the animal's chest. Round them, paint the bar, and seal the joint between stacked plates. The grip on the strap is untested, and shaking could loosen the screws.
- **Lid stiffness:** lid screws are up to 94 mm apart. By estimate a 50A ring keeps about 14% squeeze at the middle of that run, from 27% at the screws.
- **Balance:** it is pulled home by 0.2 N or more after a knock of 67°, 53° and 47° (small, middle, large neck). If the parts above the throat are 5% heavier: 56°, 43°, 37°. If the throat is also 5% lighter: 50°, 37°, 31°, under the 40° limit I chose. Weigh the finished parts.
- **Neoprene ends:** only 5.5 mm of neoprene lies outside each slit. It may tear. Use nylon-faced sheet.
- **Bridge bars:** two 1.4 mm TPU bars press into the neoprene beside the ridge. Check the hide there.
- **Cable slack:** up to 7 mm spare on necks between two spacer sizes. It can bow up.
- **Safety:** the strap's own buckle closes the collar. No breakaway is designed. Fit, rubbing and pressure near the ridge are untested, thin necks first.
- **The nose sticks out** toward the ridge and can catch on rails or another cow. Its strength is untested. Layers run across it, so a hard knock could snap it off.
- **GPS:** the patch has no metal ground sheet. Compare it with an open patch.
- **If the throat weight is lost,** the collar turns upside down.
- **Charging on hold:** the charger stops near 3 °C. Reserve without sun, with the Kit's GNSS running at 1 Hz: about 17 days at 4 h a day, 4 days at 24 h a day (calculated, [energy.txt](../wren/energy.txt)).
- **Carrier board:** not ordered or tested. Order one or two first.
- **Charge guard:** no circuit exists. The pod only keeps room for one.
- **USB service:** the Kit's own charger must not run while its battery socket is fed by the carrier. Unplug that lead first.
- **Before selling:** two pods joined by a bridge is close to a patented look. See `docs/research/collar-form-factors.md` in the 15A checkout.

## Rebuild

```sh
cd hardware/research-r1/platform
PY="$HOME/pannier-venv/bin/python -B"             # venv with cad/requirements.txt; render also needs vtk and pillow
$PY cad/build.py                                  # writes stl/
python3 -I print/slice.py <unpacked OrcaSlicer> R1  # optional, writes print/slices.csv
python3 -I print/batch.py <unpacked OrcaSlicer>   # optional, writes print/batch.csv for five
$PY cad/verify.py                                 # exits 1 if a limit is broken; writes ../falcon/fit.csv
$PY cad/study.py                                  # balance, fit, sun and wiring tables
$PY cad/render.py                                 # pictures
```

Add a collar file to `verify.py`, `build.py` or `render.py` for another collar. The license matches the rest of `hardware/` (see the root NOTICE).
