# 02I · Dual pod layout

**Lead physical prototype · 20 December 2026**

[Matthew’s review brief](HANDOFF.md) · [Allocated parts](BOM.csv) · [Budget](Cost.md) · [Mesh quantities](Meshes.csv)

[A interior](stock/A-open.png) · [B interior](stock/B-open.png) · [A top](stock/A-top.png) · [B top](stock/B-top.png) · [Editable variants](dual.py) · [Wiring](Wiring.pdf) · [Collision log](stock/dual.txt)

**Use for unpowered fit development only.** Both designs keep the 156 × 92 × 33 body and identical clamp, 2.3 mm maximum modeled panel projection and independent BLE, audio and vibration electronics. B keeps a passive gauge. No active stimulus assembly. Rendered lid-off views show components at assembly coordinates with lid adhesive hidden.

### What changed from 02H

A uses the same rails with a 56.4 × 22 × 4.5 [tracker bridge](stock/tracker-bridge.stl) in place of the gauge. Fit the four recessed screws before attaching the nRF9151. The board must be released to access those screws. Verify screw bearing, adhesive serviceability, SIM and USB clearances. The kit is a 55.88 × 20.32 × 8 allowance with simplified components. The purple IMU and antennas attach to the lid. The yellow patch and dark LTE flex are 35 × 35 × 7 and 45 × 12 × 1 estimates. Measure the kit antennas and U.FL exits. Both are completely under the solar footprint in plan. Test with panel installed and removed before accepting the layout. No claim about reception. If degraded, move antennas to a separate strap radome and requalify cable sealing.

No nominal interference above 0.00001 mm³ in 19,701 A pairs or 17,578 B pairs. [A wiring](stock/A-routes.csv) adds five grouped paths to the original 30. These are cable volumes. Pad fanout, buffer terminations, antenna service loops and lid removal with the new harness are unresolved. The common 30-route bend check excludes A changes. A 7 × 6 × 4 status buffer allowance is in both layouts. B detail drawings below depict the core before this allowance. All 17 meshes passed reload, volume and archive checks.

### Power decision

