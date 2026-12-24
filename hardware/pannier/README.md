# Pannier 11A

**Superseded by [Pannier 12A](../pannier12/README.md).**

**Proposed next collar design. Nothing here has been printed, fitted or powered.**

![Two pods hang either side of the nape with a small weight at the throat](images/collar.jpg)

Two matching pods hang on either side of the neck, like saddlebags. Nothing heavy sits on the nape. This is an unpowered bench prototype. Keep it off animals.

![The pods on a model of an average neck](images/nape.jpg)

## Balance

The project's old rule asked for 1.8 g under the neck for every gram on top. That number came from another collar and was a placeholder until our own tests. It does not account for where on the neck the mass sits, so this design does not use it.

[balance.py](cad/balance.py) models a collar sliding round a small, average and large neck (75, 107 and 130 cm):

| Layout | Pull that tips it over, N per metre of slide | Comes back after a knock of |
| --- | ---: | ---: |
| Same mass, all on the nape | 91 to 182 | never without a throat weight |
| Pannier, no throat weight | 12 to 16 | never |
| Pannier, one steel bar (310 g) | 12 to 16 | 27° to 59° |
| **Pannier, two steel bars (568 g), as drawn** | 12 to 16 | **50° to 88°** |

- Steel bar rows assume the throat weight has been slid until the pods hang level.
- Straddling removes 82% to 93% of the tipping pull. What is left is small but not zero, because both pods are still above the middle of the neck.
- So a throat weight still helps, mainly to bring the collar back after a knock.
- The model leaves out friction, hair, strap stretch and movement. Friction could hold a lighter collar in place, or stop it coming back. Only a test can choose between one bar and two.

The battery pod is about 75 g heavier than the tracker pod. Slide the throat weight 6 to 10 mm toward the tracker pod and both hang level.

## Power

**One battery powers everything, through one cable over the nape.** No wire crosses the buckle.

| Pod | Holds |
| --- | --- |
| Tracker | Carrier board, tracker, GNSS, LTE, charger, solar panel, buzzer, vibration motor |
| Battery | 6600 mAh battery with fuse and temperature sensor, solar panel, buzzer, vibration motor |

There are no separate sound pods. Each main pod already sits on its own side of the neck, so each carries its own buzzer and motor.

| Core | Carries |
| --- | --- |
| Red | Battery + (fused at the battery) |
| Green and blue | Ground, doubled |
| Brown | Solar panel + from the battery pod |
| Grey | Battery temperature |
| Pink | Switched 3.3 V for the far buzzer and motor |
| White and yellow | Sound and vibration control |

This is not the pin order of the carrier's 8-pin harness plug. Splice brown to the panel plug and pink to the right cue plug, and leave the harness INT pin and one BAT+ pin empty.

- **Peak current.** The carrier limits the far buzzer and motor supply to about 250 mA. Two buzzers need up to 190 mA and a motor up to 150 mA (assumed loads from 02I). Sound and vibration must take turns.
- **If the cable is cut,** the battery pod goes silent. The tracker runs from its own panel in daylight and stops at night. Firmware should treat a missing far pod as a fault and stop all cues. That is not written yet.
- **Reserve.** About 19 days without sun at 300 mAh a day (carrier spec). The project target is 60.
- **Sun.** Two leaning panels collect 1.6 to 1.8 times one level panel on a clear winter day (model).

### Why not the other ways

| Option | Good | Bad |
| --- | --- | --- |
| **One battery, one short cable (chosen)** | One charger, one battery and one set of firmware. The battery balances the electronics | The cable must survive on the nape |
| Two self-powered pods over Bluetooth (Pebble 02I) | No cable at all | Two batteries, two chargers and two controllers. About $100 more parts at 02I prices. A lost link needs safe handling |
| Battery at the throat | Useful weight down low | Power crosses the buckle and the part that must break away |

## What else was weighed

- **Height on the neck.** Pods sit 135 mm down the strap from the ridge. Higher up, their ends stick up like wings. Here they stay within 13 mm of the nape.
- **GPS.** The patch sits on a 45° shelf, so it faces within 14° to 32° of straight up while the pod leans 59° to 77°. It looks past the edge of the solar panel. Its lead is only about 50 mm, so it stays beside the receiver.
- **Sound.** The buzzer fires through the floor into the gap behind the pod, away from rain and rubbing. Loudness is untested.
- **Vibration.** The motor sits on the floor straight above the clamp, the shortest path to the neck. Strength is untested.
- **Pressure.** The neck side of each clamp is a wide arch, flatter than any neck in the range, so its edges do not dig in.
- **Water.** The seal runs inside every lid screw. The cable, vent and sound holes all face down or toward the neck.
- **Release.** A breakaway can go anywhere below the pods without cutting a wire. It is not designed yet.

