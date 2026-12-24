# Parts sheets for the five R1 research collars

**One page per collar, one overview and one fleet list.** Read [research-bom.pdf](research-bom.pdf), or the same pages in `sheets/`. `csv/` has the lists as data.

![The five collars](sheets/five.png)

- Nothing here has been built, printed or measured. "Fits" means it fits on the drawing.
- Parts marked "Proposed instead" and the 6600 mAh battery are not approved.
- "est." is a guess, not a quote. The case parts have no prices yet.
- Osprey has its own tracker lid, with a wider nose for two GPS antennas. Test two antennas 27 mm apart before printing it. The backup is the [nape cap](../osprey-cap/README.md).

## Making them again
`sheets.py` reads the `research-r1` folder: `allocation.csv`, `OpenCollar-R1-BOM.xlsx` and the Pannier 15A platform's CAD. **That folder is not in this repository yet,** so the scripts can't run from a fresh clone. These sheets are from its state at 16:16 CT on 2026-12-23.

`fitcheck.py` is a second fit check of one collar on a 0.5 mm grid.
