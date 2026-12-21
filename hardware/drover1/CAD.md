# Dimple 09D · bench assembly revision

Six distinct meshes, ten printed pieces for one collar. Repeat Body and Plate three times. Use one each of A (GNSS and solar), B (solar), C (ballast) and Cassette. The 09 dimple, openpasture wordmark, recessed side rails and B/C closed nose remain. The common body retains its blind feed for inert dry fits. This package excludes internal mounts, cable assemblies, fastening hardware, inserts, seals, panels, real ballast, belt and closure. It is a geometric study with no physical, sealing, retention or wear qualification.

## Rebuild and coordinates

The printable files are already in [stl](stl/) and [coupons](coupons/). Start with [FirstFit](coupons/FirstFit.stl), a matched pair of nose sections. If your slicer offers to split the file, keep the two pieces in their original positions and at 100% scale. Nose and Mate are the same pair offered separately. Use Web with the full Plate. Warp reproduces the first 3 mm of C. Board and Buckle check opening dimensions only. Patch and Panel are solid size gauges without plugs or leads.

For a source rebuild, run these commands from this directory in a disposable checkout on Linux with Python 3.13. The generators overwrite the print files. Keep assertions enabled.

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r cad/requirements.txt
.venv/bin/python -B cad/dimple.py
.venv/bin/python -B tools/coupons.py
.venv/bin/python -B cad/verify.py
sha256sum -c cad/files.sha256
```

The reference build used Python 3.13.18 on Linux x86-64 and matched all 15 SHA-256 digests. Different software builds or platforms may produce different triangulations. Investigate mismatches before using regenerated meshes. The last unlabelled number per part from dimple.py estimates solid mass in grams at 1.27 g/cm³. Use the actual slicer estimate for filament planning.

[cad/foundation.py](cad/foundation.py) reads two fixed upstream reference solids in cad/inputs. Never print base.stl or cap.stl. The source is partly mesh-based, so changing a single parameter will not resize all features. The wordmark in word.json preserves the DM Sans outlines without requiring a font installation. [cad/dimple.py](cad/dimple.py) adds markings and locators. The nominal checks in [cad/verify.py](cad/verify.py) cover closed shells and simplified envelopes. No board, connectors, wiring harness or powered hardware is fitted.

Use dimple.parts in Python for assembly, never overlay the bed files directly. In mm the original housing floor datum is Z0, the chamber floor Z3, the rim Z29. +Z points out from the neck. +X follows the strap toward the longer antenna end on A. +Y points across the belt toward the plate notch. Body footprint spans X −78 to +93 and Y ±46. Each of the six master STLs is independently centered by surface centroid at XY (126,126) and rests at Z0. Plate alone is rotated 180° around X.

## What changed and how to use it

1. Pair the +X arrows recessed 0.6 mm on the body foot and plate belt face at Y −32, outside the 50.8 mm web. The notch faces the remaining recess. Hold the web flat and check it is clear of the screw paths. The arrows do not enforce web alignment.
2. Roll each cap about X to read the recessed A, B or C and arrow on its underside. The previous underside marks were replaced for readability. Match that arrow to the chamber floor arrow before seating. All three labels and arrows are 0.6 mm deep. They need a physical check for first-layer spread and bridging.
3. The two short tapered pilots on the nose are at (74, ±24). Each rises 1.4 mm above the seam, starts Ø3.4 and tapers to Ø1.8 over the upper 0.8 mm. The −Y receiver is Ø4.3, the +Y receiver is a 4.3 × 5.6 slot along Y. Both are 1.9 mm deep. The slot accommodates spacing error. Minimum modeled clearance is 0.449 mm radial and 0.50 mm axial. These locate the nose and block reversal, while screws provide retention. Never draw down a rocking lid with its screws. No perimeter lip was added.
4. Before inserting the ballast, thread two 4.8 × 1.3 mm ties under the cassette rungs at X ±33. New paired 1.6 mm wide nicks on the +Y top edges mark the tie-head side. Seat 3–8 deburred 104 × 44 × 1.4 mm shims and place both heads on top toward +Y (8 × 9 × 6 mm envelope each). Nominal steel is 50.29 g per layer. Tension, trim and inspect the bends before lowering the loaded cassette straight in. Check for movement or sharp edges. The closed lid retains the cassette.

## Measured bounds and open issues

| Checked feature | Result in mm |
|---|---|
| −Y socket to seal groove / GNSS lid cut | 3.29 / 3.65 |
| +Y socket to seal groove / GNSS lid cut | 2.82 / 3.00 |
| Continuous material above either socket, vertical | ≥1.90 |
| Pilot to body patch track | 4.10 |
| GNSS proxy to cap / body | 0.70 / 0.70 |
| Plate web trials | 44.45 and 50.8 wide, 3 and 4 compressed |

All six STLs reloaded as single closed positive-volume meshes with no zero-area triangles. All cap approaches cleared from 2 mm above to seated in 0.1 mm steps. Each reversed cap conflicts with the pilots by 19.60 mm³. The gasket roof sample remained solid. Loaded cassette sweeps cleared through 30 mm at 0.5 mm steps for each stack. These are sampled nominal paths, without shrinkage, elephant foot or wear.

**GNSS.** A vertical 1.5 mm lift collides by 34.71 mm³. With lid and wires removed, keep the 35 × 35 × 7 proxy at 59°, lower it at the inboard end of the track, then slide 35 mm down the track toward +X. Reverse for removal. Both 0.5 mm sampled paths cleared. The two 1.2 mm diameter wire envelopes clear the closed housing, A cap, LTE assembly, patch and each other at rest. Connector mating, slack and lid service remain open. The housing floor pilot remains blind.

**LTE.** Keep the existing A pocket unchanged. Inspect slicer bridge direction across the 12.6 mm short span of the 12.6 × 46 mm pocket. Sag at the Z31 bond ceiling could prevent flat contact with the 12 × 45 × 1 flex and 0.35 bond layer. Verify with a flat gauge before bonding. Check sockets for droop, dry-seat all caps without screws, and check the belt and loaded cassette on a fixture first.

## Hardware interfaces

Each station uses four lid axes at (±65, ±31) and four plate axes at (±20, ±32), hence twelve of each per collar. Unchanged Ø3.4 through holes and Ø6.6 × 2 counterbores suit the modeled low-profile M3 envelope. Body pilots for inserts are Ø4 × 6 blind on both sets. Shoulder thickness is 2 at the lid and 3 at the plate. Nominal insertion equals under-head length minus 2 for the lid, or minus 3 and compressed strap thickness for the plate. Verify head clearance, actual insert fit, engagement and bottoming margin with the purchased hardware before tightening. There is no screw length or torque qualification here.
