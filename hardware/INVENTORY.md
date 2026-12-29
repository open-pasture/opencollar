# Hardware on hand

**The official list of what we have and its sizes. If another file disagrees, this one wins.** What to order is in [bom.md](bom.md).

Last updated 2026-12-23 from photos, packing slips and orders. **Nobody has counted or measured the parts yet.** Confirm each quantity, then write the caliper reading in the last column. A measured number beats every other one.

"Seen" is what proves we have it: **photo** (the part, its bag or its box is in a picture), **slip** (Adafruit's packing slip only), **log** (reported arrived in the build log, no photo).

Photos: parts layout (`photos/2026-09-25-parts-layout.jpg`), Adafruit slip and tools (`photos/2026-10-02-*.jpg`), and a later desk photo (`photos/desk-parts.jpg`, date unknown).

## Electronics

| Part | Qty | Seen | Size used, mm | Where the size comes from | Measured |
| --- | ---: | --- | --- | --- | --- |
| Makerdiary nRF9151 Connect Kit, pins fitted | 1 | photo | 55.88 × 20.32 × 1.0 board, 57.4 long with USB-C, 3.26 above and 1.95 below the board | Maker's drawing | |
| LTE flex antenna, 3M 300LSE backing, U.FL | 1 | photo | about 40 to 44 × 10, lead about 49 | Scaled from a photo | |
| GPS patch 1575R-A, U.FL | 1 | photo | about 28 × 28 board, 25 × 25 ceramic, lead about 44. **Thickness unknown**, 8 assumed | Scaled from a photo | |
| SparkFun MAX-M10S, GPS-18037 | 1 | photo, bag label | 38.10 × 30.48 × 1.6, SMA 6.1 past the edge. **Height to the top of the SMA unknown** | Board file | |
| Adafruit ISM330DHCX, 4502, with loose pins | 1 | photo, bag label | 25.4 × 17.78 × 4.53 | Maker's CAD | |
| SparkFun Qwiic Buzzer, BOB-24474 | 1 | photo | 25.4 × 25.4 × 1.6, buzzer 2.5 high with a side mouth | Board file | |
| Adafruit bq24074 charger, 4755 | 1 | photo, bag label | 38.10 × 33.02 × 1.6. **Height unknown**, 11 assumed | Board file | |
| Voltaic P124 panel, R4G | 2 | photo, one label read | 113 ± 0.5 × 66 ± 0.5 × 2.8 +0.3 −0.5 | Maker's drawing | |
| Adafruit 851, SMA socket to U.FL plug | 1 | slip | 150 ± 3 cable, 1.8 round | Data sheet | |
| Adafruit 960 GPS antenna, SMA plug, 5 m | 1 | photo | not recorded | | |
| Adafruit 372 10K thermistor | 1 | slip | 3.3 round body | Adafruit | |
| Hologram SIM | 1 | photo | nano size punches out | | |

## Batteries

| Part | Qty | Seen | Size used, mm | Where the size comes from | Measured |
| --- | ---: | --- | --- | --- | --- |
| Adafruit 353, 6600 mAh | 1 | photo, box label 353B | 69 × 54 × 18 listed, up to 70 × 56.5 × 19 | Adafruit, and the cell maker's drawing | |
| Adafruit 1781 protected 18650, 2200 mAh | 2 | photo, box labels 1781B | 69 long × 18.4 round | Adafruit | |
| PKCELL LP503562, 1200 mAh | 1 | photo | about 62 × 35 × 5 | From its part number | |

## Cables, hardware and strap

| Part | Qty | Seen | Size used, mm | Measured |
| --- | ---: | --- | --- | --- |
| Qwiic cable, Adafruit 4210 | 2 | slip | 100 long | |
| Qwiic to socket cable, Adafruit 4397 | 2 | slip | 150 long | |
| 1.25 mm 2-pin pigtails, label seems to say 30 pairs | 1 bag | photo, bag label | 80 long | |
| Jumper wires, socket to socket | 1 ribbon | photo | not recorded | |
| Silicone wire kit, 22 AWG | 1 | photo | not recorded | |
| M3 stainless screw, nut and washer kit | 1 | photo, label partly hidden | 35 of M3×10, 30 of M3×16, 25 of M3×20 and more. Tall socket heads. Hex nuts, 250 | |
| M3 × 4 brass inserts, Adafruit 4255 | 1 pack of 50 | slip | 4.2 round × 4 | |
| 48 in blue neck strap, 1 3/4 in nylon | 1 | log | 44.45 wide. **Thickness unknown**, 3 to 4 assumed | |
| 2 mm silicone O-ring cord | 1 | ordered | 2 round | |
| M6 ePTFE vent, VENT-PS2NGY-O8001 | 1 | ordered | M6 × 0.75, 12.3 long | |
| Adhesive heat-shrink kit | 1 | log | assorted | |

Tools are in [tools.md](tools.md). **No calipers are on that list.**

## Older records that are out of date

Trust this list over these. They were not changed.

- **1781 cells "pending purchase approval":** `rook/bom/HARDWARE-FIT.md`, `carrier/SPEC.md` section 11, `rook/print/PRINT-HISTORY.md` and `docs/firmware/rook-gap-list.md`. The desk photo shows two labelled boxes. Their use in the collar is a separate decision.
- **MAX-M10S "not arrived":** the build log entry for 2026-10-02 and `docs/firmware/rook-gap-list.md`. The desk photo shows its labelled bag, but not the M6 vent.
- **Adafruit 851 for the GPS patch on the M10S:** `prototype-cart.md`. By its data sheet neither end mates: it has a socket where the M10S has a socket, and a plug where the patch lead has a plug.
