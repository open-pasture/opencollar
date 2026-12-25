# R1-04 Osprey: does everything fit?

**Yes, on the drawing.** All 31 lines of Osprey's column are accounted for. One printed part differs from the other collars: the tracker's lid. Nothing has been printed, measured or powered. The open risk is radio: the two GNSS antennas sit 27 mm apart, and nobody has tested what that does.

From `platform/`, with `~/pannier-venv/bin/python -B`: `cad/verify.py ../osprey/collar.py` exits 0 with 171 passes, and `../osprey/check.py ../osprey/collar.py` exits 0. The second covers what the platform's script can't: the second nose, receiver module, leads and antenna table.

![The double nose](images/noses.jpg) ![Inside the tracker pod](images/tracker-plan.jpg)

| | Falcon | Osprey |
| --- | ---: | ---: |
| Pods, mm | 76 × 124 × 30.6 and 28.0 | **the same** |
| Edge lift, middle neck | 6.0 mm | **6.0 mm** |
| Nose, wide × out | 31.4 × 21.5 mm | **56.2 × 22.3 mm** |
| Printed plastic, estimated | 212 g | **215 g** (sliced: lid +3.3 g, +6 min, no supports) |
| Collar, estimated | 1298 g | **1359 g**: 29 g in the tracker pod, 32 g of steel |
| Pulled home after a knock (small, middle, large neck) | 68°, 54°, 47° | **72°, 58°, 51°** (limit 40°) |

**Throat bar: 4 3/4 in.** With Falcon's 4 1/2 in bar the large neck gives 38° and fails. Even with the longer bar, pods 5% too heavy give 38° there.

## Where the second antenna goes

| Place | Tilt, 3 necks | Sky above 10° | To LTE | To first patch | Size | Run to its plug | Sealing | Catch risk |
| --- | --- | --- | ---: | ---: | --- | ---: | --- | --- |
| **1. One nose, two slots, LTE sticker moved (pick)** | 9, 3, 9° | 94, 98, 94% | 80 mm | 27 mm | nose 25 wider | 83 mm | one more lead hole | one wide step |
| 1a. Same, LTE sticker not moved | same | same | **55** | 27 | same | 83 | same | same |
| 2. Two noses, 5 mm gap | same | same | 82 | 34 | nose 31 wider | 89 | same | the gap can hook wire |
| 3. Nose on the battery pod | same | same | 155 | 107 | second nose there | 189 | coax through both boots, 4 or more parts change | a cut nape cable loses it |
| 4. Nose on the pod's free end | same | 75, 79, 76% | 134 | 87 | pod 28 longer | 30 | one more lead hole | sticks out along the neck |
| 5. Flat beside the panel | 59, 47, 41° | 61, 69, 73% | 134 | 90 | pod 28 longer | 31 | new base, lid, O-ring | none |

- Edge lift is 6.0 mm in all six. Places 2 to 5 are measured as points, not drawn in full. This is geometry, not signal.
- **Why place 1:** both antennas get the same tilt, the same sky and the same distance to LTE. No other place gives all three with one changed part.
- **LTE antenna:** the same sticker, moved from the end wall to the wall facing the throat. Both GNSS antennas are then 80 to 81 mm from it. Falcon's is 73.
- **Antenna: two Quectel YFGA025E3DM,** one for each receiver. 25 × 25 × 7.5 mm, passive, 100 mm lead, U.FL-type plug, 11.8 g, about $6 at DigiKey. The maker publishes a drawing.
- **Why not two 1575R-A:** that is a name many sellers use, its thickness is a guess, and a 44 mm lead can't reach. **Why passive:** the MAX-M10S has its own amplifier, and so does the Kit. An active antenna needs power that the Kit's socket isn't known to give, so the pair would not match.
- **Before plugging one in,** check with a meter that its middle pin isn't shorted to its shield. The breakout always puts 3.2 V there through 33 Ω.

## New or moved parts

| Part | Where | Size, mm | Size from | Smallest gap | Powered by |
| --- | --- | --- | --- | --- | --- |
| Two GNSS antennas | nose | 25.4 × 25.4 × 7.5 | maker, largest | 0.2 to the slot | Passive |
| MAX-M10S | carrier, on its 8-pin row and two standoffs | 38.1 × 30.5 × 6 | maker; height estimated | 0.8 to roof | Switched 3.3 V |
| INA228 at 0x45, no terminal block | 1 mm tape, face down under the MAX-M10S | 25.4 × 20.3 × 4.6 | maker | 0.53 to a socket | Switched 3.3 V |
| Load switch | already on the carrier: U3 | 2.9 × 1.6 body | maker | on the board | Kit 3.3 V |
| SMA to U.FL adapter | on the MAX-M10S | 33 × 9.2 kept | **no drawing found** | 0.75 to roof | |
| LTE antenna | lid, lower wall | 42 × 11 × 1 | **assumed** | stuck on | Passive |

