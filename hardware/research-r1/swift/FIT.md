# R1-05 Swift: does everything fit?

**Yes, on the drawing, with one new board that is only a proposal.** All 33 lines of Swift's column are accounted for: 21 in the pods, 8 substituted, 4 outside. Nothing has been laid out, built, powered or heard. This is not a claim that the cues are safe or ready for an animal.

Cues are sound and vibration only. There is no electrical stimulation, and no space or wiring for it. Checked from `platform/` with `~/pannier-venv/bin/python -B`: `cad/verify.py ../swift/collar.py` exits 0, and so does `../swift/check.py`. This page lists only what differs from [Falcon](../falcon/FIT.md).

![The cue end, lid off. The fuse and plugs' room is left out](images/cue-end.jpg)

| | Falcon | Swift |
| --- | ---: | ---: |
| Pods, edge lift, printed parts | 76 × 124 × 30.6 and 28.0 mm, 6.0 mm, 212 g | **the same** |
| Tracker pod, battery pod, throat | 243, 314, 587 g | **243, 329, 619 g** |
| Collar, estimated | 1298 g | **1345 g** |
| Pulled home, parts above the throat 5% heavy (small, middle, large neck) | 56°, 43°, 37° | **61°, 48°, 41°** (limit 40°) |

**Use the 4 3/4 in throat bar.** With the 4 1/2 in bar a large neck gets exactly 40°, or 33° if the parts are 5% heavy. The longer bar adds 32 g. If the throat is also 5% light, a large neck still drops to 34°.

## What is added, all in the battery pod, in mm

| Part | Size | Size from | Smallest gap | To the lid | Powered by |
| --- | --- | --- | --- | ---: | --- |
| Buzzer | 25.4 × 25.4 × 4.4 | maker | 0.09 to motor wires | 3.8 | Cue 3.3 V |
| Vibration driver | 25.8 × 17.8 × 4.6 | maker | 0.2 to guard posts | 5.1 | Cue 3.3 V |
| Motor | 10 round × 2.9 | maker | **0.4 to the battery** | 6.0 | The driver |
| Timeout board | 46 × 4.6 × 15.7 | **assumed**, round real chip sizes | 0.1 to harness cores | 1.0 | Pink core; its memory from the battery |

The board stands between the cue parts and the pack, taped with 1 mm foam tape to the pack's two printed stops. No print changes.

## The timeout and lockout

![The proposed circuit](images/timeout-circuit.png)

| Circuit | What it can do | What it cannot do |
| --- | --- | --- |
| A. Timer and load switch, fed by pink | Cuts a stuck cue | No lockout: a reset gives the timer a fresh start |
| **B. The same, plus a latch fed by the battery (proposed)** | Cuts a stuck cue and stays locked through a Kit reset, a dead Kit or a cut cable. If it loses power, it comes back locked | See the limits below |
| C. The same, with a latching relay | Lock needs no power | A knock could flip the contacts. If the timer dies, nothing opens it |

- **Off by default:** the Kit's P0.07 is held low through a reset, so pink is off. The latch also wakes up locked.
- **Maximum on-time: 9.3 s,** 9.0 to 9.6 with part tolerances. The firmware's shorter limit is 10 s, for the tone after a crossing (`firmware/src/main.c`). The 20 s limit is for a run of warning beeps.
- **Unlocking:** a button under the lid. A jammed button counts as one press.
- **It can also hold the firmware's own shut-off.** After 3 escapes in 24 h, firmware leaves pink on for 10 s with no sound. The board locks until a person opens the lid. Today a reboot clears that shut-off, because it is only kept in memory.
- **It does not limit the total,** only each time pink is on. Firmware that drops pink for 0.1 s every 9 s gets cue power 99% of the time.
- **It cannot** count 3 cues per crossing, enforce the 30 s rest, or know where the fence is.
- **One dead part** (timer, latch or switch) can remove the limit without anyone knowing. Before each trial, hold pink on for 12 s and see it lock.
- **Parts and pins:** [cue-wiring.csv](cue-wiring.csv). The timer's data sheet would not download, so its divider resistors and idle current are open.

## Wiring

- **Nothing on the harness goes round it:** pink, white and yellow all pass through. The carrier's CUE_L socket is not behind the board, so leave it empty and cover it.
- **Dead cue boards stay dead.** Without protection, the bus pull-ups could push 1.4 mA into them. Two transistors cut both data wires when cue power is off.
- **No signal wire back is needed.** When locked, 0x34 and 0x5A stop answering, and the Kit logs that. It looks the same as a cut wire or a parked plug. To tell them apart, blue would have to give way, which loses the battery temperature records.
- **Harness change for Swift:** two extra tails in the battery pod, red through 1 kΩ and black. **If a core breaks,** a cut cable silences both cues. Each core: [cut-wire.csv](cut-wire.csv).

## Tracking trials: cue power unplugged

1. Move the harness plug from **LIVE** to **PARK**, which is wired to nothing. That cuts pink, ground, white and yellow at once.
2. Move the **red blank plug** into LIVE. To reconnect, someone must pull the red plug first.
3. Close the lid. Put a numbered seal over one lid screw and a "CUES OFF" label on the pod. From outside, only these tell you.
4. At start-up the Kit should power pink once, for under 1 s, and log a fault if either cue board answers. That firmware is not written.

## Building it

- **Sound holes:** drill the seven with a 1.8 mm bit in a pin vise, from inside the bare base, onto scrap wood. Each hole guides the bit and only 0.6 mm is left to cut. The plastic between holes is 0.8 mm. The membrane's glue ring lies on flat floor, 0.5 mm outside the holes. Clean off burrs first. Sealing is untested.
- **Order:** drill, membrane and motor, foam ring, buzzer, driver, timeout board, charge guard last. Once the guard is on, the cue parts cannot come out. The three plugs and the button still can be reached.
- **Extra handwork:** 2 motor joints, 2 splices and about 90 joints on the timeout board. I would have that board assembled.

## Sound and vibration: untested

- **Sound** has an open path: a side mouth, a foam ring, then 17.8 mm² of holes. It faces the hide about 7 mm away, so hair or mud can block it. The sticker is not rated for sound.
- **Vibration** goes into the floor, then through the saddle and strap. The floor itself does not touch the hide.
- **One side only.** The sound always comes from the battery pod's side, wherever the fence is. It can warn, but it cannot point the way. Swift cannot test left and right turning. Write down which side of the neck it is on for each trial. Do not turn the collar round: that flips the IMU's axes.
- **Two sides** would need a second buzzer (0x5B), a second timeout and a new tracker base. The tracker pod's free end is full of sensors, so one of those must move.
- **Records to keep for each cue:** time, kind, pitch, loudness, length, pink on and off, answers from 0x34 and 0x5A, P0.05 fault, and battery current, which shows that the cue really drew power.
- **IMU:** mark samples from cue start to 0.5 s after it (assumed), and keep the raw data. Motor shake can look like slow movement at 25 Hz. **Battery temperature:** skip readings during a cue, because cue current shares the only ground core.

## Unresolved, worst first

1. **The timeout is a drawing.** One failed part can defeat it, and it does not stop repeated cues.
2. **Firmware is not ready.** It never drives P0.07, forgets shut-off at a reboot, and must drop pink between beeps or a warning run will lock the board.
3. **A cut ground core** leaves both pods' grounds floating. What the cue parts then do is unknown.
4. **The motor is 0.4 mm from the battery.** Put thin foam between them and check the pack for wear.
5. **Loudness and vibration** through hair and mud are unknown.
6. **Tight wiring.** Eight cores must lie flat in 6.8 × 3.7 mm. Try it with a real harness first.

## Changes I would make to the platform (not made)

- Draw the battery pod's harness cores: 40 × 6.8 × 3.7 mm between the cue place and the pack. Leave the CUE_L socket off R1's carriers.
- Replace EXTEND.md's "Unplug CUE_R". That cuts pink only and leaves both data wires joined to dead boards.
- Make the two stops 4 mm taller. The tape area grows from 101 to 165 mm². Not tried in the CAD.
