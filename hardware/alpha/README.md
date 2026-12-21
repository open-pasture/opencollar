# opencollar (alpha) · Build along

**Dimple 09D • First mechanical prototype • December 2026**

![CAD view of the three housings on a stationary collar loop](images/collar.jpg)

We're building a collar with a home printer and parts anyone can source. These are CAD renders. The belt, electronics and closure illustrate placement. The files let you print the housings and check the joints on a bench. A working field collar still needs electronics mounts, sealed cable routes, verified power and radio performance, a safe release and supervised validation.

## Your first 37 minutes

1. Download the repository with **Code → Download ZIP** on GitHub and extract it. Open `hardware/alpha`. If you have the standalone kit, start here directly. No CAD software or electronics required.
2. Open [FirstFit.stl](coupons/FirstFit.stl) in your slicer in millimeters. Keep both pieces at 100% in their supplied orientation. Use your printer's PETG profile. Review the [print settings and inspection steps](BUILD.md) first. Our P2S estimate is 14.1 g and 37 minutes for the pair.
3. After cooling, lower the sockets onto the two pins by hand. Check for rocking and daylight. Stop if the parts bind. Inspect the bottom edge for flare and the socket roofs for loose strands. Record your result before changing the model.

![Two sacrificial pieces showing the registration pins and matching sockets](images/test.jpg)

**First experiment:** can two builders print the same joint on different machines and get a clean fit without filing it? A failed fit with a measurement is useful. [Send a build report](https://github.com/open-pasture/opencollar/issues/new?template=alpha-build.md) or use [the printable record](REPORT.md). Include the revision and your slicer settings. Remove personal information from photos.

## From two pieces to one collar

| Step | What you need | Question to answer |
| --- | --- | --- |
| 1 · Registration | FirstFit pair | Do the pins seat without force? |
| 2 · Belt | Web coupon, Plate and a strap sample | Does the aligned plate sit flat with the strap centered? |
| 3 · Shared housing | One Body, then C, B and A | Can one housing take all three caps without forcing a joint? |
| 4 · Full dry fit | Three bodies, three plates, one each A, B, C and Cassette | Can you service each station on a stationary form? |

[Follow the illustrated guide](BUILD.md) · [Check quantities before buying](BOM.csv) · [Rebuild the CAD](CAD.md)

The complete ten-piece set is an estimated **611 g of PETG and 18 h 13 min** on our setup, including supports and excluding coupons, failed attempts and hardware. Check a single housing before committing to three. The unmodified common shell has a blind pilot. No external electrode feedthrough or sealed audio path is provided.

## What we're testing

Our first job, 09D-001, began with one full housing on a P2S. We skipped ahead in print order. The fit checks still apply. The next milestone is a repeatable PETG assembly, followed by a separate ASA fit trial. opencollar (alpha) should stay reproducible with printed parts and off-the-shelf components. The planned manufacturing version uses a design with molded parts and custom boards.

We're aiming to assemble the first prototype in January 2027 and build five for a Missouri research farm by spring. The first collars will likely ship with GPS tracking, sound and vibration only. Electrical stimulation is planned for a later version and requires separate review and validation. None of these functions is included in this mechanical kit. We'll publish the opencollar (alpha) firmware when it's ready.

The repository's firmware and GNSS fixtures are separate experiments. Keep this assembly unpowered and off animals. A bench pass does not establish safe wear, waterproofing, battery life or containment.

## Files and reuse

The standalone ZIP includes the applicable licenses and NOTICE at its root. In the repository see the root NOTICE. Hardware and CAD use CERN-OHL-W-2.0, documentation and renders CC BY 4.0, and utilities Apache-2.0. Brand rights remain reserved. Slice locally for your own machine. No printer commands or pre-sliced jobs are included.
