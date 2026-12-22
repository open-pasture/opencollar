# Agents

Project skills live in `.claude/skills/`. Read `.claude/skills/cody-mode/SKILL.md` before any work.

## Gates

CI (`.github/workflows/ci.yml`) runs these. Run them before you push. This is the only gate list: `scripts/check-gate-list.py` fails when CI runs a repo tool this section doesn't name, so add a new CI step here in the same change.

- `scripts/check-iteration.sh`
- `python3 -I scripts/package-alpha.py`
- `python3 -I hardware/raptor1/verify.py`
- `python3 -I hardware/controller/rounds/01-sense/verify.py`
- `make -C firmware/tests/host`
- `scripts/check-no-wall-clock.sh`
- `scripts/check-vectors.sh origin/main`
- `python3 -I protocol/reference/opencollar_decode.py --test protocol/vectors/v2/records.json`
- `python3 -I protocol/reference/opencollar_decode.py --test-link protocol/vectors/v2/link.json`
- `python3 -I protocol/conformance/check_cddl.py` (needs the `cddl` gem 0.12.14)
- `python3 -I scripts/check-stl-watertight.py --base origin/main`
- `python3 -I scripts/check-gate-list.py`
- `python3 -I scripts/check-workflows.py`
- `python3 -I scripts/check-welfare-defaults.py`
- `scripts/check-firmware-endian.sh`
- `python3 -I scripts/check-sliced-plates.py`
- `python3 -I scripts/check-stl-print-bed.py`

## Rules and what enforces them

| Rule | Enforced by |
| --- | --- |
| `firmware/tests/host/vectors/*.json` are byte copies of `protocol/vectors/` and every copy is loaded by a host test in `firmware/tests/host/Makefile` (`TESTS`); change the source, then copy | `scripts/check-vectors.sh` (CI: Protocol vectors) |
| A change to `protocol/vectors/` adds a `protocol/CHANGELOG.md` line naming openpasture's `OPENCOLLAR_REF` pin, and that pin moves in an openpasture PR | `scripts/check-vectors.sh origin/main` (CI, on pull requests) |
| Collar logic, host tests and protocol tools take time as an input and never read the wall clock, so fixed test dates never age out | `scripts/check-no-wall-clock.sh` (CI: Firmware host tests) |
| The Gates section above names every repo tool a CI step runs | `scripts/check-gate-list.py` (CI: Firmware host tests) |
| Welfare defaults (outside cues per crossing, escape cycles, escape window) are defined once, as `CUE_DEFAULT_*` in `firmware/src/cue.h`; every number that restates them in docs, comments, the formal model or skills matches | `scripts/check-welfare-defaults.py` (CI: Firmware host tests) |
| Firmware storage/protocol sources use the shared little-endian helpers (`proto_put_u16/u32/u64/i64`, `proto_get_*`) in `firmware/src/protocol.h` instead of local `static put*/get*` copies | `scripts/check-firmware-endian.sh` (CI: Firmware host tests) |
| Every committed sliced plate (`hardware/**/*.gcode.3mf`) embeds the same meshes as the committed STLs it names; after changing an STL, re-slice its plate or delete the plate | `scripts/check-sliced-plates.py` (CI: Hardware STLs) |
| Committed binary STLs under `hardware/` are watertight with no zero-area faces and outward normals (active print STLs, new STLs, and any STL touched in a PR) | `scripts/check-stl-watertight.py --base origin/main` (CI: Hardware STLs) |
| `.github/workflows/*.yml` are valid YAML with SHA-pinned external actions, and workflow `run:` steps plus tracked `*.sh` scripts pass `bash -n` with no `yes \| ...` under `pipefail` | `python3 -I scripts/check-workflows.py` (CI: Firmware host tests) |
| Active Rook print STLs under `hardware/rook/stl/` (excluding `alt_pods_unapproved/`) sit flat on the print bed at `z = 0` (`\|z_min\| <= 0.05 mm`, flat bed contact >= 15% of XY footprint) | `python3 -I scripts/check-stl-print-bed.py` (CI: Hardware STLs) |
