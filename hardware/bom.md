# Bill of materials

**What we need to order, checked against [INVENTORY.md](INVENTORY.md) on 2026-12-23.** The inventory is the official list of what we have and its sizes. This page is what each design needs. When something arrives, change the inventory first, then this page.

The order list is for [Pannier 15A](pannier15/README.md), from its [parts list](pannier15/BOM.csv). Nothing in it has been printed or tested yet, and 15A is not approved as the lead design. Rook's own parts are at the end.

- **Order for one** is what one collar needs, minus what we have.
- **Order for 20** is the total for 20 collars with spares, minus what we have. It is not on top of the first order. Hold it until three collars work.
- Prices and stock come from web searches on 2026-12-23. Check them before paying.

## 1. Order now

These let us measure our parts and test the GPS before printing a collar.

| Part | One collar needs | Have | **Order for one** | Order for 20, with spares | What to buy |
| --- | ---: | ---: | ---: | ---: | --- |
| Digital calipers, 150 mm, with a depth rod |  | 0 listed | **1** | 0 | Any. Skip if you own a pair |
| SMA plug to U.FL jack adapter | 1 | 0 | **1** | 21 | [RF Solutions ADP-UFLM-SMAM](https://www.digikey.com.au/en/products/detail/rf-solutions/ADP-UFLM-SMAM/5845797), DigiKey. Our Adafruit 851 does not fit either end |
| SMA plug to SMA socket cable, 100 mm | 1 | 0 | **1** | 0 | [GCT CAB527RF-0100-A-1](https://www.digikey.com.au/en/products/detail/gct/CAB527RF-0100-A-1/18801097), DigiKey. Listed with a 6 week lead time, so check for a stocked one. Only for our short-lead GPS antenna |
| Quectel YFGA025E3DM GPS antenna, passive | 2, **on Osprey only** | 0 | **2** | 0 | [DigiKey 2958-YFGA025E3DM-ND](https://www.digikey.com/en/products/detail/quectel/YFGA025E3DM/26239557), about $6. 25 × 25 × 7.5 mm, 100 mm lead. For the bench test of two antennas 27 mm apart, then for the collar. The test also uses the SMA adapter above. US stock not checked |

Also check the filament: one collar takes 204 g of PETG and 12 g of TPU 95A. Twenty take about 4.5 kg and 0.35 kg with spares. No record says how much is here.

## 2. Order for the first collar

Order after the nose test piece fits and the GPS works beside the LTE antenna.

| Part | One collar needs | Have | **Order for one** | Order for 20, with spares | What to buy |
| --- | ---: | ---: | ---: | ---: | --- |
| Stainless M3 × 10 low-profile button screw | 8 | 0 | **8** | 180 | ISO 7380 button head, 1.65 mm high. **Not the kit's screws:** their heads come within 0.5 mm of the hide |
| Stainless M3 × 5 screw | 4 | 0 | **4** | 90 | Any head. Not longer |
| Stainless M3 thin square nut DIN 562 | 28 | 0 | **28** | 620 | [McMaster 97258A101](https://www.mcmaster.com/products/jam-nuts/thread-size~m3/). The kit's hex nuts do not fit the pockets |
| M3 male-female standoff 11 mm | 2 | 0 | **2** | 44 | [Harwin R30-3001102](https://www.digikey.ca/en/products/detail/harwin-inc/R30-3001102/2264483). Listed with a 6 mm stud: cut it to 5 |
| M2 female-female standoff 11 mm with two M2 × 5 screws each | 2 | 0 | **1 kit** | 5 kits | [270-piece M2 kit](https://www.amazon.com/Standoff-270Pcs-Female-Female-Assortment-Plastic/dp/B08V4H6JX6). Has ten 11 mm standoffs and 180 M2 × 5 screws, enough for 5 collars |
| 2.54 mm male pin strip | 1 | 0 | **1** | 22 strips of 40 | Any. The motion sensor's bag has its own strip, so the first collar uses only 12 pins |
| O-ring AS568-047 silicone 50A | 2 | 0 | **2** | 45 | [McMaster, size 047](https://www.mcmaster.com/products/o-rings/dash-number~047/), 50A soft silicone. Check the hardness and material before paying. Our 2 mm cord is too thick |
| Cable tie 2.5 mm wide | 2 | 0 | **2** | 50 | Any |
| Self-fusing rubber mastic tape 1.65 mm | 1 | 0 | **1** | 2 rolls | 3M Scotch 2228 |
| Round ePTFE vent sticker, 12 mm outside, 8 mm inside | 4 | 0 | **1 pack** | 1 pack of 100 | [Amazon, choose OD 12 × ID 8 mm](https://www.amazon.com/Waterproof-Breathable-Hydrophobic-Membrane-3-5mm-35mm/dp/B0D8ZMZ3J5). One sticker does both the vent and the sound holes. Our M6 vent does not fit this design. No tested water rating. Backup for the vent holes only: Gore VE80814, 8 × 14 mm, not checked in the CAD |
| Soft closed-cell foam 3 mm thick | 2 | 0 | **2** | 45 rings | A small 3 mm sheet, cut by hand |
| Outdoor acrylic foam tape 0.64 mm and 1 mm foam tape and super glue | 1 | 0 | **1** | 1 set | 3M VHB, 0.64 mm. The super glue is already here |
| Nylon-faced closed-cell neoprene 5 mm thick 78 × 64 mm | 1 | 0 | **1** | 22 | One 5 mm sheet |
| Qwiic cable 50 mm | 2 | 0 | **2** | 42 | [Adafruit 4399](https://www.adafruit.com/product/4399), $0.95. Stock shown both ways |
| JST-PH 3-pin male and female lead pair | 2 | 0 | **1 pack** | 3 packs of 20 pairs | [20-pair pack, 26 AWG, 150 mm](https://www.amazon.com/JST-PH-Female-3Pins-Connector-Connectors/dp/B0F6T4FWPQ). One half on each solar panel, the other half on the harness |
| Neutral-cure silicone sealant | 1 | 0 | **1** | 1 tube | Any hardware store |
| Mild steel throat bar 2 × 4 1/2 × 1/2 in with four 4 mm plain holes | 1 | 0 | **1** | 20 | Laser cutter or local steel shop |
| SparkFun Qwiic Buzzer BOB-24474 | 2 | 1 | **1** | 39 | SparkFun BOB-24474, [$10.50](https://www.sparkfun.com/sparkfun-qwiic-buzzer.html) |
| Adafruit DRV2605L 2305 | 2 | 0 | **2** | 40 | [Adafruit 2305](https://www.adafruit.com/product/2305), $7.95 |
| Coin motor 10 × 2.7 mm | 2 | 0 | **2** | 42 | [Adafruit 1201](https://www.adafruit.com/product/1201), $1.95 |

## 3. Slow, made to order

| Part | One collar needs | Have | **Order for one** | Order for 20, with spares | What to buy |
| --- | ---: | ---: | ---: | ---: | --- |
| Cable harness to WIRING.csv | 1 | 0 | **Build 1 by hand** | 22 made | Parts below, wiring in [WIRING.csv](pannier15/WIRING.csv). About 19 soldered joints each, so have a maker build the 20. Ask [MiniProto](https://www.miniproto.com/quote) (New York, no minimum order) and [LCSC Cable](https://lcsccable.com/customize) for quotes, with the [one-page sheet](pannier15/harness/harness-sheet.pdf) and [wire list](pannier15/harness/wire-list.csv). Neither has confirmed this harness |
| OpenCollar carrier board rev A3 | 1 | 0 | **5** | 22 | JLCPCB, planned as 5 assembled boards. See [SPEC.md](carrier/SPEC.md). The fuel gauge chip was out of stock on 2026-09-27 |

### Parts for a hand-built harness

The jacket is 160 mm, with 110 mm and 90 mm of loose cores, so each harness uses 0.36 m of cable. If a maker builds the 20, they supply these.

| Part | One harness needs | Have | **Order for one** | For 22 | What to buy |
| --- | ---: | ---: | ---: | ---: | --- |
| Cable, 8 cores of 26 AWG | 0.36 m | 0 | **1 m or 3 ft** | 8 m | [igus CF98.PLUS.01.08](https://www.igus.com/product/CF98_PLUS), $15.93, but the page does not say per foot or per metre. Up to 6.5 mm across, bends to 26 mm, 2.5 A a core, resists sun and cold. Core colours match WIRING.csv. These are from the data sheet of CF98, the version it replaced |
| JST-PH 8-pin plug housing | 1 | 0 | **1** | 22 | JST PHR-8, DigiKey |
| JST-PH ready-crimped lead, 24 AWG, 12 in | 3 | 0 | **3** | 66 | [JST ASPHSPH24K305](https://www.digikey.com/en/products/detail/jst-sales-america-inc/ASPHSPH24K305/6009459), about $0.50. Cut in half for six pins. All are black, so label them |
| JST-SH 3-pin lead | half a cable | 0 | **1** | 11 | [Adafruit 6404](https://www.adafruit.com/product/6404), $1.50. Cut in half. Go by pin number, not colour |
| JST-SH 4-pin leads | 1 cable | 1 spare | **0** | 21 | [Adafruit 4210](https://www.adafruit.com/product/4210), $0.95. Cut in half for both ends. Out of stock when checked |
| JST-PH 2-pin lead that takes the battery's plug | 1 | 0 | **1** | 22 | [Adafruit 3814](https://www.adafruit.com/product/3814), $0.75. Check + and − against the pack |
| 2 A fuse with wire leads | 1 | 0 | **1, plus spares** | 22 | [Littelfuse 0251002.MXL](https://www.newark.com/littelfuse/0251002-mxl/fuse-pcb-2a-125v-very-fast-acting/dp/12J4213), about $1.24. The 2 A rating is a proposal |
| 10K thermistor | 1 | 1 | **0** | 21 | Adafruit 372 |
| Heat-shrink | a few cm | in our notes | **0** | 1 kit | Check the kit is here |

## 4. Already here for the first collar

| Part | One collar needs | Have | Order for 20, with spares | Notes |
| --- | ---: | ---: | ---: | --- |
| Stainless M3 × 16 low-profile button screw | 12 | 30 | 248 | From the M3 kit. Its tall heads clear the hide by 6 mm here. Buy low-profile button heads for the rest |
| Stainless M3 × 20 low-profile button screw | 4 | 25 | 86 | From the M3 kit. Buy low-profile button heads for the rest |
| Nylon strap 1 3/4 in (44.45 mm) wide 3 to 4 mm thick | 1 | 1 | 20 | The Heritage strap. No photo, so check it is here |
| Qwiic cable 100 mm | 1 | 2 | 20 | Adafruit 4210. On the packing slip only. The second one is cut up for the harness |
| 1.25 mm 2-pin pigtail | 1 | 1 bag | 0 if the bag holds 30 pairs | One bag. Its label seems to say 30 pairs |
| Makerdiary nRF9151 Connect Kit with flexible LTE antenna | 1 | 1 | 19 | Makerdiary nRF9151 Connect Kit, with its LTE antenna |
| SparkFun MAX-M10S breakout | 1 | 1 | 19 | SparkFun GPS-18037 |
| ISM330 motion breakout | 1 | 1 | 19 | Adafruit 4502 |
| 1575R-A GNSS patch | 1 | 1 | 19 | Ours has a short lead, so the first collar also needs the 100 mm SMA cable from step 1. For more, order a 100 mm lead |
| Adafruit 353 battery pack 6600 mAh | 1 | 1 | 19 | Not approved as the collar battery yet |
| Voltaic P124 solar panel | 2 | 2 | 38 | P124 |

## Decisions that change this list

- **Battery.** Adafruit 353, 6600 mAh, is a PROPOSED ALTERNATIVE, NOT APPROVED. Two Adafruit 1781 protected 18650 cells remain the plan of record. We have one 353 and two 1781 cells, so neither choice needs a battery order for one collar. 15A is drawn for the 353. The 1781 cells need a different battery pod.
- **One buzzer or two.** 15A uses two, for left and right cues. Mono or stereo is still Cody’s open call. We have one.

## Main parts and what they do

![First parts layout](photos/2026-09-25-parts-layout.jpg)

| Part | Model | Role | Notes |
| --- | --- | --- | --- |
| Main board | Makerdiary nRF9151 Connect Kit | MCU + LTE-M/NB-IoT modem + GNSS | nRF9151 SiP (Cortex-M33). nRF52820 interface MCU gives CMSIS-DAP flashing and USB-UART over USB-C. BQ25180 LiPo charger, TPS63901 buck-boost. Nano-SIM slot. U.FL for LTE and GPS. Onboard GNSS LNA, enabled by nRF9151 `COEX0`. Firmware: nRF Connect SDK / Zephyr. |
| GNSS receiver | SparkFun MAX-M10S, GPS-18037 | GNSS for the collar | SMA jack. Compared with the nRF9151’s own GNSS on the bench. |
| LTE antenna | Flexible adhesive antenna, U.FL | Cellular | 3M 300LSE adhesive backing. Connects to the `LTE` U.FL. |
| GPS antenna | Ceramic patch, 1575R-A, U.FL | GNSS | Connects to the Kit’s `GPS` U.FL, or to the MAX-M10S through an SMA plug to U.FL jack adapter. Ceramic face points at the sky. |
| Motion sensor | Adafruit ISM330DHCX, 4502 | Motion | |
| Buzzer | SparkFun Qwiic Buzzer (BOB-24474) | Audio cue | I2C default 0x34; a second board’s address is set in software with `setAddress()` (JP1 is volume only). |
| Battery | Adafruit 1781 protected 18650 | Collar power | One cell per dual-cell pod — plan of record. |
| Battery | Adafruit 353 3.7 V 6600 mAh | Spare | PROPOSED ALTERNATIVE, NOT APPROVED (battery/cue pods under `hardware/rook/stl/alt_pods_unapproved/`); dual-cell pods remain the plan of record. |
| Battery | PKCELL LP503562, 3.7V 1200mAh LiPo | Bench power | 2-wire lead with connector. Polarity must be checked against the board before connecting. |
| Jumper wires | Dupont female-female, ribbon | Bench wiring | Reach the buzzer through the Adafruit 4397 Qwiic to socket cables. |

## Rook only

Not needed for 15A. Cap styles and stack math: `hardware/rook/cad/SADDLE.md`. Gable STLs: `hardware/rook/stl/node_v1_cap/`. Slim + saddle: `hardware/rook/stl/node_v1_cap_saddle/`.

| Part | Model | Rook needs | Have | Notes |
| --- | --- | ---: | --- | --- |
| Cap lid screws (gable v3) | M3×40 button head ISO 7380 A2/304 + M3 bonded sealing washer | 8 | None listed | Through the 41.4 mm gabled base into lid inserts |
| Cap lid screws (slim / saddle) | M3×16 button head ISO 7380 A2/304 + M3 bonded sealing washer | 8 | None listed | Through the 19 mm slim base into lid inserts (~3 mm grip, 2 mm pocket spare). The M3 kit’s M3×16 have tall socket heads |
| Cap clamp screws (gable v3) | M3×8 button head | 4 | None listed | Cap clamp bars flush on underside |
| Cap clamp screws (slim / saddle) | M3×14 button head | 4 | None listed | Bar+saddle+0.6 gap → mouth 10.5; tip 3.5 into blind pocket (M3×16 risks seal). Round down |
| Heat-set inserts | Adafruit 4255 M3×4 brass | 36 | 50, on the packing slip | Cap 12 (8 lid + 4 clamp), pods 16, CW 8. Iron ~220 °C PLA / ~245 °C ASA; press flush. |

## No longer needed

- **Nano-SIM:** a Hologram SIM is here.
- **Qwiic to socket cable:** two Adafruit 4397 are on the packing slip.
- **USB-C data cable:** not on any order, but the build log shows the board powered over USB-C on 2026-09-25. Check you still have the cable.
