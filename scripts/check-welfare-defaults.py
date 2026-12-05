#!/usr/bin/env python3
"""Check that every restated welfare default matches the one cue.c applies.

    python3 -I scripts/check-welfare-defaults.py

The welfare caps (outside cues per crossing, escape cycles before shut-off,
the escape window) are defined once, as CUE_DEFAULT_* in firmware/src/cue.h.
Docs, comments, the formal model and skills restate them for readers. This
check finds each restatement by its phrasing and fails when its number
differs from cue.h. Change log entries (protocol/CHANGELOG.md,
docs/BUILD-LOG.md) are history and are not checked.

When you change a default, change it in cue.h and fix every line this check
names. When you restate a default in new prose, use a phrasing below or the
field name followed by "default N", so the check covers it.
"""

import glob
import os
import re
import sys

HEADER = "firmware/src/cue.h"
SOURCES = [HEADER, "firmware/src/cue.c"]  # before the move to cue.h, cue.c held them
FILES = ["AGENTS.md", "README.md", "docs/**/*.md", "protocol/**/*.md", ".claude/**/*.md",
         "firmware/**/*.c", "firmware/**/*.h", "firmware/**/*.md", "firmware/formal/*.tla",
         "firmware/formal/*.ts", "hardware/**/*.md"]
HISTORY = {"protocol/CHANGELOG.md", "docs/BUILD-LOG.md"}

# Defaults: C outside cues per crossing, L escape cycles, W escape window in hours.
DEFINES = {
    "C": r"#define\s+\w*DEFAULT_MAX_OUTSIDE_CUES\s+(\d+)",
    "L": r"#define\s+\w*DEFAULT_ESCAPE_CYCLE_LIMIT\s+(\d+)",
    "W": r"#define\s+\w*DEFAULT_ESCAPE_WINDOW_MS\s+\(\s*(\d+)u\s*\*\s*60u\s*\*\s*60u\s*\*\s*1000u\s*\)",
}

B = r"\**"  # optional markdown bold around a number
PHRASES = [
    (r"`?max_outside_cues`?[^`\n]{0,40}?default " + B + r"(\d+)", "C"),
    (r"`?escape_cycle_limit`?[^`\n]{0,40}?default " + B + r"(\d+)", "L"),
    (r"`?escape_cycle_window_ms`?[^`\n]{0,40}?default " + B + r"(\d+) ?h", "W"),
    (r"\.max_outside_cues = (\d+)", "C"),
    (r"\.escape_cycle_limit = (\d+)", "L"),
    (r"\.escape_cycle_window_ms = (\d+)u \* 60u", "W"),
    (r"\| " + B + r"(\d+)" + B + r" \| `max_outside_cues` \|", "C"),
    (r"\| " + B + r"(\d+)" + B + r" \| `escape_cycle_limit` \|", "L"),
    (r"\| " + B + r"(\d+) hours?" + B + r" \| `escape_cycle_window_ms` \|", "W"),
    (r"\((\d+) / (\d+) / (\d+) h\)", "CLW"),
    (r"(\d+) outside cues, (\d+) cycles / (\d+) h", "CLW"),
    (r"(\d+) cues, (\d+) cycles / (\d+) h", "CLW"),
    (r"up to " + B + r"(\d+) cues", "C"),
    (r"count-capped \(default (\d+)\)", "C"),
    (r"(\d+)" + B + r" (?:outside(?:/pulse)? )?cues per (?:boundary )?crossing", "C"),
    (r"(\d+)" + B + r" (?:escape(?:→return)? )?cycles (?:with)?in a (?:fixed |rolling )?" + B + r"(\d+) h", "LW"),
    (r"(\d+)" + B + r" (?:escape(?:→return)? )?cycles (?:per|in|/) (\d+) h", "LW"),
    (r"escape→return \(default (\d+) / (\d+) h\)", "LW"),
]


def main():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    header = "".join(open(p, encoding="utf-8").read() for p in SOURCES)
    want = {}
    for key, pattern in DEFINES.items():
        m = re.search(pattern, header)
        if not m:
            print(f"FAIL {HEADER}: no `{pattern}`; the welfare defaults must be defined there.")
            return 1
        want[key] = int(m.group(1))
    names = {"C": "outside cues per crossing", "L": "escape cycles before shut-off",
             "W": "escape window (hours)"}

    paths = sorted({p for g in FILES for p in glob.glob(g, recursive=True)} - HISTORY)
    checked = failures = 0
    for path in paths:
        text = open(path, encoding="utf-8", errors="replace").read()
        for pattern, keys in PHRASES:
            if pattern.startswith(r"\.") and not path.startswith("firmware/src/"):
                continue  # tests set their own caps on purpose; the device config must not
            for m in re.finditer(pattern, text):
                line = text.count("\n", 0, m.start()) + 1
                for key, got in zip(keys, m.groups()):
                    checked += 1
                    if int(got) != want[key]:
                        failures += 1
                        print(f"FAIL {path}:{line}: says {got} {names[key]} in "
                              f"\"{m.group(0)}\", but {HEADER} defines {want[key]}. "
                              f"Change this line to {want[key]}, or change the default in {HEADER}.")
    print(f"welfare defaults {want['C']} / {want['L']} / {want['W']} h: "
          f"{checked} restatement(s) in {len(paths)} file(s), {failures} wrong")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
