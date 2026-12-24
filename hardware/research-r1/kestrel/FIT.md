# R1-03 Kestrel: does everything fit, and can its motion be trusted?

**It is Falcon's collar, unchanged.** Every printed part and every module is the same, so the two can be swapped. All 28 lines of Kestrel's column are accounted for: 16 in the pods, 8 proposed substitutions, 4 outside. Nothing has been printed, measured or powered.

**The 50 Hz record is sound on paper.** The mount adds about 2% at the top of its band. Bursts are good to about 50 Hz. Above that the pod itself rings. The softer link is the cow's hide, and no part here fixes that.

Checked by `cd platform && ~/pannier-venv/bin/python -B cad/verify.py ../kestrel/collar.py`, which exits 0. Only differences from [Falcon's report](../falcon/FIT.md) are below.

![The IMU's three axes on the open tracker pod](images/axes-pod.jpg)

| | Falcon | Kestrel |
| --- | ---: | ---: |
| Pods, edge lift, printed plastic | 76 × 124 × 30.6 and 28.0 mm, 6.0 mm, 212 g | **the same** |
| Collar, estimated | 1298 g | **1300 g** (IMU screws and standoffs, which Falcon's sum leaves out) |
| Pulled home after a knock of (small, middle, large neck) | 68°, 54°, 47° | **66°, 52°, 46°** (limit 40°) |
| Motion record | 25 Hz in sessions | **52 Hz always, 208 Hz for 1 min in 10** |

## Is the IMU held rigidly?

Load path: IMU board, two M2 standoffs and nine pins, carrier, four posts, 2.2 mm floor, walls, clamp screws, saddle, hide. Estimate from [mount.py](mount.py), not a tap test:

| Case | Lowest frequency |
| --- | ---: |
| As drawn, softest to stiffest edge of the floor | 176 to 340 Hz |
| Standoffs forgotten, pins only (contact stiffness assumed) | 155 to 173 Hz |
| Whole pod on the hide (tissue assumed) | 10 to 54 Hz |

- **The floor is the soft part, not the IMU's mounts.** Two more posts would give 197 Hz, a 1 mm thicker floor 232 Hz for 5 g. Neither is worth a reprint.
- **What the mount adds:** 2% at 26 Hz, 10% at 52 Hz, 54% at 104 Hz. So filter bursts at 52 Hz, a chip setting. 417 Hz bursts would mostly record the pod.
- **Loose today:** four M2 screws with nothing to lock them, and 2.5 mm holes round 2 mm screws, so the board can sit up to 1.4° turned. Use low-strength threadlocker, then calibrate with the lid on: rest the pod still on six sides.
- **Also loose:** the strap in its clamp once it gets wet. Tighten again after a day. Paint a line across strap and saddles.
- **Room:** the standoffs and screws are now drawn and fit: 0.29 mm to a carrier part's block, 0.64 mm to the card wires.

## Axes: [axes.py](axes.py)

| Chip | On the pod | On the neck | Still, head level: small, middle, large |
| --- | --- | --- | --- |
| X | away from the cable end | along it, toward the head | 0, 0, 0 g |
| Y | toward the throat | round it, downward | −0.86, −0.74, −0.66 g |
| Z | out through the panel | away from the hide | +0.52, +0.68, +0.75 g |

- The pod leans 59°, 47° and 41°. Direction comes from ST's figure, Adafruit's board file and photos, and the carrier drawing. They agree.
- **The same on all five.** The IMU is only in the tracker pod, so the battery pod's half turn does not matter.
- **You must choose which end faces the head.** The platform doesn't say. I propose the cable end toward the tail, tracker on the cow's left. The other way round, X points to the tail.
- **Slide round the neck** shows as a lasting change of lean, 0.4° for each mm. A 20 mm slip is 7 to 10°. Gravity recovers it from still periods, but a cow holding her neck tilted looks the same. Compare hourly averages.
- **Gravity can't fully tell** a pod twisted flat on the hide: 10° looks like 7° of head movement. It can't see a slide toward the head at all. Take a photo at fitting and removal.

![The axes on a middle neck](images/axes-neck.jpg)

## Data: [data_budget.py](data_budget.py)

- **Rate:** the chip has no 50 Hz. It has 52 and 208. The gyro passes only 16.7 Hz at 52. Keep both sensors in high-performance mode, because the low-power modes let fast shaking fold into the record.
- **I2C:** 1.8% busy at 52 Hz, 6.9% in a burst.
- **Card stalls:** up to 250 ms by the SD standard, worth 0.7 kB in a burst. A 32 kB buffer covers 12 s, the chip's own memory 1 s more.
- **Files:** 75 MB a day with bursts. The 32 GB card lasts 407 days. 208 Hz all day would last 132.
- **Power cut in a write:** up to 13 s lost at 52 Hz, 3 s in a burst, if each 512 B block carries its own number and checksum and the file is laid out in advance. A bad cut can still damage older data on the card. Test it.

## Matching to video

1. Film the pod while you knock on the shell's edge, not the panel: three, pause, two, pause, three. Do it at fitting and at removal, with the cow held.
2. Line up the knocks in the video's sound with the spikes in the record. The two sets of knocks also fix the clock's drift.
3. Bursts run on every tenth minute of UTC, so a watch tells you when.

Likely error: **about ±30 ms** with knocks an hour apart, **±0.15 s** from the clocks alone. Both rest on assumed phone and modem delays.

## Card and offload

- Take the collar off the cow: the lid's six screws face the neck. Wipe it, open the lid under cover, unplug the GNSS lead and the panel, swap the card, check the O-ring.
- The IMU isn't touched. Rest the pod still on two sides afterwards to prove it.
- **The card won't fill in a trial.** Swap it only when the collar comes off anyway.
- Sending it by LTE-M isn't realistic: 75 MB a day. Send summaries. USB needs the lid off too.

## Energy, no sun

Motion logging adds **53 mAh a day**: IMU 33, card 15, processor 5 (last two are estimates).

| GNSS | mAh a day | Days | Falcon, days |
| --- | ---: | ---: | ---: |
| 10 min a day, for the clock | 160 | 34 | 39 |
| 4 h a day | 340 | 16 | 17 |
| All day | 1282 | 4 | 4 |

Both columns use Wren's fuller sums ([energy.txt](../wren/energy.txt)): idle 65, IMU 28, uploads 39, GNSS 47 an hour. Kestrel adds card 15 and processor 5. `data_budget.py` still prints lower totals, because it leaves out the idle draw.

## Unresolved, worst first

1. **Metal on tracks (all five).** The IMU's standoffs and screw heads land on carrier tracks. At one hole that can join the 6 V panel line to the cue bus. Move the tracks before ordering, or put Kapton under each.
2. **The hide.** How the collar moves on the cow is inside the recorded band. Only video can show how much.
3. **I2C pull-ups (all five).** Five sets make 1.6 kΩ. The Kit must sink 2.4 mA, more than Nordic's normal pin drive may promise. Set the strong pin drive in firmware (H0D1), and look at the edges on a scope.
4. **Which chip came?** Adafruit's own photos of 4502 say ISM330DLC. Firmware must check the chip answers 0x6B.
5. **Unmeasured:** mount frequency, card current and stalls, the Kit's idle draw (24 mAh a day for each mA).
