# Build an opencollar (alpha) mechanical prototype

Start with two small pieces of PETG. The first test checks whether the lid can seat on its locating pins. The goal is a set of three empty pods on an open strap, supported on a bench.

**Keep this build unpowered and off animals.** Use inert shapes instead of batteries, panels and electronics. Keep the strap open. There is no verified breakaway closure, weather seal, internal board carrier or field qualification. The illustrations are CAD renders.

![Pods A, B and C with the common body and three different lids](images/family.jpg)

## 1. Print the fit pair

Read the [parts list](BOM.csv) by stage. Start with the rows marked `first`. The reference rows identify components for later measurements. You can run the mechanical tests without buying electronics.

1. Prepare a ventilated print area with emission capture. Follow the [NIOSH small-shop guide](https://www.cdc.gov/niosh/docs/2024-103/default.html) and the filament maker's safety and drying instructions.
2. Open [FirstFit.stl](coupons/FirstFit.stl) in your slicer. Use millimetres, 100% scale and the supplied orientation. Keep both pieces on the bed.
3. Select your own printer, nozzle, plate and filament. The P2S reference uses a 0.4 mm nozzle, textured PEI, 0.20 mm layers, four walls and 15% infill. Use 10% infill for Body only. Check temperatures against your spool. Preview the first layer and bridges before every print.
4. Let the plate cool. Place the piece with pins on its flat base. Keep the base attached. Lower the matching piece over the pins with the curved ends together. One pin enters a round socket and the other enters a slot.

![The two small parts that check cap alignment](images/test.jpg)

**Pass** when both faces land flat under light hand pressure and lift apart freely. Stop for rocking, a tight pin or a bridged socket. Inspect the first-layer edges and socket roofs before changing dimensions. Keep screws and inserts out of these shallow test holes.

### Plan the print time

The P2S PETG estimates include support waste. Your slicer may differ. The ten retained parts total about **611 g and 18 h 13 min** before test pieces, reprints and assembly.

| File | Number to print | PETG per job | Time per job |
|---|---:|---:|---:|
| FirstFit | 1 test pair | 14 g | 37 min |
| [Web](coupons/Web.stl) | 1 test piece | 23 g | 56 min |
| [Plate](stl/Plate.stl) | 3 | 13 g | 33 min |
| [C](stl/C.stl) | 1 | 38 g | 1 h 10 min |
| [Body](stl/Body.stl) | 3 | 140 g | 3 h 50 min |
| [Cassette](stl/Cassette.stl) | 1 | 27 g | 1 h 11 min |
| [A](stl/A.stl) | 1 | 48 g | 1 h 33 min |
| [B](stl/B.stl) | 1 | 39 g | 1 h 11 min |

## 2. Check the strap before printing the shells

Print one Web test piece and one Plate. The plate prints with the strap face down. Place the plate over Web with the four screw recesses facing out. Match the arrows and put the notch over the projection. The screw holes form a 40 × 64 mm rectangle.

![Belt clamp orientation and screw paths](images/clamp.jpg)

Center a flat strap offcut between the parts. Measure width, free thickness and compressed thickness. All four screws must clear the strap edges. Do not drill through the strap. Check both rounded exits. Stop for trapped stitching, rocking or pinched edges. Compare movement on dry and damp samples under the same hand pressure. Record slip in millimetres.

![Webbing between the housing and the plate](images/web.jpg)

The CAD checks covered 44.45 and 50.8 mm widths and 3 and 4 mm compressed thicknesses. The wider strap has only 0.6 mm nominal clearance to the notch when centered. Repeat this test on the real body at each strap position.

## 3. Fit all three caps on one body

Print C and one Body first. Then print the cassette and caps A and B. Keep the supplied orientation. Enable supports for Body, A and Cassette. Check the preview under the wide housing shelf and around the antenna pockets. Inspect bridges on the other parts too.

Remove supports after cooling. Check for cracks, bowed rims, torn screw seats or sagging pocket roofs. Confirm the housing measures approximately 171 × 92 mm in plan. Keep the blind floor intact.

![Open shell with the locating pins at the nose](images/empty.jpg)

Read the recessed letter underneath each cap. Align the arrows toward the long nose. Lower each cap vertically without screws. Check both long seams against a light. Each cap should seat without force and lift off without catching. Never pull a gap closed with screws. Set the part aside if it fails.

## 4. Check the fasteners

There are four lid inserts and four strap plate inserts per body. Practice on a matching scrap block with full-depth holes first. The nominal pilot is 4 mm in diameter and 6 mm deep. Compare your insert with the [M3 × 4 candidate](https://www.adafruit.com/product/4255). Follow the insert supplier's installation instructions. Reject a cracked, loose or raised insert.

Measure screw length from under the head. Subtract the actual material below the head, compressed web and any extra gap. Compare the result with the insert threads and blind floor depth.

| Joint | Nominal stack below head | Trial screw | Reach into body |
|---|---:|---|---:|
| Lid | 2 mm | M3 × 6 | 4 mm |
| Plate and 3 mm web | 6 mm | M3 × 10 | 4 mm |
| Plate and 4 mm web | 7 mm | M3 × 12 | 5 mm |

An M3 × 12 through the thinner stack can hit the floor at 6 mm. Check each head against the 6.6 mm diameter, 2 mm deep recess. Start all four by hand, alternating opposite corners. Stop for proud heads, bowing, binding or insert movement. No torque or retention rating is established.

## 5. Check the removable ballast cassette

![Exploded view of the ballast cap, cassette and body](images/stack.jpg)

1. Place the empty cassette in C over a catch tray. Check that the lid still seats. Remove the cassette.
2. Pass two ties under the crossbars before loading. The paired nicks mark the side for both heads.
3. Start with three smooth dummy layers, each 104 × 44 × 1.4 mm. Tighten the ties evenly and trim flush. Check for bowed rungs or cut ties.
4. Lower the cassette straight into C. The cap retains the cassette. Check for interference, rattle and movement inside the closed shell over the tray. Try up to eight inert layers, using two fresh ties per stack. Defer actual ballast selection until A and B have measured masses.

![Cassette with an illustrative stack of six layers](images/ballast.jpg)

## 6. Check component space

Print the [two-page clearance worksheet](Electronics-fit.pdf) at actual size on US Letter paper. Verify the 50 mm bar. Stop if the scale is wrong. The previous mount had header and USB conflicts.

Try the [panel dummy](coupons/Panel.stl) on both solar caps. The 113.5 × 66.5 × 3.1 mm gauge omits the cable pad and plug. Keep the panel unbonded.

With A upside down, lower the [35 × 35 × 7 mm patch dummy](coupons/Patch.stl) at the pocket's 59° angle. Slide it 35 mm toward the nose. Reverse the slide to remove it. Stop if the dummy binds.

![Angled patch insertion](images/start.jpg)
![Patch seated in the nose](images/seat.jpg)

Check the 12.6 × 46 mm LTE pocket for sag. Rehearse independent cable runs with thread. Leave slack to lift the lid. Keep the perimeter and screw paths clear.

Use the [board gauge](coupons/Board.stl) for outline only. Measure the headers, J2, fitted USB plug and lead exits against the [board drawing](https://wiki.makerdiary.com/nrf9151-connectkit/assets/images/nrf9151_connectkit_dimensions_reva.png). Keep the board outside the body until a carrier supports it and clears every connection. Never close a cap over loose hardware.

## 7. Finish the bench set and repeat in ASA

After all fit checks pass, print two more bodies and plates. Recheck every joint. Lay A and B on opposite sides of the top of a supported form. Position C at the bottom. Leave the strap ends free. Inspect each plate for shifted webbing and protruding screws.

![Illustrative pod positions around a form, with closure space reserved](images/collar.jpg)

Keep the PETG set for comparison. Use a separate set of 24 inserts for a full ASA build. If you lack source extraction to the outdoors, outsource the ASA trial. Use a matching ASA profile and monitor the print throughout.

1. Print [Warp](coupons/Warp.stl) in light, unfilled ASA with an 8 mm outer brim. Stop for lifting or scraping. After cooling, remove the brim. Reject rocking or any corner gap over 0.5 mm on a flat surface.
2. This 3 mm sample ends at layer 15 at the reference layer height. Watch the next taller part closely through layer 25 and until cool.
3. Repeat the fit pair, strap test and one-body sequence before printing the rest. Keep shrinkage adjustments specific to the material.

Record the revision, printer, filament lot, settings, actual dimensions, discarded grams, print time and hands-on time. Photograph the first failure before changing one variable and repeating the test. A successful fit still leaves sealing, release, electronics retention, runtime and animal welfare untested.
