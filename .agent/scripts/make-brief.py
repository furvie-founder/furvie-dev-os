#!/usr/bin/env python3
"""Write a small build/review brief for one task or one batch, so builder and qa
read a few KB instead of the whole tasks.yaml, spec and tech design.

Usage (from dev-os/):
  python3 -I .agent/scripts/make-brief.py <iteration-folder> <T-05 | B-02> [--kit .agent]

Writes <iteration-folder>/briefs/<id>.md and prints its path and size.

The brief holds, for each task in it:
  - the task entry from tasks.yaml, as is
  - the rows of every AC it `proves` (intent-specs.md, or bugfix-spec.md)
  - section 12 "Hand-off to agents" of each intent spec those ACs belong to
  - the tech-design.md sections and detail files named in its `design_refs`
    (e.g. "2.1", "5", "details/env.md", "details/env.md#api"),
    or, with no design_refs, the Traceability rows that name its ACs
plus, once: the project's lessons (decisions.md), the Code Scout index slice for the tasks'
files and their apps' patterns, and the
constitution and lean-delivery sections a builder/reviewer needs.
"""
import argparse
import subprocess
import os
import re
import sys

import yaml

BUILD_SECTIONS = ("2", "5", "6", "7", "9", "11")
LEAN_SECTIONS = ("7", "8", "9")  # lean-delivery: build and qa, short reports + minimal code, never cut


def read(path):
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as f:
        return f.read()


def sections(text, level):
    """Split markdown into [(heading_line, body)] at the given heading level."""
    pat = re.compile(r"^(#{%d}) (.*)$" % level, re.M)
    marks = list(pat.finditer(text))
    out = []
    for i, m in enumerate(marks):
        end = len(text)
        # a section ends at the next heading of the same or a higher level
        nxt = re.compile(r"^#{1,%d} " % level, re.M).search(text, m.end())
        if nxt:
            end = nxt.start()
        out.append((m.group(0), text[m.start():end].rstrip() + "\n"))
    return out


def ac_ids(proves):
    ids = []
    for p in proves or []:
        m = re.match(r"AC-(\d+)\s*(?:to|-|–)\s*AC-(\d+)$", str(p).strip())
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            ids += ["AC-%02d" % n for n in range(a, b + 1)]
        else:
            ids.append(str(p).strip())
    return ids


def ac_rows(spec, ids):
    rows = []
    for line in spec.splitlines():
        for i in ids:
            if re.match(r"^\|\s*%s\s*\|" % re.escape(i), line) or re.match(
                r"^\s*[-*]\s*\**%s\b" % re.escape(i), line
            ):
                rows.append(line)
    return rows


def handoffs(spec, ids):
    out = []
    for head, body in sections(spec, 2):
        if not head.startswith("## IS-"):
            continue
        if not any(re.search(r"\|\s*%s\s*\|" % re.escape(i), body) for i in ids):
            continue
        for h3, b3 in sections(body, 3):
            if "Hand-off" in h3:
                out.append("%s\n\n%s" % (head, b3))
    return out


ALWAYS = ("Decisions taken by the human", "Changes after approval", "Known risks")


def standing_parts(text, name):
    """Sections that bind every task: the human's decisions, later changes, accepted risks."""
    out = []
    for head, body in sections(text, 2):
        if any(a in head for a in ALWAYS):
            lines = [l for l in body.splitlines()[1:] if l.strip()]
            if lines and not all(l.strip().lower().strip("_*().") in ("none", "none yet", "-")
                                 for l in lines):
                out.append("#%s (%s)\n%s" % (head, name, body[len(head):]))
    return out


def refs_in_text(task):
    """§2.1-style references in the task's notes and done_when (older plans had no design_refs)."""
    blob = " ".join(str(x) for x in (task.get("notes") or [])) + " " + str(task.get("done_when", ""))
    return sorted(set(re.findall(r"§\s*(\d+(?:\.\d+)?)", blob)))


def detail_part(it, ref, warnings, task_id):
    """A cited detail file (details/env.md), or one heading of it (details/env.md#api)."""
    path, _, anchor = str(ref).partition("#")
    text = read(os.path.join(it, path))
    if not text:
        warnings.append("%s: detail file not found: %s" % (task_id, path))
        return None
    if anchor:
        for level in (2, 3):
            for head, body in sections(text, level):
                if anchor.lower() in head.lower():
                    return "#### %s — %s\n\n%s" % (path, head.lstrip("# "), body)
        warnings.append("%s: heading '%s' not found in %s — whole file used" % (task_id, anchor, path))
    return "#### %s\n\n%s" % (path, text)


