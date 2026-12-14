#!/usr/bin/env python3
"""Check that AGENTS.md names every repo tool CI runs, so the local gate list stays whole.

    python3 -I scripts/check-gate-list.py
    python3 -I scripts/check-gate-list.py --doc path/to/gate-list.md

Agents run the gates that the gate list names, not the ones in the workflow.
When a CI step is added and the list isn't updated, agents skip that gate
locally and push work that CI fails. For each `run:` line in .github/workflows/*.yml,
the first token that is a committed file or directory (a script, or the
directory `make -C` runs in) must appear in the gate list. Lines that run no
repo tool (installs, shell plumbing) are skipped.
"""

import argparse
import glob
import os
import re
import shlex
import sys

RUN = re.compile(r"^(?P<indent>\s*)(?:-\s+)?run:\s*(?P<cmd>.*)$")


def run_lines(path):
    """Yield (line number, shell line) for each command in a workflow's run: steps."""
    lines = open(path, encoding="utf-8").read().splitlines()
    i = 0
    while i < len(lines):
        m = RUN.match(lines[i])
        i += 1
        if not m:
            continue
        cmd = m.group("cmd").strip()
        if cmd and cmd[0] not in "|>":
            yield i, cmd
            continue
        block_indent = None
        while i < len(lines):
            line = lines[i]
            if line.strip():
                indent = len(line) - len(line.lstrip())
                if block_indent is None:
                    block_indent = indent
                if indent < block_indent:
                    break
                yield i + 1, line.strip()
            i += 1


def repo_tool(cmd):
    """The first token of a shell line that names a committed file or directory."""
    try:
        tokens = shlex.split(cmd, comments=True)
    except ValueError:
        tokens = cmd.split()
    for tok in tokens:
        tok = tok.rstrip("/")
        if "/" in tok and not tok.startswith(("/", "$")) and os.path.exists(tok):
            return tok
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--doc", default="AGENTS.md", help="the gate list (default AGENTS.md)")
    args = ap.parse_args()
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    doc = open(args.doc, encoding="utf-8").read()

    # The rule table below Gates also mentions scripts, but is not a runnable checklist.
    _, heading, gates = doc.partition("\n## Gates\n")
    if not heading:
        print(f"FAIL {args.doc} has no Gates section")
        return 1
    doc = gates.split("\n## ", 1)[0]

    tools = {}
    for wf in sorted(glob.glob(".github/workflows/*.yml") + glob.glob(".github/workflows/*.yaml")):
        for lineno, cmd in run_lines(wf):
            tool = repo_tool(cmd)
            if tool:
                tools.setdefault(tool, f"{wf}:{lineno}")

    missing = [(t, where) for t, where in tools.items() if t not in doc]
    for tool, where in missing:
        print(f"FAIL {where} runs `{tool}`, which {args.doc} doesn't name. "
              f"Add it to the gate list in {args.doc} with the command CI runs.")
    print(f"{len(tools)} repo tool(s) run by CI, {len(missing)} missing from {args.doc}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
