# Raptor 1 batch planning

The targets are one bench fixture, five total, then twenty total. These are planning estimates. Count and inspect stock before assigning a unit ID.

Each fixture uses one Makerdiary nRF9151 Connect Kit, one 1575R-A patch, one 48-inch strap, a flat ASA plate and 12.7 mm tape. The table assumes the first set is usable. The strap estimate uses the historical $23.10 unit price before shipping.

For sequential checks, share a USB-C data cable, logging host, measurement tools and flat reference. Confirm cable clearance, tape adhesion, remaining material, nozzle and plate condition. Budget for simultaneous logging separately.

## Additional requirements and totals

Each additional set needs one kit, one patch and one strap. Quantities below credit the first candidate set only. Add one to the shortage of any missing or failed first item. Confirm whether a replacement kit bundles the patch. Do not count it twice.

| Total IDs | New sets this step | Cumulative missing of each | Plates total | ASA total | Tape total | Printer total | Assembly total | ASA cost | Additional strap parts |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 001 | 1 | 0 | 1 | 24 g | 1 m | 1.5 h | 30 min | $0.77 | $0 |
| 001–005 | 4 | 4 | 5 | 96 g | 5 m | 5.5 h | 150 min | $3.07 | $92.40 |
| 001–020 | 15 | 19 | 20 | 366 g | 20 m | 20.5 h | 600 min | $11.71 | $438.90 |

Step from five to twenty adds 15 sets, $346.50 strap parts, 270 g, 15 printer hours and 450 hands-on minutes. For consumables subtract verified usable stock from each target, floored at zero. No spare allowance beyond the material estimates. Add a strip for each requalification.

- Estimates only. Solid volume in mm³ is (110 × width − 32) × 2.4. [ASA profile](../rook/print/p2s_asa/filament.json) uses 1.05 g/cm³ and $31.99/kg. Round up for brim and purge. Use roughly 25 g/h plus 15 minutes per job, rounded to half hours, borrowing the historical A3b slice rate of 156.12 g in 355 minutes. Small jobs can differ. Replace with actuals. Allow 10 minutes each for fit, mounting and inspection per unit after first setup. Excludes software preparation, cooling, rework and two capture sessions per unit.
- For N sets with the first located, incremental replacement budget in USD = (N − 1) × (23.10 + kit price + separate patch price) + ASA cost + tape used + missing tools/cables + freight and tax. Add N × 0.5 × labor rate for assembly. Kit and exact patch prices, roll length, labor and delivered costs are unknown. Existing stock may avoid cash spend. Historical single-strap delivered price was $34.05. No purchase implied.

## Why a separate carrier?

The [Rook saddle](../rook/cad/SADDLE.md) attaches to its own base. A separate removable plate lets us test board clearance, antenna routing and logging before committing to an enclosure. Keep the [print history](../rook/print/PRINT-HISTORY.md) with the test plan. A successful slice gives no evidence of flatness after cooling.