def design_parts(design, refs, ids, task_id=None):
    refs = [r for r in (refs or []) if not str(r).startswith("details/")]
    if not design:
        return []
    out = []
    if refs:
        for ref in refs:
            ref = str(ref).lstrip("§").strip().rstrip(".")
            for level in (2, 3):
                for head, body in sections(design, level):
                    # "## 5. Title" or "### 5.1 Title" — the number must match exactly
                    if re.match(r"^#{2,3} %s\.?\s" % re.escape(ref), head + " "):
                        out.append(body)
        # drop a subsection already inside a whole section that was picked
        return [b for b in out if not any(b is not o and b in o for o in out)]
    # no refs: every numbered section that names this task, then the traceability rows
    if task_id:
        for level in (2, 3):
            for head, body in sections(design, level):
                if re.match(r"^#{2,3} \d", head) and re.search(r"\b%s\b" % re.escape(task_id), body):
                    out.append(body)
        out = [b for b in out if not any(b is not o and b in o for o in out)]
    for head, body in sections(design, 2):
        if "Traceability" in head:
            rows = [l for l in body.splitlines() if any(i in l for i in ids)]
            if rows:
                out.append(head + "\n\n" + "\n".join(rows) + "\n")
    return out


def constitution_parts(kit):
    text = read(os.path.join(kit, "rules", "constitution.md"))
    keep = [b for h, b in sections(text, 2)
            if re.match(r"^## (%s)\." % "|".join(BUILD_SECTIONS), h)]
    return keep


def lean_parts(kit):
    text = read(os.path.join(kit, "rules", "lean-delivery.md"))
    return [b for h, b in sections(text, 2)
            if re.match(r"^## (%s)\." % "|".join(LEAN_SECTIONS), h)]


def lessons(it):
    """Lessons from the project's .agent/decisions.md (lean-delivery §5)."""
    root = os.path.abspath(it)
    for _ in range(4):  # <root>/docs/iterations/<id>
        root = os.path.dirname(root)
        text = read(os.path.join(root, ".agent", "decisions.md"))
        if text:
            for head, body in sections(text, 2):
                if "Lessons" in head:
                    lines = [l for l in body.splitlines()[1:]
                             if l.strip() and not l.strip().startswith("<!--")]
                    return "\n".join(lines) + "\n" if lines else ""
            return ""
    return ""


