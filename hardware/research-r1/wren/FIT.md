# R1-02 Wren: can the same collar use very little power?

**Yes, on paper.** Wren is Falcon's collar with four lights cut, one resistor left off, and different firmware. It should use **about 27 mAh a day**, where the same sums give Falcon 321 with four hours of GPS. Nothing has been measured, and Wren's firmware does not exist yet.

| Wren, by calculation | Expected | Good to poor conditions |
| --- | ---: | ---: |
| Asleep, doing nothing | **15 mAh a day (0.61 mA)** | up to 35 |
| Working: a fix every 5 min when moving, 8 uploads a day | **27 mAh a day** | 20 to 69 |
| Days without sun, from 5600 mAh | **176** | |
| Winter sun at 46° north, after my 0.3 factor for shade and hair | **130 mAh a day, 4.8 times the need** | |

All tables: [energy.txt](energy.txt). Rerun: `python3 -I energy.py`. The charge guard is left out because it has no circuit. Each 100 µA it draws adds 2.4 mAh a day.

![What is left asleep on Wren, and what was removed](images/floor.png)

## What sets the floor

**Common hardware, not the cellular chip.** Over half of Wren's 27 mAh a day is parts that sit asleep.

- **microSD card, 8.3 mAh a day.** It has no off switch. The 350 µA is SanDisk's 2013 figure for its microSD cards. This card has no public sheet.
- **Thermistor 2, 2.6.** It hangs on the card's 3.3 V all day. Falcon's idle figure misses it.
- **Two regulators, 2.5,** on the IMU and SHT40 boards. They cannot be switched off.
- **Everything else, 1.1.** That includes the cellular chip at 0.06.

This is enough to answer Wren's question, because the floor is steady and the PPK2 can measure it. For a lower floor, one wire takes it to 3.6 mAh a day: see the proposals.

## Does it fit?

**Yes, exactly as Falcon does.** `cd platform && ~/pannier-venv/bin/python -B cad/verify.py ../wren/collar.py` exits 0. All 28 lines are accounted for: 16 in the pods, 8 substituted, 4 outside. `fit.csv` and `balance.csv` match Falcon's byte for byte. Same prints, sizes, 1298 g and 6.0 mm edge lift.

Extra handwork: 4 trace cuts. No new solder joints.

## What firmware can switch off

| Load | Rail | How | Awake | Asleep |
| --- | --- | --- | ---: | ---: |
| nRF9151 | Battery | PSM, serial port shut | 43.1 mA GNSS | 2.7 µA (maker) |
| Kit's other chips and lights | Battery | Own firmware v3.0.0. Ours can't control it | 2.3 mA | 4.6 µA (calculated) |
| IMU chip | Kit 3.3 V | 12.5 Hz, gyro off | 1.2 mA | 11 µA (maker) |
| Each INA228 chip | Kit 3.3 V | Shutdown over I2C | 640 µA | 2.8 µA (maker) |
| microSD card | Kit 3.3 V | Sleeps by itself, clock stopped | 100 mA | 350 µA (assumed) |
| Cue-bus buffer and switch | Kit 3.3 V | EXT_EN low | 2.6 mA | 10 µA (maker) |
| Flash; gauge | Kit 3.3 V; battery | Command; by itself | 20 mA; 15 µA | 1; 5 µA (maker) |
| Solar charger; SHT40 chip | Battery; Kit 3.3 V | Nothing to do | 4.3; 350 µA | 4.3; 0.1 µA (maker) |
| 4 lights, 2 regulators, R17, thermistor 2 | Kit 3.3 V | **Cannot** | | 130 each, 53 each, 330, 109 µA |

- **INA228 shutdown works:** 30 mAh a day falls to 0.13. The count can still be read, but it misses whatever flows during shutdown, and losing power wipes it. TI does not say it survives a mode change: test that.
- **The SIM** has no separate switch. The modem powers it.
- **Card wires must idle high or be released.** Its board pulls them up with 47 kΩ, so each one held low costs 70 µA.
- **PSM depends on the network.** With eDRX at 82 s instead, the floor rises by only 0.4 mAh a day.

## Waking on motion

Yes. The IMU's INT1 reaches P0.29 and INT2 reaches P0.28 through the carrier, and any GPIO can wake the chip. Use the port event (1.8 µA), not the edge detector (18 to 600 µA). Check the IMU board's pin order against its printing first.

## GPS and LTE share one radio

GPS stops while LTE is connected. At an assumed 12 s each, Falcon's 288 uploads block 58 min a day (4%). Wren's 8 block 1.6 min. Take the fix first, then upload. A cold fix takes 30 s and orbits go stale in hours, so spacing fixes far apart saves less than it seems.

## Measuring it

- **Workshop:** loosen the red core at the battery INA228's VIN+ clamp and put the PPK2 between them, in ammeter mode. No soldering. USB out, panels unplugged. It reads up to 1 A.
- **Field, busy periods:** run the battery INA228 while GNSS or LTE is on. Offset is at most 67 µA, or 1.6 mAh a day.
- **Field, asleep: not properly.** That offset is 11% of Wren's floor, and about 3% if zeroed on the bench. But the monitor adds 0.63 mA, more than the floor itself. It can still catch a 2 mA fault.
- **Not measurable in the field:** the true sleep floor, each load by itself, and the pack's own loss. The gauge steps in 156 µA and, when quiet, reads every 5.6 s, so it can miss LTE bursts.

## Proposals for all five (not made)

1. **Flash interface MCU firmware v3.0.0 on every Kit.** Ours had v2.0.0 in the build log. After a USB session v2.0.0 can stay awake at 2.3 mA: **55 mAh a day.**
2. **Leave R17 off the A3 order: 7.8 mAh a day each.** The cue-bus chip holds that line low whenever the bus is off, through 10 kΩ. The carrier spec budgets only 10 µA there.
3. **Cut the four lights: 12.4 mAh a day each.**
4. **Switch the card's power: up to 10.9 mAh a day each.** Move its 3.3 V wire from the Kit to pin 2 of the empty CUE_L socket. The room for it passes `verify.py` with `SWITCHED_CARD = True`. Before switching off, finish writes and drive or release the card pins low, or they feed the card backwards. **Not on Swift:** that rail also powers cues. A separate switch on A3 would suit all five.

The two INA228s and SHT40 should not go on that rail while they share the main I2C bus: their pull-ups would feed it backwards.

## If the nape cable is cut

As Falcon. One difference: if only the grey core breaks, charging stops but Wren runs for months. Firmware must report it.

## Unresolved, worst first

1. **No firmware.** Today's keeps GPS on at 1 Hz with the serial port open, and has no sleep, IMU, card or monitor code.
2. **The charge guard** could swamp the floor.
3. **The card's sleep current.** Measure it first.
4. **GPS fix time.** I assume 5 s; Nordic's open-sky figure is 1.3 s. At 15 s and weak LTE, Wren needs 69 mAh a day.
5. **Falcon's list** still applies: pack, GNSS patch, A3 board, sealing.
