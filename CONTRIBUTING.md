# Contributing

Issues and pull requests are welcome. Start with `docs/BUILD-LOG.md` to see where the build is.

To compare a change with the baseline, follow the [iteration guide](docs/iteration.md) and record the evidence in the [experiment template](docs/experiment-template.md).

## Test and share a change

Start a branch from the latest `origin/main`. Run the [local gates](AGENTS.md#gates)
before pushing. Open a draft pull request early and push follow-up commits
to the same branch. CI checks branch pushes and pull requests separately
so reviewers can check both the branch and its proposed merge. New pushes
supersede stale runs. Each push to main keeps its own run.

After the checks pass, the [CI run](https://github.com/open-pasture/opencollar/actions/workflows/ci.yml)
offers an `iteration-<commit>` artifact for 14 days. Extract the download
and unpack `iteration.tar.gz`. Start with `docs/iteration.md` inside it.
To build the same package locally on Linux, run
`scripts/check-iteration.sh /tmp/iteration.tar.gz`. This delivers the guide,
template, example, tests and licence files. CI never flashes devices or
publishes firmware.

## Licence

By contributing, you agree that:

1. Your contribution is licensed like the files it touches: Apache-2.0 for firmware, scripts and the protocol; CERN-OHL-W-2.0 for `hardware/` (boards, CAD, print files); CC BY 4.0 for docs, photos and renders (see the README).
2. You also grant Cody Menefee (openpasture) a perpetual, worldwide, royalty-free licence to use, change and relicense your contribution, including in openpasture's own products.
3. You have the right to make the contribution.

Point 2 lets openpasture keep the project's licensing consistent and use improvements in future collars. You keep the copyright to your work.

## Share an opencollar (alpha) build

Use the [bench record](hardware/alpha/REPORT.md) to describe a fit test. Include one measured failure and the exact revision before proposing a change. Keep photos free of identifying details.

From the repository root run `python3 -I scripts/package-alpha.py opencollar-alpha-09D.zip` to build the standalone kit. Omit the output name to check the inputs only. CI produces a kit per passing run. The exporter uses an explicit file list so printer jobs and private notes stay out. For changed geometry, follow the [CAD instructions](hardware/alpha/CAD.md), inspect the regenerated parts and update the printable hashes together.
