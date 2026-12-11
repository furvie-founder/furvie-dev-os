#!/usr/bin/env python3
"""Show an iteration's size next to the usual sizes (constitution §8.4). No model tokens.

Usage (from dev-os/):
  python3 -I .agent/scripts/check-size.py <iteration-folder> [--track lite|full]

Nothing is capped. This only reports capabilities, apps (shared packages excluded), ACs and
tasks next to the usual size for the track, so the human can judge at the gate whether a split
would help. Document length is never measured. Always exits 0 (2 on a usage error).
"""
import argparse
import os
import re
import sys

import yaml

USUAL = {  # (lite, full) — reference points, never limits
    "capabilities": (2, 4),
    "apps touched": (1, 3),
    "acceptance criteria": (10, 25),
    "tasks": (8, 15),
}


def read(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return f.read()


def package_names(it):
    """Apps with `kind: package` in the project's .agent/project.yaml — shared code, not apps."""
    root = os.path.abspath(it)
    for _ in range(4):  # <root>/docs/iterations/<id>
        root = os.path.dirname(root)
        text = read(os.path.join(root, ".agent", "project.yaml"))
        if text:
            names, current = set(), None
            for line in text.splitlines():
                m = re.match(r"^  ([A-Za-z0-9_-]+):\s*$", line)
                if m:
                    current = m.group(1)
                elif current and re.match(r"^\s+kind:\s*package\b", line):
                    names.add(current)
            return names
    return set()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("iteration")
    ap.add_argument("--track", choices=["lite", "full"])
    a = ap.parse_args()
    it = a.iteration.rstrip("/")
    if not os.path.isdir(it):
        print("no such folder: " + it)
        return 2

    # text match, not a YAML parse: a hand-edited state.yaml must not break the report
    state = read(os.path.join(it, "state.yaml")) or ""
    m = re.search(r"^track:\s*(lite|full)\b", state, re.M)
    track = a.track or (m.group(1) if m else "full")
    decided = re.search(r"^size_decision:\s*(?!null\s*$)(\S.*)$", state, re.M)
    col = 0 if track == "lite" else 1
    found = {}

    caps_doc = read(os.path.join(it, "capabilities.md"))
    it_doc = read(os.path.join(it, "iteration.md"))
    if caps_doc:
        found["capabilities"] = len(set(re.findall(r"^#+\s*(C-\d{3})", caps_doc, re.M)))
    elif it_doc:
        found["capabilities"] = len(set(re.findall(r"\bC-\d{3}\b", it_doc)))

    spec = read(os.path.join(it, "intent-specs.md")) or read(os.path.join(it, "bugfix-spec.md"))
    if spec:
        found["acceptance criteria"] = len(set(re.findall(r"^\|\s*(AC-\d+)\s*\|", spec, re.M)))

    plan = read(os.path.join(it, "tasks.yaml"))
    if plan:
        try:
            tasks = (yaml.safe_load(plan) or {}).get("tasks") or []
        except yaml.YAMLError:
            tasks = [{"app": x} for x in re.findall(r"^\s+app:\s*(\S+)", plan, re.M)]
        found["tasks"] = len(tasks) or len(re.findall(r"^\s*- id: T-", plan, re.M))
        packages = package_names(it)
        apps = {str(t.get("app")) for t in tasks
                if t.get("app") and str(t.get("app")).lower() not in ("none", "all", "root", "-")
                and str(t.get("app")) not in packages}
        if apps:
            found["apps touched"] = len(apps)

    above = []
    print("track: %s   (usual sizes are reference points, not limits)" % track)
    for name, usual in USUAL.items():
        if name in found:
            n, u = found[name], usual[col]
            print("%-20s %4d   usual ~%-3d %s" % (name, n, u, "above usual" if n > u else ""))
            if n > u:
                above.append(name)
    if decided:
        print("\nsize decided by the human: " + decided.group(1).strip())
    elif above:
        print("\nabove usual: %s — normal for a medium iteration; keep whole is the default. "
              "Offer a split only if it holds clearly separate usable outcomes, each worth an "
              "iteration on its own (constitution §8.4)." % ", ".join(above))
    else:
        print("\nusual size")
    return 0


if __name__ == "__main__":
    sys.exit(main())
