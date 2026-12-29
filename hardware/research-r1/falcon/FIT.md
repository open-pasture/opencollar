# R1-01 Falcon: does everything fit?

> **Out of date for the case.** Cody rejected the lids with bars. Falcon's current design is in [soft/](soft/README.md). This report covers the older one. Its electronics and wiring still apply, except the battery.

**Yes, on the drawing.** All 28 lines of Falcon's column in allocation.csv are accounted for: 16 have a checked place in a pod, 8 are proposed substitutions, 4 are on the strap or the clamps. The first case print failed (reported December 27, 2026). Nothing has been measured or powered. Two sizes that matter are still guesses: the GNSS patch and the charge guard.

Checked by `cd platform && ~/pannier-venv/bin/python -B cad/verify.py`, which exits 0. It checks overlap, lid closing, putting parts in and lifting them out, plug and wire room, screws, and balance.

![Inside the tracker pod](images/tracker-plan.jpg)

| | 15A | Falcon |
| --- | ---: | ---: |
| Pods, mm | 76 × 124 × 30.6 and 28.0 | 76 × 124 × **33.8** and 28.0 |
| Edge lift on a middle neck | 6.0 mm | **6.0 mm** |
| Printed plastic on the collar, estimated | 209 g | **212 g** |
| Collar, estimated | 1286 g | **1299 g** (10 g is an allowance for the guard) |
| Tracker pod, battery pod, throat | 236, 309, 587 g | **245, 313, 587 g** |
| Cable showing between the pods | 102 to 113 mm | **the same** |
| Pulled home after a knock of (small, middle, large neck) | 179°, 69°, 62° | **67°, 53°, 47°** (limit 40°) |

The throat bar stays 4 1/2 in. If the pods come out 5% heavy, the large neck drops to 37°, under the limit. A 4 3/4 in bar fixes that for 32 g.

## Where each part is

T is the tracker pod, B the battery pod. Gaps are the smallest on the drawing, in mm. Where the nearest thing is a wire or plug, the gap is to the space kept for it.

| Part | Pod | Size, mm | Size from | Smallest gap | To the lid | Powered by |
| --- | --- | --- | --- | --- | ---: | --- |
| Carrier A3 | T | 58.5 × 65 × 1.6 | maker (ours) | 3.9 to lid | 3.9 | Battery, through its charger |
| Connect Kit | T | 57.4 × 20.3 × 4.3 | maker | 0.15 to card wires | 3.6 | Charger OUT to socket J2 |
| SIM | T | 14.3 × 12.3 × 0.7 | maker | 1.4 to sockets | 9.2 | Kit |
| IMU ISM330DHCX | T | 17.8 × 25.4 × 4.5 | maker | 0.07 to card wires | 5.5 | Kit 3.3 V |
| SHT40 | T | 25.4 × 17.8 × 4.6 | maker | 2.1 to solar INA228 | 3.6 | Kit 3.3 V, Qwiic |
| Battery INA228 | T | 20.3 × 25.4 × 10.1 | maker | 0.05 to its wires | 6.6 | Kit 3.3 V, Qwiic |
| Solar INA228 | T | 25.4 × 20.3 × 10.1 | maker | 0.05 to its wires | 0.31 | Kit 3.3 V, Qwiic |
| microSD board | T | 25.4 × 22.9 × 3.5 | maker | 0.49 to IMU plug | 4.0 | Kit 3.3 V, soldered |
| microSD card | T | 11 × 15 × 1 | maker | 2.9 to base | 4.6 | microSD board |
| GNSS patch | T, nose | 28 × 28 × 8 | **assumed** | 0.2 to its slot | 0.2 | Passive |
| LTE antenna | T, lid | 42 × 11 × 1 | **assumed** | stuck to the lid | 0 | Passive |
| Panels A and B | both lids | 66 × 113 × 3.1 | maker | 0.64 to lid, its tape | 0.64 | Sources |
| Battery, 6600 mAh | B | 56.5 × 70 × 19 | maker | 0.12 to thermistor | 0.24 | Source |
| Thermistor 1, charger | B | 3.3 round | maker | 0.12 to battery | 2.2 | Charger, 75 µA |
| Thermistor 2, records | B | 3.3 round | maker | 0.12 to battery | 2.2 | Kit 3.3 V through 10 kΩ |
| Charge guard | B | 36 × 24 × 8.2 | **assumed** | 0.8 to lid | 0.8 | Battery, in series with + |
| Harness cable | both | 6.2 round | **assumed** | 0.92 to lid | 0.92 | |

Every row, with sources: [fit.csv](fit.csv). The tightest moving gap is 0.21 mm, from the solar INA228's plug room to the lid's rim as it goes on.

- **IMU:** same place and axes on every collar, screwed to two standoffs. The middle of its board is at X 10.99, Y −9.6, Z 20.47.
- **Card:** opening the lid is enough. It slides out toward the free end. Changing the SIM means unplugging the Kit.

## Wiring

