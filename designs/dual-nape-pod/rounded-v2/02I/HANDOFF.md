# Pebble 02I · Prototype review for Matthew

**Lead design selected 20 December 2026. Review scope is unpowered fit and engineering review.** Charging, fabrication release and animal trials remain on hold. No assembled prototype has been validated.

| A · Tracking and local cues | B · Local cues and reserved space |
|---|---|
| ![A with cap hidden](stock/A-open.png) | ![B with cap hidden](stock/B-open.png) |
| [Top view](stock/A-top.png) · [35 paths](stock/A-routes.csv) | [Top view](stock/B-top.png) · [30 paths](stock/routes.csv) |

The views hide the caps and keep the lid-mounted components in their installed positions. Blocks show space allowances. Use the [wiring sheets](Wiring.pdf) for connections. The rendered cable paths do not specify cut lengths or pin locations.

## Decisions carried into the prototype

- **Mechanical interface.** Keep the crown open. A and B sit at −50° and +50°. The strap runs along X and the lid lifts along +Z. Both bodies measure 156 × 92 × 33 mm. Allow 2.3 mm maximum modeled panel projection and 54.8 mm overall depth including the pad at the modeled belt thickness. Use the external 58 × 78 × 5 mm passive clamp to keep the floor intact. Lid centers are at X ±65, Y ±31. Clamp centers are at X ±20, Y ±32. All dimensions are in mm.
- **Common electronics.** Each pod has its own P124, protected 3.5 Ah cell, solar charger, temperature guard, Bluetooth controller, buzzer, motor driver and motor. Bluetooth links the pods without a cable through the strap. The selected charge thresholds are 10–38 °C with a 6.8 µF nominal delay capacitor. These are review targets.
- **A only.** Use the nRF9151 kit’s GPS and LTE connections, IMU and 4012 regulator. This saves the separate receiver footprint and allows for greater radio demand. Secure the tracker bridge before attaching the kit. Verify screw access and a way to remove the bonded board.
- **B only.** Keep the 2123 regulator. The removable 40 × 26 × 14 mm gauge checks spare space. There is no active shock module, electrode assembly or energized plate.
- **C and strap.** Retain the lower 180° ballast concept in the budget. Its keeper, blank cap, closure and release still need review. The 17 mesh files cover A and B only. The shoulder blank is not a C lid.

## Review package

Start with [the engineering record](README.md), [parts by pod](BOM.csv), [mesh quantities](Meshes.csv) and [cost assumptions](Cost.md). The one-off estimate is $428–544 new or $319–425 after assumed stock credits. Confirm inventory before ordering. No purchasing approval is implied.

[Dual CAD](dual.py) extends the [common core](stock.py) and [shared geometry](../model.py). The [B drawing set](stock/02I.pdf) shows the earlier common core before adding the status buffer. Use the dual CAD and [A](stock/A-bounds.csv) and [B](stock/B-bounds.csv) bounds for current placements. Extract the entire archive with its parent files intact. See [reproduction instructions](README.md#reproduce). STL coordinates use assembly datums. No sliced print jobs are included.

## Evidence required before release

| Open issue | Evidence to return |
|---|---|
| Fit and service | Compare measured board stacks, JST and coax exits, sensor thickness, clip spread and actual compressed belt with CAD. Confirm both lids can open without pulling wires. Record interference and dimensions with photographs. |
| Antennas | Both antennas lie completely below the panel footprint. Compare GPS fix quality and LTE performance with the panel installed and removed. Confirm antenna types and cable lengths. |
| Charging | [Seven of 96 thermal cases](stock/review/power/guard.txt) missed pack limits. At 60% residual charge the [delay model](stock/review/power/delay.csv) gives 177 ms against a possible 510 ms sensor startup. Require instrumented battery-emulator evidence for repeated restarts, sensor faults and thermal lag before approving cell charging. |
| Peak power | [Demand cases](stock/review/power/loads.txt) reach 945 mA in A and 345 mA in B at 5 V. Verify both rails, supply sag, protection and temperatures under coincident loads. |
| Mechanical retention and sealing | Check the [seal](stock/review/seal/README.md), [clip and contact](stock/review/retention/README.md), ballast restraint and strap release on fixtures. Measure actual assembled mass, sound and pad acceleration. |

Record results against **02I**, including part revisions and deviations. Preserve this baseline when evaluating a successor. Any physical release needs a separate decision.
