# The five R1 collars on Pannier 15A

All five pass the CAD fit check (`platform/cad/verify.py`), December 23, 2026. Falcon's first case print failed (reported December 27, 2026). No collar has been built, measured, powered or radio-tested.

| | Mass, est. | Balance on a small / middle / large neck | Hardware that differs from Falcon |
| --- | ---: | --- | --- |
| [Falcon](falcon/FIT.md) | 1299 g | 67 / 53 / 47° | The common build |
| [Wren](wren/FIT.md) | 1298 g | 68 / 54 / 47° | Four board lights cut |
| [Kestrel](kestrel/FIT.md) | 1300 g | 66 / 52 / 46° | Insulating discs, threadlocker and a paint line |
| [Osprey](osprey/FIT.md) | 1359 g | 72 / 58 / 51° | Own tracker lid, second receiver, two new antennas, third current monitor, longer throat bar |
| [Swift](swift/FIT.md) | 1345 g | 61 / 48 / 41°, with parts 5% heavy | Buzzer, motor, driver, timeout board, LIVE/PARK plug, longer throat bar |

Balance is the knock the collar still swings home from. Our limit is 40°. Osprey and Swift are shown with the 4 3/4 in throat bar.

## New lids: only Falcon has been updated

> **Do not print the lids with bars.** Cody rejected them on December 29, 2026. Falcon's current design is in [falcon/soft](falcon/soft/README.md), and the table above still shows the older Falcon. The other four wait until Falcon's parts fit. The steps below are kept as a record.

The shared lids are now flat outside, with four loose bars round each solar panel ([why](platform/README.md#lids-and-throat)). Falcon's figures above are for the new lids. The other four rows are for the old ones.

- **Wren, Kestrel, Swift:** print the new [tracker lid](platform/stl/TrackerShell.stl), [battery lid](platform/stl/BatteryShell.stl), 4 [rails](platform/stl/PanelRail.stl) and 4 [ends](platform/stl/PanelEnd.stl). First run `cad/verify.py` on each `collar.py`; Swift's own checks too. Their bases and saddles stay as they are.
- **Osprey:** the same battery lid and bars. Its own tracker lid still has the old ribs. Build it again with `cad/build.py ../osprey/collar.py`, then run `cad/verify.py` and its `check.py`.
- **Do not print plates sliced before December 28, 2026.** They hold the old lids.

## Change on the A3 carrier before ordering it

1. **R17.** Leave it off. It wastes about 7.8 mAh a day on every collar (calculated).
2. **CUE_L.** Leave this socket off. It would bypass Swift's timeout.
3. **Worth considering:** an 8-pin socket for the card and thermistor wires, and a power switch for the card.

**Already fixed on the drawing (#54):** tracks ran under the metal at all six screw holes, H1 to H6. They now go round it, and KiCad's rule check guards each hole. Use no washers on H1 to H4, because an M3 washer reaches past the clear area.

## Firmware every collar needs

- Kit interface chip on v3.0.0. Version 2.0.0 can stay awake and use 55 mAh a day.
- Strong pin drive (H0D1) on the sensor bus. Its pull-ups add up to 1.6 kΩ.
- Check that the motion chip answers 0x6B. The maker's own photos show a different chip.

## Open on every collar

- The 6600 mAh battery isn't approved, and its charge guard has no circuit.
- The GNSS patch thickness (8 mm) is a guess. Several gaps are under 0.5 mm.
- The Kit's USB charger may push into the carrier. Unplug J2 first.
- Which pod end faces the head isn't set. Kestrel proposes the cable end toward the tail and the tracker on the cow's left.
- The strap's breakaway and the ID tag aren't designed.
- If the nape cable is cut, the white and yellow cores could touch battery voltage.
