# Add parts to the platform without editing it
1. Write `collar.py` in your folder. `from loadout import Row`, then any of: `NAME` (its first letter picks your rows of [parts.py](cad/parts.py)), `ADD` (rows; same name replaces a platform row), `DROP` (row names), `NUMBERS` (constants of spec.py or pods.py), `NOTES` ({"allocation.csv line": "why it has no row"}), `reshape(name, solid)` (change a printed part).
2. Run from `platform/` with `~/pannier-venv/bin/python -B`: `cad/verify.py ../osprey/collar.py`, then `cad/render.py ../osprey/collar.py`. Reports, pictures and any STLs land in your folder. No argument means Falcon.
3. Only with `NUMBERS` or `reshape`: run `cad/build.py ../osprey/collar.py` first. It writes your own `stl/`. Give the reason, since one printed set for all five is the goal.
4. Working example: [example/collar.py](example/collar.py). It passes. Moved 4 mm up into the charge guard, or given address 0x40, it fails.

A row: name, pod, size, at (centre X, centre Y, **lowest** Z), label, source, power, grams, `kind="room"` for plugs and wires, `step` for assembly order (0 = no drop-in check), `i2c`, `pins` (P0 numbers), `shape` (a function, if a box is too crude). X- is toward the ridge, Z+ away from the neck. Row fields are explained in [loadout.py](cad/loadout.py).
Already in the table: MAX-M10S and its SMA plug (Osprey), buzzer, driver, motor, foam ring, membrane (Swift). Missing: Osprey's antenna, load switch and third INA228; Swift's timeout and inhibit. Verify fails until each has a row or a note.

| Free on the common build | Centre X, Y | From Z | Size X × Y × Z |
| --- | --- | ---: | --- |
| Tracker: above the empty GNSS sockets (gone on Osprey) | -13.7, -3.3 | 18.3 | 30.4 × 37.8 × 5.3 |
| Tracker: under the receiver, between its sockets | -11, -3 | 10.5 | 24 × 28 × 7.4 |
| Tracker: by the harness, toward the free end | -13.7, 32.8 | 17.0 | 9.2 × 31 × 7.2 |
| Battery: cue place (gone on Swift) | -7, -43 | 7.4 | 25 × 23 × 5.8 |
| Battery: between cue place and pack | 0, -26 | 13.5 | 40 × 7 × 8 |

- **Harness cores spare:** pink (switched 3.3 V, 250 mA), white, yellow (switched I2C bus) on every collar but Swift. J_HBUS pins 2 (BAT+) and 6 (P0.08) are free, but no core is left to join them.
- **GPIO free:** P0.22, 23, 24, 26, 27, at the GNSS socket. Osprey's receiver uses all five. Its load switch is the carrier's own cue-bus switch on P0.07, so no pin is given up.
- **I2C taken:** 0x36, 0x40, 0x41, 0x44, 0x6A on the main bus. MAX-M10S 0x42; cues 0x34 and 0x5A on the switched bus. **Osprey's third INA228 must be 0x45 (both jumpers), not 0x44:** that is the SHT40.
- **Qwiic:** no common socket is left. Osprey's MAX-M10S board has two, but there is no room for a plug in either. Solder to its pads.
- **Osprey's third INA228** is 10.1 high with its clamp block. No free space takes that. Leave the block off (about 4.6 high) and solder to its pin row.
- **Swift:** drill the seven 1.8 mm sound holes through the last 0.6 mm by hand. Unplugging CUE_R cuts only the pink power core and leaves both data wires joined. To disconnect the cues, move Swift's harness plug from LIVE to PARK, which cuts all four.
- **Balance:** Osprey and Swift as listed stay above the 40° limit by only 2 to 3° on a large neck. If you add mass, use a longer throat bar: `NUMBERS = {"BAR": (50.8, 120.65, 12.7)}` is 4 3/4 in, 32 g more, and needs no new print.