![Under the receiver](images/under-receiver.jpg)

## The switched supply

- **Switch:** TI TPS2553, U3 on the carrier. It takes the Kit's 3.3 V and feeds CUE_R at about 260 mA at most. Osprey has no cue parts, so the port is free.
- **GPIO: none given up.** P0.07 already drives this switch, and a resistor holds it off at boot. All five receiver pins stay. What Osprey loses is any use of the cue ports.
- **Path:** U3 → CUE_R → 100 mm Qwiic cable → INA228 → its shunt → MAX-M10S 3.3 V hole. The antenna's bias comes from the receiver, so it goes off too.
- **The carrier's direct 3.3 V pin:** remove pin 2 from the 8-pin strip before soldering it to the MAX-M10S. Fit no pins in its 4-pin I2C row (J3). Pins 1 and 3 to 8 go in the socket as usual.
- **Five wires** from the INA228's pin row: GND, SDA, SCL and VIN− to J3's GND, SDA, SCL and 3.3 V. The fifth joins its own VCC to VIN+. Close its A0, A1 and VBUS jumpers. On the MAX-M10S, cut both light jumpers and the I2C pull-up jumper.
- **Back-power, I2C:** the CUE_R bus is behind the carrier's TCA4307, which disconnects with the same pin. On the main bus, a dead receiver's 2.2 kΩ pull-ups would have dragged down the IMU and monitors.
- **Back-power, UART, PPS, reset, wake:** nothing on the carrier pulls these up. Firmware must disconnect P0.22, 23, 24, 26 and 27, with no pull-ups, **before** P0.07 goes low. That is also their state after a reset. This isn't written yet.
- **Also goes off:** the third INA228 and the bus buffer (about 2.5 mA). Read the INA228's totals first, or they are lost. The breakout's own coin cell keeps its clock alive.
- **Harness:** leave the pink core's plug out of CUE_R. Take white and yellow out of the 8-pin plug. Otherwise a cut nape cable could put battery voltage on the receiver's bus.
- **If the receiver's own cable breaks,** only the MAX-M10S and its monitor stop. If it shorts, U3 limits the current.

## Is the comparison fair?

| Still different | What to do |
| --- | --- |
| Antenna place, 27 mm apart | swap the leads, below |
| Each antenna changes the other | bench test with one, then both, before printing |
| Lead: equal 100 mm, but the MAX-M10S adds an adapter and a jack | it stays with the receiver in a swap; measure it if you can |
| Amplifier: the Kit has an external one, the MAX-M10S its own | part of what is compared |
| Satellites: Kit GPS and QZSS only, MAX-M10S four systems | one run with both on GPS and QZSS, one with defaults |
| The Kit can't receive while LTE is active | compare LTE-silent seconds, then all seconds. The MAX-M10S keeps running through LTE |

**Swap:** nose 1 feeds the MAX-M10S and nose 2 the Kit. Exchange the two plugs inside the lid. Spare lead is 40 and 38 mm as built, 31 and 16 swapped. Run at one fixed open spot: normal, swapped, swapped, normal, each 24 h and starting 4 min earlier each day, so the satellites repeat. The average of (MAX-M10S minus Kit) over both states is the receiver. Half the change between states is the antenna and its place.

## Assembly and handwork

Falcon's order, except: tape and wire the INA228 to the MAX-M10S on the bench, two 11 mm standoffs on the carrier, then the module, its cable into CUE_R, then the IMU. No U.FL extension. About 57 solder joints, 20 more than Falcon, plus three cut jumpers. Splices, clamps and cures are the same.

## Unresolved, worst first

1. **Antennas 27 mm apart** may detune each other. Tape two at that distance and compare before printing. If it hurts, place 3 is next.
2. **LTE on the lower wall** is untested, and so is 80 mm from a receiver that listens while LTE sends.
3. **SMA adapter:** no length found. 33 mm is kept. It hangs on the jack, so pad it with foam. If it really is that long, the swapped lead has only 16 mm spare. **Two lead holes** rely on silicone, and the nose is wider to catch. **Tape holds the INA228** upside down over the charger. Heat and shaking are untested. The Kit's USB socket is 0.7 mm from the lid.
4. **Large neck:** 38° if the pods are 5% heavy. Weigh before use.

## One printed set for all five? A proposal, not done

Use this lid on every collar, with the Quectel antenna in nose 2 and nose 1 closed. Checked on Falcon: `verify.py` exits 0, 1297 g, large neck 48°. It costs each of the other four 3.3 g of plastic, 6 min, about $6, one more plugged hole and a nose 25 mm wider. It saves the U.FL extension, replaces the guessed antenna size with a maker's, and puts LTE in the same place on all five. I would do it only if the 27 mm test passes.
