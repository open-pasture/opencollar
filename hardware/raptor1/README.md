# Raptor 1 · R1-001 bench card

**First action when authorized** — Lay the unpowered parts over [the actual-size template](fit.svg). Check the underside battery socket and the antenna lead before spending filament. All twenty IDs are unbuilt. No print or hardware action has been authorized by this packet.

Use one 48-inch Heritage double nylon strap with buckle, one R1-A ASA plate, 12.7 mm Kapton tape, one Makerdiary nRF9151 Connect Kit and one 1575R-A patch. A USB-C data cable carries power and serial output to a logging computer. Keep the strap open on a dry stationary bench. Remove the plate by peeling the tape. No animal contact, field deployment, water exposure or pulling on the strap.

This build asks whether one person can mount them, recover timestamped fixes twice and remove them intact. Omit the buzzer, electrodes, stimulus hardware, batteries, charger, panels, SIM, LTE antenna, external GNSS, ballast and radio accessories. There is no autonomous recording, breakaway, enclosure or retention rating.

## 1 · Check fit without power

Use a scale or caliper and a flat reference. Verify the drawing's 50 mm bar. Dimensions below are mm. Origin is the upper left of the plate bounding box. X follows the strap. Record actuals in a private copy of [units.csv](units.csv) and attach the measurements below by unit ID.

1. Measure strap width and free thickness at three points over a clean 110 mm straight run away from seams, keeper and buckle. Check overall length and buckle separately. Nominal width 44.45 leaves 5.775 per side on the 56 wide plate. Require at least 3 each side. Thickness is unknown. The 3.8 and 4.0 design values are estimates. There is no slot to force it through.
2. Center the PCB at Y=28 with its USB end flush at X=0. Expected outline 55.88 × 20.32, PCB 1, top 3.26, bottom 1.95, USB overhang 1.5. Measure actual headers, solder tails, J2 position and plug boot. Support both long PCB edges on equal folded tape pads under bare margins only. Measure compressed pad height at least 0.5 above the deepest projection (nominal minimum 2.45). Require a stable seat, daylight under J2 and room for full plug insertion. Stop for a revised support if bare lands are absent, pads compress unevenly or the plug touches the plate.
3. Center the ceramic at X=84, Y=28, sky face up. A 25 square ceramic alone leaves 15.62 to the PCB end. Measure the whole patch board, shield, height and lead exit. Require the assembly inside X=68–100, Y=12–44, with an unobstructed coax exit. Trace the actual route to **GPS** U.FL, measure usable lead and route lengths, require a slack loop without a kink or side load. Do not stretch it or use LTE U.FL.
4. Confirm tape adheres to itself and the chosen clean surfaces. Verify a data-capable cable, host storage and a way to measure 0.5 mm lift. Stop on missing items or fit failures. Record the offending dimension before revising the plate.

## 2 · First article plan, only after separate approval

| Order | Local mesh | Size mm | Solid ASA | Planning allowance |
|---|---|---|---|---|
| 1 | [Full-length warp strip](R1-A-strip.stl) | 110 × 18 × 2.4 | 4.91 g | 6 g, 30 min |
| 2 | [Carrier](R1-A.stl) | 110 × 56 × 2.4 | 15.44 g | 18 g, 60 min |

Use separate centered jobs. Keep the broad face on Z=0 as exported, long edge along X, scale 100%, no supports. Proposed P2S 0.4 mm nozzle, textured PEI, ASA, 0.20 mm layers, four perimeters, solid fill and continuous 8 mm outer brim. Four 4 mm corner clips. No bridge or unsupported roof. Plan around a 126 × 72 footprint with brim. Review a fresh slice, plate clearance and the material profile before any print. No machine file is supplied.

Stop on edge lift, scrape, debris, detection pause or poor adhesion. After cooling and brim removal, log each corner gap on a flat reference, grams, time and defects. Reject rocking, cracks, sharp edges or any lift over 0.5 mm. Record strip result in print history before the carrier. A narrow strip cannot prove full-width flatness. Repeat on the full plate. Requalify after material or profile changes.

## 3 · Assemble and inspect

1. Mark plate and strap with the same ID on removable tape. Center the strap underneath. Wrap tape around both at X=10–22.7 and 87–99.7 before adding electronics. Overlap tape onto itself underneath. Keep adhesive off contacts.
2. Fit the checked supports and board. Secure with narrow tape tabs over bare PCB edges to plate, clear of controls, sockets and components. Secure patch by its backing edges. Keep the ceramic clear. Seat the patch lead at GPS with power absent. Anchor the lead jacket with slack and support the USB cable independently on the bench.
3. Mark witness lines. With power disconnected and over a padded surface, tilt the supported assembly 45 degrees each way three times. Reject any rocking, peeling, connector load, lost clearance or movement over 1 mm. Repeat inspection after capture. Disconnect power before peeling tabs. Never lift by a cable.

## 4 · Prove recording, twice

Use [data instructions](DATA.md). Require a reviewed image and configuration, no provisioned identity, no active, staged or bench boundary and no attached actuator. Stop on unknown image or state. The app attempts a chirp if it detects a buzzer. Do not send console commands or assume a reset clears flash.

Proposed engineering screen for each dry, stationary open-sky run, independent of any university protocol:

- Capture boot through the end. Require GNSS start and first timestamped fix within 10 minutes of GNSS start. Record elapsed time separately from GNSS UTC.
- From the first fix through second 299 require at least 285 distinct increasing UTC seconds, no interval over 5 seconds and a fix at or after second 299 to show coverage. Require at least 90% of the in-window fixes to report four or more satellites and accuracy at most 10 m together. This screens receiver output. It cannot establish position error against ground truth.
- Stop on heat, cable strain, restart, storage or modem error, unexpected identity, fence, cue, transmission or loss of capture. Preserve failures privately. Reject malformed or backwards time, missing raw evidence or a CSV that cannot be reproduced. Do not fill gaps.
- After an authorized fresh boot and refit, repeat with a new run ID. Keep both results. A failure holds replication until corrected and both runs repeated.

## 5 · Release gates

Use [the lot sheet](LOTS.md) and [Raptor 2 learning log](learning.csv). For each failure retain the unit, run, measurement, evidence digest, design decision and retest. Separate a mount problem from a receiver or logging problem before changing the next revision.

Release 002–005 only after 001 passes both runs, inventory counts close, and plate, tape method, firmware hash, capture settings and test thresholds are frozen. Have a second builder reproduce 002 from this card before 003–005. Require all five to pass individually, reconcile failures and actual material, time and labor, then review before 006–020. Keep failed IDs. Track repairs as new runs.

**Hold all external handoff.** The recipient, study, agreement and intended use are unconfirmed. Resolve recipient, protocol, endpoints, required accuracy and reference method, privacy, rights, retention, support, return terms and institutional approvals first. Require independent reproduction, per-unit acceptance records, reviewed documentation and explicit release approval. Any future wearable design needs separate engineering and welfare review including retention, snag release, fit, power, sealing, thermal and environmental verification and applicable animal-use approvals. This open tethered fixture cannot qualify for wear. Keep all stimulus absent.

Only synthetic data, blank forms and reviewed generic instructions belong in a proposed sharing bundle. Exclude local source records, receipts, serial mappings, credentials, photos, logs, real coordinates and timestamps. Review rights and obtain clearance before any publication or transfer.