def index_slice(it, tasks, warnings):
    """The Code Scout index entries for the tasks' files, plus each app's patterns (lean-delivery §6)."""
    parts = os.path.abspath(it).split(os.sep)
    if "projects" not in parts:
        return ""
    project = parts[parts.index("projects") + 1]
    devos = os.sep.join(parts[:parts.index("projects")])
    script = os.path.join(devos, ".agent", "scripts", "code-scout.py")
    if not os.path.exists(os.path.join(devos, "projects", project, ".agent", "index", "index.json")):
        warnings.append("no Code Scout index for %s — run code-scout.py build %s (lean-delivery §6)" % (project, project))
        return ""
    files = sorted({f for t in tasks for f in (t.get("files") or [])})
    apps = sorted({t.get("app") for t in tasks if t.get("app")})

    def run(*args):
        r = subprocess.run([sys.executable, "-I", script] + list(args), cwd=devos,
                           capture_output=True, text=True)
        return r.stdout.strip()
    out = []
    if files:
        out.append(run("for-files", project, *files))
    for a in apps:
        pat = [l for l in run("show", project, a).splitlines()
               if l.startswith("patterns") or l.startswith("  ")]
        if pat:
            out.append("%s — %s" % (a, "\n".join(pat)))
    return "\n\n".join(x for x in out if x) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("iteration")
    ap.add_argument("id", help="task id (T-05) or batch id (B-02)")
    ap.add_argument("--kit", default=".agent")
    a = ap.parse_args()

    it = a.iteration.rstrip("/")
    with open(os.path.join(it, "tasks.yaml"), encoding="utf-8") as f:
        plan = yaml.safe_load(f)
    tasks = plan.get("tasks", [])
    if a.id.startswith("B-"):
        chosen = [t for t in tasks if t.get("batch") == a.id]
    else:
        chosen = [t for t in tasks if t.get("id") == a.id]
    if not chosen:
        sys.exit("no task or batch %s in %s/tasks.yaml" % (a.id, it))

    spec = read(os.path.join(it, "intent-specs.md")) or read(os.path.join(it, "bugfix-spec.md"))
    design = read(os.path.join(it, "tech-design.md"))

    parts = ["# Brief %s — %s\n" % (a.id, os.path.basename(it)),
             "Generated from tasks.yaml, the spec and the tech design. Read this instead of "
             "those files; open them only for a section this brief does not hold, and only that "
             "section.\n"]
    standing = standing_parts(spec, "spec") + standing_parts(design, "tech design")
    if standing:
        parts.append("\n---\n\n## Binding for every task — the human's decisions, changes, accepted risks\n\n"
                     + "\n".join(standing))
    seen_handoff = set()
    seen_design = set()
    warnings = []
    for t in chosen:
        ids = ac_ids(t.get("proves"))
        parts.append("\n---\n\n## Task %s — %s\n" % (t["id"], t.get("title", "")))
        parts.append("```yaml\n" + yaml.safe_dump(t, sort_keys=False, allow_unicode=True,
                                                   width=100) + "```\n")
        rows = ac_rows(spec, ids)
        missing = [i for i in ids if not any(re.search(r"\b%s\b" % re.escape(i), r) for r in rows)]
        if missing:
            warnings.append("%s: AC not found in the spec: %s" % (t["id"], ", ".join(missing)))
            parts.append("**Not found in the spec — open the spec for these:** %s\n" % ", ".join(missing))
        if rows:
            parts.append("### Acceptance criteria it proves\n\n" + "\n".join(rows) + "\n")
        for h in handoffs(spec, ids):
            key = h.splitlines()[0]
            if key in seen_handoff:
                parts.append("### %s — hand-off: see above\n" % key.lstrip("# "))
                continue
            seen_handoff.add(key)
            parts.append("### From the spec\n\n" + h)
        refs = t.get("design_refs") or refs_in_text(t)
        if design and not t.get("design_refs"):
            warnings.append("%s: no design_refs — used %s" % (
                t["id"], ("§ refs in notes " + ", ".join(refs)) if refs else "sections naming the task + traceability rows"))
        dp = []
        for p in design_parts(design, refs, ids, t["id"]):
            key = p.splitlines()[0]
            if key in seen_design and not key.startswith("## Traceability"):
                dp.append("%s — see above\n" % key)
            else:
                seen_design.add(key)
                dp.append(p)
        if dp:
            parts.append("### From the tech design\n\n" + "\n".join(dp))
        details = []
        for r in t.get("design_refs") or []:
            if not str(r).startswith("details/"):
                continue
            if r in seen_design:
                details.append("#### %s — see above\n" % r)
                continue
            seen_design.add(r)
            d = detail_part(it, r, warnings, t["id"])
            if d:
                details.append(d)
        if details:
            parts.append("### Detail files\n\n" + "\n".join(details))
    les = lessons(it)
    if les:
        parts.append("\n---\n\n## Lessons — how the human decides (decisions.md)\n\n" + les)
    idx = index_slice(it, chosen, warnings)
    cmap = read(os.path.join(it, "briefs", "code-map.md"))  # an extra code-scout answer, if any
    if idx.strip() or cmap:
        parts.append("\n---\n\n## Code map (Code Scout index) — go straight to these files, copy these patterns\n\n"
                     + idx + (("\n" + cmap) if cmap else ""))
    parts.append("\n---\n\n## Constitution (build sections)\n\n" + "\n".join(constitution_parts(a.kit)))
    lp = lean_parts(a.kit)
    if lp:
        parts.append("\n---\n\n## Lean delivery (build sections)\n\n" + "\n".join(lp))

    out_dir = os.path.join(it, "briefs")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "%s.md" % a.id)
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))
    print("%s %d bytes" % (out, os.path.getsize(out)))
    for w in warnings:
        print("WARNING " + w)


if __name__ == "__main__":
    main()