![Inside the tracker pod](images/tracker.jpg)
![Inside the battery pod](images/battery.jpg)

## Compared with Dimple 09D

| | Dimple 09D | Pannier 11A |
| --- | ---: | ---: |
| Filament, same slicer profile | 607 g | **332 g** |
| Print time, same slicer profile | 26.2 h | **13.7 h** |
| Wide overhang that needs support | 352 cm² | **14 cm²** |
| Lid screws through sealed space | 12 | **0** |
| Mounts for the electronics | none | **all parts** |
| Collar mass, estimated | 1365 g | 1360 g |

The bridge is TPU in use. Its PETG figures are a stand-in.

## Test and print, in this order

1. **Balance, before printing anything.** Tape two 300 g weights to a strap, 135 mm either side of its middle. Hang it on a barrel or a person. Compare no throat weight, 300 g and 570 g. Knock it round and see what comes back.
2. **Seal corner,** about 7 g and 42 min: [body](stl/coupons/SealCornerBody.stl) and [lid](stl/coupons/SealCornerLid.stl).
3. **One pod,** about 130 g and 4.3 h: [PodBody](stl/PodBody.stl), [PodLid](stl/PodLid.stl), [PodSaddle](stl/PodSaddle.stl). Measure the real battery, patch and boards against it.
4. **The rest:** the second pod, [PatchShelf](stl/PatchShelf.stl), two [Bridge](stl/Bridge.stl) halves in TPU, [ThroatShoe](stl/ThroatShoe.stl) and [ThroatSaddle](stl/ThroatSaddle.stl).

Use PETG, 0.2 mm layers, 4 walls, 15% infill and no supports, with every file as supplied.

## Assemble

1. Set 28 heat inserts: 14 in the tracker pod, 10 in the battery pod and 4 in the throat shoe.
2. Glue the motor to the floor at the centre of each pod. Seat the buzzer face down on its pins with a sound membrane under it.
3. Tracker pod: bond the patch shelf, then screw down the carrier board.
4. Battery pod: wedge the battery between its stops with 3 mm foam.
5. Feed the bare cable through both floor holes, splice it inside, then fill the holes with neutral-cure silicone.
6. Bond each panel into its lid with a full ring of adhesive. That bond also seals the wire slot.
7. Lay the cord, close the lids and tighten the M3 × 8 screws in a cross pattern.
8. Slide both bridge halves onto the strap over the cable and stitch them down.
9. Clamp the pods with M3 × 12 screws, narrow blank end toward the nape on both sides.

Parts are in [BOM.csv](BOM.csv).

## Not solved yet

- **Safety:** no tested breakaway. Fit, wear, rubbing and sealing are untested.
- **Snagging:** the pods are flat and the neck is round, so their ends stand 19 to 25 mm off the hide.
- **Weight:** about 1.36 kg. The target is 1.2 kg.
- **Charging on hold:** the charger allows about 3 to 47 °C. Check that against the battery's own limits.
- **Carrier board:** not ordered or tested.
- **Vibration left or right:** both drivers share one address, so the far side cannot buzz alone without an extra part. Sound can.
- **GPS plug:** the patch has a tiny U.FL plug and the receiver has an SMA socket. It needs an adapter that fits in 10 mm.
- **Patch thickness:** 8 mm is a guess. Its 28 mm width is scaled from the parts photo.
- **Pulse module:** 24 × 40 × 13 mm is free in the battery pod. No stimulus hardware is included.
- **Before selling:** two pods joined by a bridge is close to a patented look. See [the research note](../../docs/research/collar-form-factors.md).

## Rebuild

```sh
cd hardware/pannier
python3 -m venv ~/pannier-venv && ~/pannier-venv/bin/pip install -r cad/requirements.txt
~/pannier-venv/bin/python -B cad/pannier.py       # writes stl/
python3 -I print/slice.py <unpacked OrcaSlicer>   # optional, writes print/slices.csv
~/pannier-venv/bin/python -B cad/verify.py        # exits 1 if a limit is broken
~/pannier-venv/bin/python -B cad/render.py        # optional, also needs vtk and pillow
```

Every dimension is a named value at the top of [pannier.py](cad/pannier.py). The license matches the rest of `hardware/` (see the root NOTICE).
