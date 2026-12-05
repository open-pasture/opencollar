#!/usr/bin/env python3
"""Validate GitHub Actions workflows and repo shell scripts.

    python3 -I scripts/check-workflows.py
    python3 -I scripts/check-workflows.py --ref <git-ref>

Checks every .github/workflows/*.yml (and .yaml) and tracked *.sh script:
1. Valid YAML (catches unindented heredocs or indentation errors that make
   GitHub drop the workflow with a zero-job failure).
2. External `uses:` actions pinned to a full 40-hex commit SHA.
3. `bash -n` syntax check on bash/sh workflow `run:` steps and repo `*.sh`.
4. No unguarded `yes | ...` pipelines while `pipefail` is enabled (which exit
   141 SIGPIPE once the downstream command closes stdin).

Python standard library only; parses YAML via system `ruby -ryaml -rjson`.
"""

import argparse
import json
import os
import re
import subprocess
import sys

SHA_PIN_RE = re.compile(r"@[0-9a-f]{40}$")
GHA_EXPR_RE = re.compile(r"\$\{\{.*?\}\}", re.DOTALL)
SET_PIPEFAIL_ON_RE = re.compile(r"(?:^|[;&|]\s*)set\s+-[a-zA-Z]*o\s+pipefail\b")
SET_PIPEFAIL_OFF_RE = re.compile(r"(?:^|[;&|]\s*)set\s+\+[a-zA-Z]*o\s+pipefail\b")
YES_PIPE_RE = re.compile(r"(?:^|[;&(]\s*)yes(?:\s+[^|;&]*)?\|")

RUBY_YAML_TO_JSON = (
    "require 'yaml'; require 'json'; "
    "puts JSON.generate(YAML.safe_load(STDIN.read, aliases: true))"
)


def repo_root():
    return subprocess.check_output(
        ["git", "rev-parse", "--show-toplevel"], text=True
    ).strip()


def list_files(root, ref):
    if ref:
        out = subprocess.check_output(
            ["git", "-C", root, "ls-tree", "-r", "--name-only", ref], text=True
        )
        all_files = out.splitlines()
    else:
        out = subprocess.check_output(
            ["git", "-C", root, "ls-files"], text=True
        )
        all_files = out.splitlines()
        # Include untracked workflow/shell files in the working tree if present.
        extra = subprocess.check_output(
            ["git", "-C", root, "ls-files", "--others", "--exclude-standard"], text=True
        )
        all_files = sorted(set(all_files) | set(extra.splitlines()))

    workflows = sorted(
        f for f in all_files
        if f.startswith(".github/workflows/") and f.endswith((".yml", ".yaml"))
    )
    scripts = sorted(f for f in all_files if f.endswith(".sh"))
    return workflows, scripts


def read_text(root, ref, rel):
    if ref:
        return subprocess.check_output(
            ["git", "-C", root, "show", f"{ref}:{rel}"], text=True
        )
    with open(os.path.join(root, rel), encoding="utf-8") as f:
        return f.read()


def parse_yaml(content):
    p = subprocess.run(
        ["ruby", "-e", RUBY_YAML_TO_JSON],
        input=content,
        capture_output=True,
        text=True,
    )
    if p.returncode != 0:
        err = p.stderr.strip().splitlines()[0] if p.stderr.strip() else "invalid YAML"
        return None, err
    return json.loads(p.stdout), None


def check_bash_syntax(script_text, neutralize_gha=False):
    text = GHA_EXPR_RE.sub("__GHA_EXPR__", script_text) if neutralize_gha else script_text
    p = subprocess.run(
        ["bash", "-n"],
        input=text,
        capture_output=True,
        text=True,
    )
    if p.returncode != 0:
        return p.stderr.strip()
    return None


