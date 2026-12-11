#!/usr/bin/env python3
"""Check a task plan for completeness and consistency. No model tokens.

Usage (from dev-os/):
  python3 -I .agent/scripts/check-plan.py <iteration-folder>

Runs after every plan, gate or no gate. Checks:
  - every AC in the spec is proved by at least one task, and no task cites an unknown AC
  - every tech-design numbered section is cited by a task's design_refs (warning only when
    tasks have no design_refs at all — older plans)
  - every task has id, title, app, done_when, risk, model, effort
  - depends_on ids exist, no task depends on itself, no dependency cycle, waves respect deps
  - batches: only mechanical tasks share one, never across waves or apps
  - flags anything that needs the human: needs_human tasks, depends_on_iterations
Exit: 0 = clean · 1 = problems or human items · 2 = usage error
"""
import os
import re
import sys

import yaml


def read(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return f.read()


def ac_ids(proves):
    ids = []
    for p in proves or []:
        m = re.match(r"AC-(\d+)\s*(?:to|-|–)\s*AC-(\d+)$", str(p).strip())
        if m:
            ids += ["AC-%02d" % n for n in range(int(m.group(1)), int(m.group(2)) + 1)]
        else:
            ids.append(str(p).strip())
    return ids


def norm(ac):
    m = re.match(r"AC-0*(\d+)$", ac)
    return "AC-%02d" % int(m.group(1)) if m else ac


def main():
    if len(sys.argv) != 2 or not os.path.isdir(sys.argv[1]):
        print("usage: check-plan.py <iteration-folder>")
        return 2
    it = sys.argv[1].rstrip("/")
    plan_text = read(os.path.join(it, "tasks.yaml"))
    if not plan_text:
        print("no tasks.yaml")
        return 2
    try:
        plan = yaml.safe_load(plan_text) or {}
    except yaml.YAMLError as e:
        print("PROBLEM tasks.yaml is not valid YAML: %s" % str(e).splitlines()[0])
        return 1
    tasks = plan.get("tasks") or []
    problems, human, notes = [], [], []

    spec = read(os.path.join(it, "intent-specs.md")) or read(os.path.join(it, "bugfix-spec.md")) or ""
    spec_acs = {norm(a) for a in re.findall(r"^\|\s*(AC-\d+)\s*\|", spec, re.M)}
    proved = set()
    for t in tasks:
        for a in ac_ids(t.get("proves")):
            a = norm(a)
            proved.add(a)
            if spec_acs and a not in spec_acs:
                problems.append("%s proves %s, which is not in the spec" % (t.get("id"), a))
    missing = sorted(spec_acs - proved, key=lambda x: int(x[3:]))
    if missing:
        problems.append("ACs no task proves: " + ", ".join(missing))

    design = read(os.path.join(it, "tech-design.md"))
    if design:
        sections = set(re.findall(r"^## (\d+)\.", design, re.M))
        refs = set()
        any_refs = False
        for t in tasks:
            for r in t.get("design_refs") or []:
                any_refs = True
                m = re.match(r"§?\s*(\d+)", str(r))
                if m:
                    refs.add(m.group(1))
        uncited = sorted(sections - refs, key=int)
        if not any_refs:
            notes.append("no task has design_refs (older plan) — design coverage not checked")
        elif uncited:
            problems.append("tech-design sections no task cites: §" + ", §".join(uncited)
                            + " (cite them, or say in the plan why no build work is needed)")

    ids = [t.get("id") for t in tasks]
    known = set(ids)
    for i in {x for x in ids if ids.count(x) > 1}:
        problems.append("duplicate task id " + str(i))
    for t in tasks:
        tid = t.get("id", "?")
        for key in ("id", "title", "app", "done_when", "risk", "model", "effort"):
            if not t.get(key):
                problems.append("%s has no %s" % (tid, key))
        for d in t.get("depends_on") or []:
            if d == tid:
                problems.append("%s depends on itself" % tid)
            elif d not in known:
                problems.append("%s depends on unknown %s" % (tid, d))
        if t.get("needs_human"):
            human.append("%s needs the human (account, secret, purchase or decision)" % tid)

    # cycles and waves
    deps = {t.get("id"): [d for d in (t.get("depends_on") or []) if d in known] for t in tasks}
    state = {}

    def visit(n, path):
        if state.get(n) == 1:
            problems.append("dependency cycle: " + " → ".join(path + [n]))
            return
        if state.get(n) == 2:
            return
        state[n] = 1
        for d in deps.get(n, []):
            visit(d, path + [n])
        state[n] = 2

    for n in deps:
        visit(n, [])
    wave = {t.get("id"): t.get("wave") for t in tasks}
    for t in tasks:
        for d in deps.get(t.get("id"), []):
            if isinstance(wave.get(d), int) and isinstance(t.get("wave"), int) and wave[d] >= t["wave"]:
                problems.append("%s (wave %s) depends on %s (wave %s)" % (t["id"], t["wave"], d, wave[d]))

    batches = {}
    for t in tasks:
        if t.get("batch"):
            batches.setdefault(t["batch"], []).append(t)
    for b, members in batches.items():
        if len(members) > 1:
            if any(m.get("risk") != "mechanical" for m in members):
                problems.append("%s mixes non-mechanical tasks: %s" % (b, ", ".join(m["id"] for m in members)))
            if len({m.get("wave") for m in members}) > 1 or len({m.get("app") for m in members}) > 1:
                problems.append("%s spans waves or apps" % b)

    if plan.get("depends_on_iterations"):
        human.append("depends on other iterations: %s — wait or stack" % plan["depends_on_iterations"])

    print("tasks: %d · ACs in spec: %d · proved: %d" % (len(tasks), len(spec_acs), len(proved & spec_acs)))
    for p in problems:
        print("PROBLEM " + p)
    for h in human:
        print("HUMAN   " + h)
    for n in notes:
        print("NOTE    " + n)
    if problems or human:
        return 1
    print("plan is complete and consistent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
