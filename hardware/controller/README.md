# OpenCollar 1 controller lab

**Experimental. Do not order, assemble or power this board.** The first revision exposes three power problems we can work on before buying boards. The [off-the-shelf alpha build](../alpha/README.md) continues separately. The future housing will follow the electronics.

[![Rev A KiCad render with three power connectors at the front](renders/opencollar-06d.png)](renders/opencollar-06d-top.png)

[KiCad project](rev-a/controller.kicad_pro) · [Schematic PDF](rev-a/schematic.pdf) · [Editable sheets](rev-a/controller.kicad_sch) · [Routed PCB](rev-a/controller.kicad_pcb) · [Parts by reference](rev-a/parts.csv) · [Overhead render](renders/opencollar-06d-top.png)

## What is on the board?

Open the whole project in KiCad 10 with its standard symbols, footprints and 3D libraries installed. Keep the local libraries beside the board. Rev A (06d, pass 27) is a four-layer, 100 × 60 mm board. In the top view the lower left is (0, 0) mm and the connectors face the lower edge. The three front connectors from left to right are J5 solar, J6 dedicated service harness and J7 protected pack. J6 requires its own pinout.

| Area | Function |
| --- | --- |
| Left | U1 nRF9151 cellular modem, U14 SIM and J2 external LTE antenna socket |
| Center | U2 nRF54L15 processor, U11 flash and U8 motion sensor |
| Right | U3 MAX-M10S receiver, J4 external GNSS antenna socket and AE2 Bluetooth antenna |
| Lower center | U4 charger, U6 converter, U7 fuel gauge and R701 current shunt |

The renders hide reference text. Fifteen local STEP models approximate packages from dimensions. The other models come from the KiCad library. No antenna cables, battery, collar or enclosure are fitted. The parts list includes test pads and unpopulated positions. It is a design inventory, not a purchase list.

## What blocks an order?

These are calculated stresses on the control. No physical measurements yet.

| Test | Control result | Next decision |
| --- | --- | --- |
| Battery gauge at 300 mA | A shared copper path adds 11.96 mΩ to a 10 mΩ shunt in the model. The indicated current is 659 mA. | [Round 01](rounds/01-sense/README.md) separates the gauge tap. Keep K09 and K10 for review. |
| GNSS startup at 100 mA | With a 1.773 V source, 245.3 mΩ copper and 12 mΩ switch, the receiver sees 1.747 V before ripple. Target 1.764 V. | Compare a dedicated feed from C502 against a wider shared path. Check host and backup voltage in the same runs. |
| LTE burst at 550 mA | Warm 3.50 V source, 20 µF case. Modeled minimum 3.146 V against a 3.205 V target. | Shorten the pack-to-modem path. Repeat warm and aged cases with measured pack and connector resistance. |

Only the gauge experiment is reproducible in this directory. The GNSS and LTE numbers are baseline estimates from the routed power review. Recompute both on any new layout. A clean design-rule report cannot establish voltage margin, antenna performance, charging behavior or battery life.

## How to iterate

1. Follow the [iteration guide](../../docs/iteration.md). Start each round with the [experiment template](../../docs/experiment-template.md), one question, a named parent board and a loss condition. Keep the unmodified control.
2. Put new work under `rounds/NN-goal/`. Record dimensions, changes in parts and fabrication, inputs, commands, per-case results, rejected candidates and rollback. Make it possible to reconstruct each candidate from the parent.
3. Run the cheapest test first. Recheck previous failures on survivors. For changed copper, refill zones, run KiCad ERC and DRC with schematic parity, repeat the power checks and verify antenna returns and mechanical clearances. Have someone else reproduce the deciding case before promoting a new baseline.
4. Keep ordering on hold until power and RF reviews, footprint and pin audit, manufacturing data, independent checks and the bench plan agree on the same revision. Bench, assembly and field results remain separate decisions.

Run `python3 -I hardware/controller/rounds/01-sense/verify.py` from the repository root to check the frozen inputs and recorded decisions. The [round instructions](rounds/01-sense/README.md) cover the actual simulation.

The original routing snapshot has SHA-256 `b716401983cdcf467b464566282143a7ad7994b523f1787df17d9c494528732d`. This copy uses portable model links and adds missing package models. Removing the model blocks gives identical board text in both copies. Schematic title blocks and notes describe this standalone study. The board hash used by the generator includes those model blocks. Standard KiCad symbols and footprints retain their [KiCad library terms](https://www.kicad.org/libraries/license/).
