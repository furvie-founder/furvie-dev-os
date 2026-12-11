#!/usr/bin/env python3
"""Check an iteration against the size caps (constitution §8.4). Costs no model tokens.

Usage (from dev-os/):
  python3 -I .agent/scripts/check-size.py <iteration-folder> [--track lite|full]

Reads the track from state.yaml unless --track is given. Checks whatever files exist so far,
so it can run after intake, spec, tech design and plan. Prints one line per measure and exits:
  0 = within caps · 1 = over a cap (stop, offer a split) · 2 = usage error
Detail files (details/*.md) are never counted.
"""
import argparse
import os
import re
import sys

import yaml

CAPS = {  # measure: (lite, full)
    "capabilities": (2, 4),
    "acceptance criteria": (10, 25),
    "intent-specs.md lines": (150, 400),
    "tech-design.md lines": (120, 350),
    "tasks": (8, 15),
}
# a single task's done_when / notes, in lines of ~100 characters
TASK_TEXT = {"done_when": (2, 3), "notes": (5, 5)}


def read(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return f.read()


def lines(text):
    return len([l for l in text.splitlines() if l.strip()])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("iteration")
    ap.add_argument("--track", choices=["lite", "full"])
    a = ap.parse_args()
    it = a.iteration.rstrip("/")
    if not os.path.isdir(it):
        print("no such folder: " + it)
        return 2

    # text match, not a YAML parse: a hand-edited state.yaml must not break the check
    m = re.search(r"^track:\s*(lite|full)\b", read(os.path.join(it, "state.yaml")) or "", re.M)
    track = a.track or (m.group(1) if m else "full")
    col = 0 if track == "lite" else 1
    found = {}

    it_doc = read(os.path.join(it, "iteration.md"))
    caps_doc = read(os.path.join(it, "capabilities.md"))
    if caps_doc:
        found["capabilities"] = len(set(re.findall(r"^#+\s*(C-\d{3})", caps_doc, re.M)))
    elif it_doc:
        found["capabilities"] = len(set(re.findall(r"\bC-\d{3}\b", it_doc)))

    spec = read(os.path.join(it, "intent-specs.md")) or read(os.path.join(it, "bugfix-spec.md"))
    if spec:
        found["acceptance criteria"] = len(set(re.findall(r"^\|\s*(AC-\d+)\s*\|", spec, re.M)))
        if os.path.exists(os.path.join(it, "intent-specs.md")):
            found["intent-specs.md lines"] = lines(spec)

    design = read(os.path.join(it, "tech-design.md"))
    if design:
        found["tech-design.md lines"] = lines(design)

    over = []
    plan = read(os.path.join(it, "tasks.yaml"))
    if plan:
        tasks = (yaml.safe_load(plan) or {}).get("tasks") or []
        found["tasks"] = len(tasks)
        for t in tasks:
            for key, cap in TASK_TEXT.items():
                v = t.get(key)
                if not v:
                    continue
                text = "\n".join(map(str, v)) if isinstance(v, list) else str(v)
                n = sum(max(1, -(-len(l) // 100)) for l in text.splitlines() if l.strip())
                if n > cap[col]:
                    over.append("%s %s: %d lines (cap %d)" % (t.get("id"), key, n, cap[col]))

    print("track: %s" % track)
    for measure, cap in CAPS.items():
        if measure not in found:
            continue
        n, c = found[measure], cap[col]
        flag = "OVER" if n > c else "ok"
        if n > c:
            over.append("%s: %d (cap %d)" % (measure, n, c))
        print("%-24s %4d / %-4d %s" % (measure, n, c, flag))
    if over:
        print("\nOVER THE CAP — stop and offer the human a split (constitution §8.4):")
        for o in over:
            print("  - " + o)
        return 1
    print("\nwithin caps")
    return 0


if __name__ == "__main__":
    sys.exit(main())
