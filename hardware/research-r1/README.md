# Adapt the latest OpenCollar design for five R1 research collars

Use one mechanical platform for five research collars. Keep Falcon, Wren and
Kestrel mechanically interchangeable. Try to fit Osprey and Swift with local
changes to the mounts, wiring or lids. Document any need for a different shell.

This is a planning snapshot from December 23, 2026. No fit or field release
has been established.

## Start with the research configuration

Use [allocation.csv](allocation.csv) to select the column for your collar.
The [workbook](OpenCollar-R1-BOM.xlsx) holds the packing checklists, sourcing,
prices and build notes. The CSV combines the Allocation quantities with the
Parts notes. Update both together if the build changes.

| Collar | Research workload | Physical difference from Falcon |
| --- | --- | --- |
| R1-01 Falcon | Record 1 Hz GNSS and 25 Hz six-axis motion during reference sessions. Send five-minute summaries. | Common build |
| R1-02 Wren | Measure motion wake, adaptive positioning and batched uploads. Leave the gyro off by default. | Same IMU and mounts. Verify that firmware can switch loads and measure sleep current. |
| R1-03 Kestrel | Log 50 Hz six-axis motion and timed bursts. Synchronize with observations or video. | Same hardware. Check rigid sensor alignment and sustained card writes. |
| R1-04 Osprey | Compare two GNSS receivers on the same animal and clock. Log LTE activity and antenna placement. | Add one MAX-M10S, one compact antenna and lead, a switched supply, wiring, retention and a third INA228. |
| R1-05 Swift | Log offline fence changes, silent cue decisions and temporary live tracking. | Add one buzzer, one DRV2605L, one motor, leads, restraint and an independent timeout and inhibit. Physically disconnect cue power for tracking trials. |

Access to cattle is limited to this pilot. Preserve raw data and keep the
IMU axes consistent across collars. Compare the same motion records with and
without gyro channels. Rotate software profiles where practical. Two GNSS
tracks measure disagreement. Absolute accuracy needs an independent reference.

## Find the current mechanical design

1. Check the latest design direction from the owner and the project handoffs.
   Run `git fetch origin` and `git worktree list`. Check relevant local
   worktrees for uncommitted designs as well as the default branch.
2. Read the candidate's build notes, source CAD, parts list, wiring and
   carrier specification. Record the chosen revision, path and commit.
   For uncommitted work, record file hashes and flag missing inputs. Keep the
   original files intact. Use one recorded revision for all five studies.
3. Map the functions below onto that design. The workbook uses Dimple 09D
   as a costing example. Replace its print mass, fasteners, seals and ballast
   estimates with the selected design's quantities before ordering.

At handoff, the newest local candidate found was **Pannier 15A** in
`~/OpenCollar-crest10/hardware/pannier15/`. Its files were untracked.
The branch name alone will not retrieve them. On `origin/main` at
`3ea0e7a9619923a5484b07348b991f760a75202d`, the published mechanical kit
was Dimple 09D in `hardware/alpha/`. Check for a successor before using either.

## Map the load to the design

| Function | Proposed R1 allocation | What to verify |
| --- | --- | --- |
| Tracker, A | nRF9151 Connect Kit, LTE flex, GNSS patch, SIM, ISM330DHCX, SHT40, SPI card board, 32 GB microSD, 3.3 V rail, carrier and one P124 | Include cable exits, connector height, antenna clearance, IMU orientation and card removal. |
| Energy, B | Protected 1S 6600 mAh candidate, BQ24074, charge guard, two thermistors, MAX17048, battery and solar INA228s, 5 V regulator and one P124 | Check restraint, thermal contact, current paths, peak loads and service isolation. Resolve the pack choice and use a single reviewed charging path. |
| Interconnect | One sealed A to B harness for power, solar and data | Trace every conductor and return. Allow for bends, flex, strain relief, seals and lid opening. |
| Balance, C | Passive captive ballast or equivalent throat mass | Recalculate balance from loaded masses. Keep the release accessible. No electronics are required here. |

If Pannier 15A is still current, reconcile these differences first.

- Its BOM assigns a MAX-M10S and two sets of cues to every collar. R1 uses
  the kit GNSS on all five, an extra receiver only on Osprey and one cue set
  only on Swift. Account for unused openings and Osprey's second antenna.
- Its A3 carrier includes a charger, a MAX17260 gauge and 16 MB of flash.
  Identify which functions it can replace. Preserve removable raw storage,
  humidity sensing, power measurements and independent protection. Check the
  eight-core harness against the revised loads and bus connections.
- Its BOM flags the 6600 mAh pack as unapproved. Resolve the conflict with
  the battery plan in `hardware/bom.md` before freezing the cavity.
- Use the tracker, battery and throat assemblies as candidates for A, B
  and C. Reconcile square nuts, boots, O-rings and the throat bar with the
  workbook. Count the selected mechanical parts once.

## Return a fit report

For each assigned collar, report the source revision and each part's
location, dimensions, evidence, minimum clearance and unresolved conflicts.
Distinguish supplier dimensions, CAD assumptions and physical measurements.
Include assembly order, service access, cable routing, sealing, mass and
balance. List changes to the common build, costs and remaining bench checks.

Check the fleet totals against five installed cards plus five spares, ten
solar panels, eleven installed INA228s plus one workshop spare, one extra
GNSS receiver and one cue set. Pack the farm kit once. Leave workshop stock
behind. Match each ID card and spare microSD to its collar.

Keep the work at the unpowered fit stage. Charging, release behavior,
water ingress, retention, comfort and supervised farm use still need review.
Swift also needs independent shutoff and reset persistence tests before cue
use. Electrical stimulation is outside R1.
