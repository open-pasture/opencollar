# Agents

Project skills live in `.claude/skills/`. Read `.claude/skills/cody-mode/SKILL.md` before any work; it lists this repo's gates.

## Rules and what enforces them

| Rule | Enforced by |
| --- | --- |
| `firmware/tests/host/vectors/*.json` are byte copies of `protocol/vectors/` and every copy is loaded by a host test in `firmware/tests/host/Makefile` (`TESTS`); change the source, then copy | `scripts/check-vectors.sh` (CI: Protocol vectors) |
| A change to `protocol/vectors/` adds a `protocol/CHANGELOG.md` line naming openpasture's `OPENCOLLAR_REF` pin, and that pin moves in an openpasture PR | `scripts/check-vectors.sh origin/main` (CI, on pull requests) |
| Collar logic, host tests and protocol tools take time as an input and never read the wall clock, so fixed test dates never age out | `scripts/check-no-wall-clock.sh` (CI: Firmware host tests) |
| Firmware storage/protocol sources use the shared little-endian helpers (`proto_put_u16/u32/u64/i64`, `proto_get_*`) in `firmware/src/protocol.h` instead of local `static put*/get*` copies | `scripts/check-firmware-endian.sh` (CI: Firmware host tests) |
| Committed binary STLs under `hardware/` are watertight with no zero-area faces and outward normals (active print STLs, new STLs, and any STL touched in a PR) | `scripts/check-stl-watertight.py --base origin/main` (CI: Hardware STLs) |