def find_yes_under_pipefail(script_text, pipefail_default):
    pipefail = pipefail_default
    hits = []
    for lineno, raw in enumerate(script_text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if SET_PIPEFAIL_OFF_RE.search(line):
            pipefail = False
        elif SET_PIPEFAIL_ON_RE.search(line):
            pipefail = True
        if pipefail and YES_PIPE_RE.search(line):
            hits.append((lineno, line))
    return hits


def is_bash_shell(shell_spec):
    if not shell_spec:
        return True
    first = str(shell_spec).strip().split()[0]
    return first in ("bash", "sh")


def check_workflow(rel, content):
    errors = []
    doc, err = parse_yaml(content)
    if err is not None:
        errors.append(
            f"::error file={rel}::{rel} is not valid YAML ({err}). "
            "Fix indentation (including heredoc bodies inside `run: |`, or use `printf`) and re-run: "
            "python3 -I scripts/check-workflows.py"
        )
        return errors

    if not isinstance(doc, dict):
        errors.append(f"::error file={rel}::{rel} top-level YAML document must be a mapping.")
        return errors

    default_shell = None
    defaults = doc.get("defaults")
    if isinstance(defaults, dict) and isinstance(defaults.get("run"), dict):
        default_shell = defaults["run"].get("shell")

    jobs = doc.get("jobs") or {}
    if not isinstance(jobs, dict):
        errors.append(f"::error file={rel}::{rel} `jobs` must be a mapping.")
        return errors

    for job_id, job in jobs.items():
        if not isinstance(job, dict):
            continue
        job_shell = default_shell
        jdef = job.get("defaults")
        if isinstance(jdef, dict) and isinstance(jdef.get("run"), dict) and jdef["run"].get("shell"):
            job_shell = jdef["run"]["shell"]

        if isinstance(job.get("uses"), str):
            uses = job["uses"].strip()
            if not uses.startswith(("./", "docker://")) and not SHA_PIN_RE.search(uses):
                errors.append(
                    f"::error file={rel}::job `{job_id}` uses unpinned action `{uses}`. "
                    "Pin external actions to a 40-character commit SHA (`owner/repo@<sha> # vX.Y.Z`)."
                )

        steps = job.get("steps") or []
        if not isinstance(steps, list):
            continue
        for idx, step in enumerate(steps, 1):
            if not isinstance(step, dict):
                continue
            step_label = step.get("name") or f"step #{idx}"
            if isinstance(step.get("uses"), str):
                uses = step["uses"].strip()
                if not uses.startswith(("./", "docker://")) and not SHA_PIN_RE.search(uses):
                    errors.append(
                        f"::error file={rel}::job `{job_id}` ({step_label}) uses unpinned action `{uses}`. "
                        "Pin external actions to a 40-character commit SHA (`owner/repo@<sha> # vX.Y.Z`)."
                    )
            run_cmd = step.get("run")
            if isinstance(run_cmd, str):
                shell = step.get("shell") or job_shell
                if is_bash_shell(shell):
                    syn_err = check_bash_syntax(run_cmd, neutralize_gha=True)
                    if syn_err:
                        errors.append(
                            f"::error file={rel}::job `{job_id}` ({step_label}) failed `bash -n`: {syn_err}"
                        )
                    # GitHub Actions default bash runs `bash -eo pipefail`; explicit `sh` does not.
                    pipefail_default = (not shell) or str(shell).strip().split()[0] == "bash"
                    for lineno, line in find_yes_under_pipefail(run_cmd, pipefail_default):
                        errors.append(
                            f"::error file={rel}::job `{job_id}` ({step_label}) runs `{line}` (step line {lineno}) "
                            "with pipefail active, which fails with exit 141 (SIGPIPE) when the downstream command "
                            "closes stdin. Wrap with `set +o pipefail` and check `${PIPESTATUS[1]}`, or feed bounded "
                            "input with `printf`."
                        )
    return errors


def check_shell_script(rel, content):
    errors = []
    syn_err = check_bash_syntax(content, neutralize_gha=False)
    if syn_err:
        errors.append(
            f"::error file={rel}::{rel} failed `bash -n`: {syn_err}"
        )
    for lineno, line in find_yes_under_pipefail(content, pipefail_default=False):
        errors.append(
            f"::error file={rel}::{rel}:{lineno} runs `{line}` with pipefail active (SIGPIPE exit 141 risk). "
            "Wrap with `set +o pipefail` and check `${PIPESTATUS[1]}`, or feed bounded input with `printf`."
        )
    return errors


def main(argv):
    parser = argparse.ArgumentParser(description="Validate GitHub Actions workflows and shell scripts.")
    parser.add_argument("--ref", help="Git commit/ref to check instead of the working tree.")
    args = parser.parse_args(argv)

    root = repo_root()
    workflows, scripts = list_files(root, args.ref)
    errors = []
    for rel in workflows:
        errors.extend(check_workflow(rel, read_text(root, args.ref, rel)))
    for rel in scripts:
        errors.extend(check_shell_script(rel, read_text(root, args.ref, rel)))

    for e in errors:
        print(e)
    print(
        f"Workflow/shell check: {len(workflows)} workflow(s), {len(scripts)} shell script(s), "
        f"{len(errors)} error(s)"
    )
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
