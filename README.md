# opencollar (alpha)

Open hardware virtual-fence collar. Off-the-shelf parts, open protocol, works with any software that speaks it.

## Build with us

We've started printing the first opencollar (alpha) housing. The goal is a cattle collar you can build with a home printer and off-the-shelf parts. Today's build is an **unpowered mechanical prototype**. You can check the fit before buying a single electronic component.

[![Three Dimple 09D pods with two solar caps and a ballast cap, CAD render](hardware/alpha/images/family.jpg)](hardware/alpha/README.md)

**[Start with the two-piece fit test](hardware/alpha/README.md)** · [Illustrated build guide](hardware/alpha/BUILD.md) · [Parts list](hardware/alpha/BOM.csv) · [Report a build](https://github.com/open-pasture/opencollar/issues/new?template=alpha-build.md)

Help us find the first thing that doesn't fit. Share your printer, material, measurements and a photo of the joint. Keep tests on the bench. Animal use and field deployment are still open engineering work.

## OpenCollar 1 controller lab

[Explore the experimental PCB](hardware/controller/README.md) · [Compare 24 current-sense routes](hardware/controller/rounds/01-sense/README.md)

The next collar will be designed around this board. The alpha build above stays independent. The controller has open power issues. **Do not order or power it.**

## Other experiments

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
| [opencollar (alpha)](hardware/alpha/) | Current printable build, Dimple 09D CAD, parts and fit checks |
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
