# OpenCollar

Open hardware virtual-fence collar. Off-the-shelf parts, open protocol, works with any software that speaks it. Started by [openpasture](https://openpasture.dev/opencollar).

**It's a prototype.** No working collar has been built, so please don't put one on an animal.

## What we're building now

Five research collars, to track cattle inside a farm's existing fence. They only track: no sound, vibration or shock. [Read the plan](https://openpasture.dev/collar/first-deployment).

<a href="hardware/research-r1/FLEET.md"><img src="hardware/research-r1/falcon/images/collar.jpg" width="360" alt="CAD render of Falcon, a research collar with two pods on a strap"></a>

As of December 31, 2026:

- **Falcon's case is printed in ASA,** and so are Wren's pods. Three small test pieces fit. No case is assembled yet.
- **The carrier board** hasn't been ordered or tested.
- **Before one goes on a cow,** the case still needs soak, drop and freeze tests, and the strap needs a way to release if it snags.

**[The five collars](hardware/research-r1/FLEET.md)** · [Falcon's newest case](https://github.com/open-pasture/opencollar/tree/f5c047c3efe2695566ac8dfa3679a111f5d0dca4/hardware/research-r1/falcon/soft) · [Parts list with prices](https://openpasture.dev/collar/build) · [Build guide for the earlier case](hardware/pannier15/README.md)

## Help us test it

Print one corner of Falcon's case and tell us if it closes. It takes under 18 g of ASA and about an hour. [Get the files](https://github.com/open-pasture/opencollar/tree/f5c047c3efe2695566ac8dfa3679a111f5d0dca4/hardware/research-r1/falcon/soft#print), then [report how it went](https://github.com/open-pasture/opencollar/issues/new?template=alpha-build.md).

Tell us your printer, material and measurements, with a photo of the joint. There are [bigger jobs too](https://openpasture.dev/involved), like getting a collar online over cellular.

## Other experiments

**[OpenCollar alpha](hardware/alpha/README.md)** is an earlier case, a mechanical prototype with no electronics. It has an [illustrated build guide](hardware/alpha/BUILD.md).

[open-pasture/opencollar](https://github.com/open-pasture/opencollar) is the source repository. Use `main` for merged work and [open pull requests](https://github.com/open-pasture/opencollar/pulls) for proposed changes.

**[Raptor 1](hardware/raptor1/README.md)** is a bench experiment. The first question is whether a removable carrier can support repeatable GNSS recording over USB. Start with one fixture before repeating the test on five, then twenty. These are proposed batch sizes. The fixture is unbuilt and unsuitable for animal wear.

Run `python3 -I hardware/raptor1/verify.py` from the repository root to check the synthetic example and packet without hardware. See the [iteration guide](docs/iteration.md) for comparing designs and [contributing guide](CONTRIBUTING.md) for CI and review.

## Other collar designs

- **Rook** — base-station collar (LTE-M + GPS, larger battery)
- **Starling** — cheaper LoRa mesh-relay collar

## Repo map

| Path | What |
| --- | --- |
| [`docs/REPO-STRUCTURE.md`](docs/REPO-STRUCTURE.md) | Layout, old→new moves, conventions, firmware target split |
| [`docs/rook/`](docs/rook/) | Rook collar docs (flash / control / provision placeholders) |
| [`docs/starling/`](docs/starling/) | Starling collar docs (same) |
| [`docs/assembly/`](docs/assembly/) | Assembly pointers |
| [`docs/firmware/`](docs/firmware/) | Pilot firmware spec and Rook gap list |
| [`hardware/research-r1/`](hardware/research-r1/) | The five research collars: shared platform, each collar's fit, parts and wiring |
| [`hardware/pannier15/`](hardware/pannier15/) | The two-pod case the research collars started from |
| [OpenCollar alpha](hardware/alpha/) | An earlier printable case, Dimple 09D CAD, parts and fit checks |
| [Raptor 1](hardware/raptor1/) | Bench card, batch estimates, fit template, synthetic data and offline checks |
| [`hardware/common/`](hardware/common/) | Shared CAD (`dims`, strap/clamp/insert), shared STLs |
| [`hardware/rook/`](hardware/rook/) | Rook Node V1 CAD, STLs, print profiles, fit audit |
| [`hardware/starling/`](hardware/starling/) | Starling skeleton (reuses common) |
| [`hardware/carrier/`](hardware/carrier/) | Carrier PCB |
| [`firmware/`](firmware/) | Zephyr firmware (see [`firmware/ARCHITECTURE.md`](firmware/ARCHITECTURE.md) for target layout) |
| [`protocol/`](protocol/) | Wire protocol and vectors |

### Design and build docs

- `docs/BUILD-LOG.md` — dated record of every step, result, and decision
- [How to compare changes](docs/iteration.md) and [experiment template](docs/experiment-template.md)
- `docs/WELFARE-POLICY.md` — cue limits, auto shut-off, and welfare events (review thresholds before pulse)
- `docs/PROTOTYPE-V0.md` — current state of the V0 prototype
- `docs/V1-DESIGN.md` — the V1 collar design and cost estimates
- `docs/MANUFACTURING.md` — how we get to 1,000 collars, and why FCC and carrier approval matter
- `docs/BOARD-DESIGN.md` — designing the custom board on a small budget
- `docs/DESIGN-PHASE.md` — board design toolchain and workflow (KiCad + SKiDL)
- `docs/COLLAR-FIRST-PRINCIPLES.md` — the slim collar worked out from first principles
- `docs/TEST-FIXTURE.md` — how every board gets tested, explained from zero, with pictures
- `docs/CARRIER-EXPLAINED.md` — every part on the carrier board, what it does, and where it sits in the collar
- `docs/STRATEGY.md` — product strategy and licensing
- `hardware/prototype-cart.md` — parts for the first prototype
- `hardware/orders-2026-09-26.md` — what was ordered and paid
- `hardware/tools.md` — tools for building a collar
- `hardware/INVENTORY.md` — what we have on hand and its sizes (the official list)
- `hardware/bom.md` — what each design needs and what to order
- `hardware/photos/` — build photos

## Licence

OpenCollar is open so anyone can build, repair and improve their own collar.

| What | Licence | Folders |
| --- | --- | --- |
| Firmware, scripts and the protocol | [Apache-2.0](LICENSE) | `firmware/`, `protocol/`, and code anywhere else |
| Hardware and CAD (boards, enclosure, print files) | [CERN-OHL-W-2.0](LICENSES/CERN-OHL-W-2.0.txt) | `hardware/` |
| Docs, photos and renders | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) | `docs/`, `hardware/photos/`, `hardware/*/renders/` |

In plain terms:

- **Firmware and protocol:** use them for anything, including closed products. Keep the copyright notice and [NOTICE](NOTICE).
- **Hardware:** build, sell and change the boards and the enclosure. If you ship a modified version of these design files, publish your changes to them under the same licence. Your own add-ons can stay closed.
- **Docs:** reuse them with credit to openpasture.

Third-party files keep their own licences: `firmware/boards/makerdiary/` (Apache-2.0, plus Nordic's 5-clause licence where its headers say so) and `firmware/third_party/monocypher/` (CC0 or BSD-2-Clause).

The names openpasture and OpenCollar and the openpasture logo aren't covered by these licences; see [NOTICE](NOTICE). Contributing: [CONTRIBUTING.md](CONTRIBUTING.md).
