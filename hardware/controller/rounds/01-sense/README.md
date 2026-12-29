# Round 01 · Can the fuel gauge read the shunt instead of the load trace?

**Keep Rev A as the control. Carry K09 and K10 into review.** This is a routing study. No boards were made or tested. [Return to the controller lab](../../README.md).

## Why change the tap?

R701 is a 10 mΩ current-sense resistor. On [Rev A](../../rev-a/controller.kicad_pcb), the gauge samples the high side after the load current has already crossed a via and a narrow trace. The extra voltage drop looks like battery current. In a 300 mA discharge simulation, the control reads 658.8 mA.

Each candidate ends the load branch at its existing junction, then runs a separate trace from R701 pad 2 to the existing U7 pin 10 sense via. One additional through via and a detour on the NTC_WINDOW thermistor net make room. U7 pin 7 and all component positions stay fixed. This is still a two-terminal resistor. Solder and current distribution can change the effective tap.

## Comparison

Use the same 100 × 60 mm outline, stack, netlist, components and power paths. Reject a route if **any** case reaches 0.10 mΩ absolute copper error (1% of the shunt), or increases the R701.2 to U4.2 path resistance by more than 0.10 mΩ against that case's control. These are screening choices. They exclude resistor tolerance, self-heating, gauge error and manufacturing variation.

The [generator](variants.py) combines four tap heights, three via positions and two widths. All 24 layouts share one mechanism. [All 175 rows](results.csv) include the control and every rejection. K01–K18 survived the initial three cases. Adding four contact sensitivities eliminated K13–K18. Preserve the south-south case in future rounds.

| Layout | Width | Fine mesh reading at 300 mA | Worst absolute error across seven cases |
| --- | ---: | ---: | ---: |
| Control | shared | 658.825 mA | 12.6602 mΩ |
| K09 | 0.10 mm | 299.667 mA | 0.0403 mΩ |
| K10 | 0.15 mm | 299.805 mA | 0.0455 mΩ |

K09 has the lowest worst-case error in the sweep. K10 is the wider alternative at the same tap and via. The difference is too small to claim a physical advantage. Both use a tap starting at (53.375, 10.250) mm and a new via at (53.800, 11.000) mm. The fine mesh load path still measures about 105.92 mΩ versus 105.90 mΩ on the control. **Neither route fixes LTE supply loss or GNSS startup.**

[KiCad reports](checks/) show zero routing, connectivity or schematic parity findings for the control, K09 and K10. The other 22 layouts have no full design-rule check. The common schematic passed electrical checks on all five sheets. No independent review yet. The next reviewer should reproduce south-south, check that the thermistor detour does not degrade temperature sensing and compare a four-terminal shunt if tolerances erase the margin. Verify with a four-wire current reference in both directions before trusting any gauge reading.

Changes cost one plated hole and three additional trace segments per board. No BOM, tooling, assembly step or board area change is planned. Fabrication cost and assembly time are unmeasured. No material was consumed. Roll back by reopening the unchanged control and running the integrity check.

## Reproduce

From this directory, use Python 3.13 and KiCad 10.0.8 with matching libraries. The first command is the standard-library CI check. It checks recorded results, verifies the [snapshot hashes](SHA256SUMS) relative to the controller directory and regenerates the two finalist board hashes. Replaying the solver requires the optional packages.

```sh
python3 -I verify.py
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
work=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 .venv/bin/python -I sweep.py > "$work/replay.csv"
diff -u results.csv "$work/replay.csv"
python3 -I variants.py K09 "$work/K09"
python3 -I variants.py K10 "$work/K10"
for board in ../../rev-a "$work/K09" "$work/K10"; do
  kicad-cli sch erc --severity-all --exit-code-violations -o "$work/$(basename "$board").erc" "$board/controller.kicad_sch"
  kicad-cli pcb drc --refill-zones --schematic-parity --all-track-errors --severity-all --exit-code-violations -o "$work/$(basename "$board").drc" "$board/controller.kicad_pcb"
done
```

Refill zones when opening any generated copy. The generator preserves the original saved fills. It refuses an existing output directory or a changed board. Use a new round for a new parent. Solver and library versions may affect final digits. Inspect differences before changing any reference result.

## Model limits

[The solver](copper.py) uses linear triangular elements and the two copper nets from each generated PCB. [Pad polygons](pads.json) are the 12 fixed VBAT and VBAT_SENSE_HI contacts extracted with KiCad's pad polygon conversion at 0.001 mm tolerance, in board-local coordinates. No zones occur on these nets. Outer copper is 35 µm, inner copper 15.2 µm and resistivity 0.01724 mΩ·mm. Each via barrel joins adjacent sheets through its plated wall. The model drives one amp from R701.2 to U4.2 and Q1000.2 to R701.1. It adds the signed tap errors relative to the shunt. Indicated current equals 300 mA × (10 mΩ + error) / 10 mΩ.

The first two cases use 20 µm via plating and triangle area limits of 0.011 and 0.00275 mm². Thin uses the fine mesh with 15 µm plating. All start with nine equally weighted points at the center and ±22% of pad width and height. The remaining cases use the fine mesh with 20 µm plating. At each shunt terminal they weight the three rows 3:2:1 toward the named edge, low side first. These are deterministic stresses, without an assumed probability. They do not model solder in three dimensions, noise, heat or pack transients.