- **Sensors:** one Qwiic chain from the IMU board's free socket: battery INA228 (0x40), solar INA228 (0x41), SHT40 (0x44). The carrier's own spare Qwiic socket is 1.7 mm from the wall, so no plug goes in.
- **Battery current:** red core → battery INA228 → carrier. **Solar current:** both panels, each through a diode → solar INA228 → carrier. Both use the boards' screw clamps.
- **Idle cost of the two INA228s:** about 1.5 mA with their lights, or 36 mAh a day (est). Cutting the light's trace saves 6.
- **Card and thermistor 2:** seven thin wires soldered on top of the Kit's pads. P0.16 to P0.19 for the card, P0.20 for the thermistor. They stay free with a MAX-M10S fitted.
- **GNSS lead:** nose to Kit is 62 mm in a straight line, so the patch's 44 mm lead can't reach. A 100 mm U.FL extension does, with 43 mm to spare.
- Pins and colours: [WIRING.csv](../platform/WIRING.csv).

## Order of assembly

1. Solder: panel leads, IMU pins, Kit battery lead, card wires, INA228 jumpers.
2. Nose: patch in, lead through, silicone, cure.
3. Tracker pod: carrier, SIM, Kit, IMU, battery INA228, SHT40, spacers and solar INA228, microSD board.
4. Battery pod: pack, thermistors, plugs and fuse, charge guard.
5. Boots and bridge on the cable, clamp both bases to the strap, plug in, join the GNSS lead last, close the lids.
6. Throat bar, then slide it until the pods hang level.

## If the nape cable is cut

- The battery pod goes silent. The tracker pod runs from its own panel in daylight, may brown out when LTE sends, and stops at night.
- Every sensor and the card are in the tracker pod, so logging goes on while there is power. The battery INA228 reads zero, which marks the fault.
- Charging stops: thermistor 1's line is open. The GNSS lead isn't in the cable.
- Any single core: red or green stops the battery, brown loses the far panel, grey stops charging, blue loses the second temperature. The other three aren't used on Falcon.

## Proposed substitutions (you approved the parts list, so these need your yes)

| Listed part | Instead | What is lost |
| --- | --- | --- |
| BQ24074 board, $14.95 | Same chip on the carrier | USB bench charging, and swapping a bad charger |
| MAX17048, $5.95 | Battery INA228 counts charge, carrier reads voltage | A ready-made percent figure, unless the carrier's MAX17260 is fitted. It had no stock at JLCPCB on 2026-09-27. Without it the board still works |
| Pololu 5 V, $9.15 | Nothing: the Kit takes 3.6 to 4.65 V directly | Below 3.6 V the pack is outside the Kit's listed range. Test the last of the charge |
| Pololu 3.3 V, $12.83 | Kit's own 3.3 V, over 400 mA | A separate rail: a card fault can now pull down the Kit |
| 100 mm Qwiic leads, 5 | 50 mm, 3 | Nothing. The long ones have no room to fold |
| Inserts, M3 × 6 screws, PETG for 09D, C cassette | Square nuts, M3 × 16, 15A's prints, steel bar | Nothing: 15A's own hardware |

The first four save $42.88 a collar at list price, before the carrier's own cost. The A3 carrier isn't ordered or tested. **Before ordering it,** I would add an 8-pin socket for the card and thermistor wires. That removes 7 joints on the Kit.

## Handwork per collar

37 solder joints (9 IMU pins, 13 card wires, 6 for its small parts, 4 panels, 2 Kit lead, 3 jumpers), 4 splices, 4 screw clamps, 2 silicone cures. This assumes the harness maker fits the fuse and thermistors. The charge guard isn't counted.

## Unresolved, worst first

1. **Battery and charging.** The 6600 mAh pack is not approved, and the charge guard has no circuit. Only its space is checked.
2. **USB service.** The Kit has its own charger. With USB in and the carrier connected, it may push into the carrier's output. Unplug J2 first until tested.
3. **GNSS.** The patch's size is a guess, and it sits 73 mm from the LTE antenna. The Kit uses one radio for both, so 1 Hz records will have gaps while it sends.
4. **Energy.** GNSS at 1 Hz draws about 43 mA (Nordic's figure). Each day, idle draw adds about 65 mAh, motion 28 and uploads 39. Without sun that is about 17 days at 4 h of GNSS a day, 4 days at 24 h. All calculated in [wren/energy.txt](../wren/energy.txt), none measured.
5. **Solar voltage.** Two diodes in a row leave about 5.4 V, or 4.7 V with a hot panel (est). The charger needs 4.5 V. A carrier pad after its own diodes would remove one.
6. **Ground is one core,** where 15A had two. The charger's hot limit acts about 2 °C late at 0.5 A (26 AWG cores).
7. **Tight room.** A Qwiic plug and its bent wires get 5.3 mm. Several gaps are under 0.5 mm. Print one tracker pod and try the real boards first.
8. **Not designed:** the breakaway release and the ID tag.
9. **15A moved on.** It changed at 14:31 CT, after our 14:00 copy. I took over its real cable (igus, 26 AWG, up to 6.5 mm) and 12 mm vent stickers. The drawing uses 6.2 mm for the cable: measure it before printing boots.
10. **Sealing** is untested. 15A's open items still apply: [platform README](../platform/README.md).
