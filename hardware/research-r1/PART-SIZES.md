# Part sizes from makers' records, 2026-12-23

Read from board files and product pages. Nothing here was measured on a real part. Board coordinates start at the lower left corner, in mm.

| Part | Board, mm | Height | Holes | Connectors | Source |
| --- | --- | --- | --- | --- | --- |
| microSD, Adafruit 4682 | 25.4 × 22.86 | 3.5 listed | 2.5 dia at (2.5, 20.3) and (22.9, 20.3) | 9-pin row on the y = 2.5 edge: 3V, GND, CLK, DO, DI, CS, DAT1, DAT2, DET. The card socket spans x 5.4 to 20. Its outline runs to y 27.1, so the card sticks out about 4.3 past the board | Adafruit SDIO microSD.brd, product page |
| INA228, Adafruit 5832 | 25.4 × 20.32 | 10.1 listed, with the green 3.5 mm terminal block it comes with fitted | 2.5 dia at (2.5, 17.8) and (22.9, 17.8) | Qwiic sockets on both short sides, y 5.2 to 12.6. Block at x 7.4 to 17.9, y 13 to 20. 8-pin row on the y = 2.5 edge also carries VIN+, VIN− and VBUS, so wires can be soldered there | INA228.brd, product page |
| SHT40, Adafruit 4885 | 25.4 × 17.78 | not found | 2.5 dia at all four corners | Qwiic sockets on both short sides | SHT40.brd |
| MAX17048, Adafruit 5580 | 25.4 × 20.32 | not found | four | Two JST-PH 2 and two Qwiic | MAX17048-STEMMA.brd |
| BQ24074, Adafruit 4755 | 38.1 × 33.02 | 11 assumed | four | USB-C and DC jack stick out 1.0 and 3.2 past one side | BQ24074.brd |
| Pololu 4012, 5 V | 15.2 × 15.2 | 5.6 | | Bare pads | Pololu |
| Pololu 2830, 3.3 V | 12.7 × 17.8 | 3.6 | | Needs 3.4 V in, 4.1 V at 1 A | Pololu |
| Thermistor, Adafruit 372 | 3.3 round | | | 457 mm lead, 28 AWG, B 3950 | Adafruit |
| ISM330DHCX, Adafruit 4502 | 25.4 × 17.78 | 4.53 with its Qwiic sockets | not listed here | Qwiic sockets on both short sides, 9-pin row on a long side | imu.brd, product CAD |
| Kit GPS socket | | | | U.FL, 6.35 from the board's right edge and 2.54 from the antenna end, on top | Makerdiary dimension drawing rev A |

**Added by Falcon:** the Qwiic (JST-SH) sockets on these boards stand 2.95 above the board, so the SHT40 board is 4.55 high. INA228 clamp pads: 3 is VIN+, 2 is VBUS, 1 is VIN−. The GNSS patch and its 44 mm lead are still only scaled from a photo.
**INA228 facts:** shunt 15 mΩ. Address 0x40 with both jumpers open, set by solder jumpers A0 and A1, four addresses in all. The VBUS jumper is open as sold: close it for high-side sensing. 10 kΩ I2C pull-ups and a power LED on each board.
**microSD:** 3 V only, no regulator.
**SHT40:** address 0x44, own 3.3 V regulator.
**Kit drawings:** `hardware.md`, dimension drawing, schematic and STEP are under `docs/` in github.com/makerdiary/nrf9151-connectkit. The STEP is 46 MB.
