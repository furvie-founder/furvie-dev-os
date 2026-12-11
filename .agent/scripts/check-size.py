#!/usr/bin/env python3
"""Check an iteration's SCOPE against the track limits (constitution §8.4). No model tokens.

Usage (from dev-os/):
  python3 -I .agent/scripts/check-size.py <iteration-folder> [--track lite|full]

Scope is what the iteration delivers — one outcome, its capabilities — never how long its documents
are. Document length is not measured at all. Apps (shared packages excluded), ACs and tasks
are printed as signals only.

Reads the track from state.yaml unless --track is given; checks whatever files exist so far,
so it can run after intake, spec, tech design and plan. Exit:
  0 = within scope (signals may still be noted) · 1 = a scope limit crossed · 2 = usage error
A recorded `size_exception:` in state.yaml turns exit 1 into a note (the human chose).
"""
import argparse
import os
import re
import sys

import yaml

LIMITS = {"capabilities": (2, 4)}                                  # (lite, full) — stop
SIGNALS = {"apps touched": (1, 3), "acceptance criteria": (10, 25), "tasks": (8, 15)}  # note only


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

    # text match, not a YAML parse: a hand-edited state.yaml must not break the check
    state = read(os.path.join(it, "state.yaml")) or ""
    m = re.search(r"^track:\s*(lite|full)\b", state, re.M)
    track = a.track or (m.group(1) if m else "full")
    exc = re.search(r"^size_exception:\s*(?!null\s*$)(\S.*)$", state, re.M)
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

    print("track: %s" % track)
    crossed = []
    for name, lim in LIMITS.items():
        if name in found:
            n, c = found[name], lim[col]
            print("%-20s %4d / %-3d %s" % (name, n, c, "OVER LIMIT" if n > c else "ok"))
            if n > c:
                crossed.append("%s: %d (limit %d)" % (name, n, c))
    for name, mark in SIGNALS.items():
        if name in found:
            n, c = found[name], mark[col]
            print("%-20s %4d   ~%-3d %s" % (name, n, c, "signal: above usual" if n > c else "ok"))

    if crossed and exc:
        print("\nScope over the limit, kept whole by the human: " + exc.group(1).strip())
        return 0
    if crossed:
        print("\nSCOPE LIMIT CROSSED — offer the human a split, or keep whole with a reason (§8.4):")
        for c in crossed:
            print("  - " + c)
        return 1
    print("\nwithin scope (document length is never limited)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