A substitutes [Pololu 4012](https://www.pololu.com/product/4012) at (−21,29), Z5, reserving 15.4 × 15.4 × 5.7. B retains [2123](https://www.pololu.com/product/2123). Both listed at $9.95. A has higher idle draw. The [576 combinations](stock/review/power/loads.csv) assume a linear local rail, 40 mA controller/sensors, motor 60–150 mA, buzzer 45–95 mA, LED 0–60 mA, tracker 150–600 mA at 5 V, 80–90% efficiency and 3–4.2 V input. These are stress assumptions. The 500 mA reference is for comparison with the prior part. It is neither a guarantee nor the new regulator limit.

Concurrent peak demand is 945 mA at 5 V in A and 345 mA in B. Separating radio and cues reduces A to 700 mA. No scheduling implemented. Check up to 1.97 A modeled input against the pack, protection, charger path, regulator curves, connectors and sag. Both local 3.3 V rails may see 285 mA. Verify regulator headroom and thermal response. No measured peaks or A runtime prediction.

The supervisor now targets 6.8 µF. Fresh starts pass all 75 modeled cases. At 60% residual charge the minimum modeled delay falls to 177 ms. Seven of 96 thermal ramps still miss the pack limits. Keep charging on hold. See the electrical review below.

**Hold charging. Use the CAD for an unpowered fit prototype only.** The common core replaces the 5648 with a delayed active-high supervisor on a catalog breakout. This requires hand assembly. Fresh starts pass the assumed timing sweep. Short dips, long thermal lags and single faults remain release blockers. Both variants use this core. No hardware was purchased or modified.

[One-off cost](Cost.md) · [Three CAD sheets](stock/02I.pdf) · [Interior](stock/inside.png) · [Harness](stock/routes.csv) · [Electrical review](stock/review/power/Findings.md) · [Source](stock.py)

## Common core and B detail sheets

Keep the 156 × 92 × 33 mm body. Strap along X, +Y toward the motor, lid lifts +Z. Z zero at outside floor. P124 top 35.3 mm, 2.3 above rim. Raised pad at −19.5 gives 54.8 total depth. Lid axes X ±65 Y ±31. Passive 58 × 78 × 5 bolt-on plate X ±20 Y ±32. Unchanged open crown and ±50° plan. The baseline script checks earlier A/C cargo against the base. See dual.py for current A. The removable bay remains a passive gauge.

- Retain Adafruit 4755. Reserve 20 × 16 × 6 at (44,26) from Z5 to 11 for an insulated carrier, Adafruit 1230 SOT adapter, TPS3840PH30, passives and hardwired terminations. Two 5 × 14 × 1.2 feet at X37 and 51 with 0.4 bonds each side support a cut insulating sheet spanning the whole footprint. Confirm insulation, underside joint relief and retention. The purple solid is the assembly limit. The breakout alone measures 10.16 × 7.62 in the published CAD. The supervisor envelope cleared 130 selected placement perturbations. Even a 45 mm square TI evaluation board estimate conflicts with shell and electronics here.
- TMP390EVM detached section centered (−5,−27) from Z24.3 to 27.1. The 23 × 18 × 2.8 budget is estimated from TI guide Fig 1 using the 2.54 pitch J3 scale. Verify overall dimensions, actual sensor offset and solder protrusions. The 0.30 contact interface and 1 mm sensor projection are assumptions. Barrier gap 0.90. A +1 mm vertical shift collides. Separate NTC now at X −24.
- Keep the protected Ø19 × 68.5 maximum pack, clip pair and lead spool. [Retention](stock/review/retention/README.md) still needs 1.39 mm spread per arm. Raised pad touches 102/150 rigid cases, flush 78/150. No prediction of vibration effectiveness. [Seal analysis](stock/review/seal/README.md) gives loss of local compression at 0.10 mm lift. No ingress rating.
- [Nominal geometry](stock/checks.txt) checks 186 solids and 17,205 pairs. No overlap above 0.00001 mm³. [Placement](stock/review/geometry/placement.csv) covers ten groups at five offsets in 26 directions against selected neighbors. [Meshes](stock/review/geometry/meshes.csv) reload as 17 watertight single positive volumes. [Bends](stock/review/geometry/fillets.csv) clear 30/30 at 3× OD and 23/30 at 5× OD. Minimum jacket gap just 0.100 mm. Wire endpoints are routing allowances, not a pin map or cut list.
- [Service](stock/review/geometry/verify.txt) clears 17 modeled Ø6 driver paths and PH pulls through 8 mm against rigid parts. Release the long enable harness before lifting the controller or motor driver. Support panel leads and lift the gauge before removing charger. [Clamp](stock/review/geometry/clamp.csv) retains the M3 × 10 suggestion for 3 mm compressed belt, M3 × 12 for 4 mm. [Loaded cavity modes](stock/review/geometry/modes.csv) start near 1.07–1.13 kHz. Exterior sound untested.
- [Selected solid PETG volume estimate](stock/review/retention/mass.csv) gives 286.99 g before electronics, soft material and hardware. Print coordinates are assembly datums. Drop and orient separately. Two each of feet for supervisor, saddles, rails and stops, four audio feet, remaining common files one each. Use the tracker bridge only in A and the optional gauge only in B. Select compliant materials for pad and flex. Verify P2S orientation, clip behavior and boss supports. No sliced plates.

## Reproduce

Run python3 wiring.py to refresh electrical sheets. From extracted 02I use Python 3.13 with parent requirements.txt and model.py. Set PYTHON to your interpreter and run `bash rerun.sh`. Run `python3 -B stock-atlas.py` for drawings with VTK and Liberation Sans, then `python3 pack.py` for the checked archive. Auxiliary files supply inherited geometry only. No firmware or active stimulus work.

## Dual-cue electrical proposal

[Two sheets](Wiring.pdf) · [Editable overview](dual.svg) · [Pin assignments](nets.svg) · [Regenerate](wiring.py)

The electrical proposal supersedes the earlier A inventory allocation. It uses the [kit's own GNSS and LTE connectors](https://wiki.makerdiary.com/nrf9151-connectkit/hardware/) plus a [XIAO](https://wiki.seeedstudio.com/XIAO_BLE/) in each pod. Use separate grounds and BLE between pods. Confirm the [kit pinout](https://wiki.makerdiary.com/nrf9151-connectkit/assets/images/gpios_pinout.png), GPIO voltage during startup and absence of back-power through UART. Do not drive external VBUS with USB attached. Both XIAO battery ports stay empty. Physical termination and transient response remain unverified. The estimate for B cannot predict A runtime. Confirm the two kit antennas are in inventory. Run python3 wiring.py with rsvg-convert and pdfunite available to recreate the sheets.
