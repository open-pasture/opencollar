# R1 capture and data dictionary

The [application](../../firmware/src/main.c) requests one fix per second. A four-entry queue can drop fixes. Flash stores application state. Recovery of a GNSS track from the board is unverified. The deliverable is a **host recording**. No cloud, LTE, phone or onboard download path is assumed.

The original board ran a modem shell and later an older app with a boundary. The [current build](../../firmware/build.sh) uses MCUboot and a signed app. Historical boot and open-sky results do not validate this image. Require separate firmware verification for target `nrf9151_connectkit/nrf9151/ns`, exact merged image hash, compatible boot layout, [bench boundary disabled](../../firmware/Kconfig), clean provisioning and empty slots. Do not erase or flash under this packet.

## Capture after hardware approval

1. Start a new private run folder outside the repo. Record unit, run, image digest, operator code, mount revision, sky conditions, elapsed time to first fix, restarts and anomalies. Use separate folders for failed runs. Keep serial mappings separate.
2. Configure a receive-only terminal logger on the kit application UART bridge at 115200 8N1, no flow control or command input. Distinguish the interface MCU shell from the nRF9151 port. Save plain UTF-8 from boot as `raw.txt`. Reidentify ports each session. If boot was missed, the capture is incomplete.
3. Expect `OpenCollar ... starting`, `Not provisioned: GNSS only`, `Buzzer not found` and `GNSS started`. Stop on any contrary state or unexpected shell. Search lines are diagnostics. Retain them. Receiver UTC appears only on valid fixes. Never substitute host time.
4. Close the recording and hash it before conversion. From this packet directory, with `RUN` set to that private folder, use the following offline commands. Choose a new run ID and output for each capture.

```sh
sha256sum "$RUN/raw.txt"
python3 -I export.py R1-001 run01 "$RUN/raw.txt" "$RUN/fixes.csv"
sha256sum "$RUN/fixes.csv"
```

Keep digests and raw text alongside the CSV. Repeat the export to a new file and use `cmp` for reproducibility. Review boot, errors and the complete capture manually. The converter checks fix syntax and time order, not authorization or full acceptance. Use the [bench card](README.md) for the two-run screen.

## CSV v1

[Download synthetic CSV](sample.csv) · [Synthetic input](synthetic.txt) · [Offline converter](export.py)

| Field | Meaning |
|---|---|
| unit_id | Assigned bench ID R1-001 through R1-020, or SYNTHETIC |
| run_id | Operator-assigned session code, unique within unit |
| line | One-based raw source line for audit |
| utc | Receiver fix time in UTC, whole seconds, ISO 8601 with Z |
| lat_deg, lon_deg | Signed decimal degrees from PVT, north and east positive, six printed decimals |
| acc_m | Receiver accuracy estimate in metres, one decimal. No surveyed error or confidence level inferred |
| sats_used | Count of satellites marked used in fix |
| gap_s | Seconds since previous exported fix, blank first row. A 2 indicates one missing second at requested cadence |

The sample is invented and intentionally skips one second. Real location and time series remain private. No animal, owner, herd or research identifiers are required.

## Offline verification

From this directory run `python3 -I verify.py`. It compares the sample byte for byte, checks the tables and local links, rejects malformed, duplicate, fenced and out-of-range fixes, and tests a synthetic five-minute window with and without dropouts. The exporter prints a window verdict separately from the full-file missing-second count. A HOLD still writes valid rows for diagnosis. The two-row sample should report HOLD. PASS covers the numeric window only.

Run `python3 -I plate.py` to regenerate both binary meshes locally from their outlines. The standalone generator uses Python's standard library. The Rook Blender pipeline and product CAD are unchanged.
