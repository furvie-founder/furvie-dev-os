#!/usr/bin/env python3
"""Code Scout index — nested, small, built by script (no model tokens). lean-delivery §6.

Levels (each a small JSON file; agents never read them whole — they use `show` / `find`):
  dev-os      .code-scout/root.json                      kit summary + every project → its index
  project     projects/<p>/.agent/index/index.json       apps → their index files
  app         projects/<p>/.agent/index/<app>.json       features and shared areas → their files,
                                                         plus `patterns` (what to copy for what)
  feature     projects/<p>/.agent/index/<app>/<f>.json   files: role, symbols, routes, hash

Usage (from dev-os/):
  python3 -I .agent/scripts/code-scout.py build [<project>]       build or update (only changed files re-read)
  python3 -I .agent/scripts/code-scout.py show                    dev-os: projects + kit
  python3 -I .agent/scripts/code-scout.py show kit                skills, agents, rules, scripts
  python3 -I .agent/scripts/code-scout.py show <p> [<app> [<feature>]]
  python3 -I .agent/scripts/code-scout.py find <p> <term>         features, files, symbols, routes
  python3 -I .agent/scripts/code-scout.py for-files <p> <path>... the feature entries holding these paths
  python3 -I .agent/scripts/code-scout.py status <p>              files changed since the last build
  python3 -I .agent/scripts/code-scout.py set-pattern <p> <app> <kind> <path> [note...]
Reads no .env file. Writes only index files.
"""
import hashlib
import json
import os
import re
import sys
from datetime import date

import yaml

INDEX_VERSION = 1  # bump when the entry format changes: every file is re-read once
DEVOS = os.getcwd()
ROOT_INDEX = os.path.join(DEVOS, ".code-scout", "root.json")
IGNORE_DIRS = {"node_modules", ".git", ".next", "dist", "build", ".turbo", "coverage", "out",
               "playwright-report", "test-results", ".vercel", ".cache", "__pycache__"}
SOURCE_EXT = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".css", ".sql", ".prisma")
ROOT_FILES = re.compile(r"^(package\.json|tsconfig.*\.json|.*\.config\.(ts|js|mjs|cjs)|nest-cli\.json|"
                        r"turbo\.json|components\.json|Dockerfile)$")
ROLES = [  # (regex on file name, role) — first match wins
    (r"\.(spec|test)\.(t|j)sx?$", "test"), (r"\.e2e-spec\.ts$", "test"),
    (r"\.controller\.ts$", "controller"), (r"\.service\.ts$", "service"),
    (r"\.module\.ts$", "module"), (r"\.entity\.ts$", "entity"),
    (r"\.(dto|schema|schemas)\.ts$", "schema"), (r"\.guard\.ts$", "guard"),
    (r"\.(decorator|decorators)\.ts$", "decorator"), (r"\.(filter|interceptor|pipe|middleware)\.ts$", "middleware"),
    (r"(^|/)\d{10,}.*\.ts$", "migration"), (r"\.seed\.ts$", "seed"),
    (r"^page\.(t|j)sx?$", "page"), (r"^layout\.(t|j)sx?$", "layout"), (r"^route\.(t|j)s$", "route-handler"),
    (r"^(loading|error|not-found|template|default)\.(t|j)sx?$", "page-state"),
    (r"\.(t|j)sx$", "component"), (r"\.css$", "style"), (r"\.sql$", "sql"),
    (r"^package\.json$", "package"), (r"(config|\.config)\.", "config"),
]
EXPORT = re.compile(r"export\s+(?:default\s+)?(?:abstract\s+)?(?:async\s+)?"
                    r"(?:class|function|const|let|interface|type|enum)\s+([A-Za-z_]\w*)")
NEST_CTRL = re.compile(r"@Controller\(\s*(?:['\"]([^'\"]*)['\"])?")
NEST_ROUTE = re.compile(r"@(Get|Post|Put|Patch|Delete)\(\s*(?:['\"]([^'\"]*)['\"])?")


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    text = json.dumps(data, indent=1, ensure_ascii=False) + "\n"
    if read(path) != text:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)


def load_json(path):
    t = read(path)
    return json.loads(t) if t else None


def projects():
    base = os.path.join(DEVOS, "projects")
    if not os.path.isdir(base):
        return []
    return sorted(p for p in os.listdir(base)
                  if os.path.exists(os.path.join(base, p, ".agent", "project.yaml")))


def project_root(p):
    return os.path.join(DEVOS, "projects", p)


def index_dir(p):
    return os.path.join(project_root(p), ".agent", "index")


def role_of(name, rel):
    for rx, role in ROLES:
        if re.search(rx, name) or (role == "migration" and re.search(rx, rel)):
            return role
    return "source"


def walk(base):
    for d, dirs, files in os.walk(base):
        dirs[:] = sorted(x for x in dirs if x not in IGNORE_DIRS and not x.startswith("."))
        for f in sorted(files):
            if f.startswith(".env"):
                continue  # never read env files, not even examples
            yield os.path.join(d, f)


def file_entry(path, rel_to_project, kind, app_dir, old):
    text = read(path) or ""
    h = hashlib.sha1(text.encode("utf-8", "replace")).hexdigest()[:10]
    if old and old.get("hash") == h:
        return old
    name = os.path.basename(path)
    e = {"path": rel_to_project, "role": role_of(name, rel_to_project), "hash": h}
    syms = sorted(set(EXPORT.findall(text)))
    if syms:
        e["symbols"] = syms
    routes = []
    if kind == "nestjs" and e["role"] == "controller":
        m = NEST_CTRL.search(text)
        prefix = (m.group(1) or "").strip("/") if m else ""
        for verb, sub in NEST_ROUTE.findall(text):
            parts = [x for x in (prefix, sub.strip("/")) if x]
            routes.append("%s /%s" % (verb.upper(), "/".join(parts)))
    if kind == "nextjs" and e["role"] in ("page", "route-handler"):
        app_rel = os.path.relpath(os.path.dirname(path), app_dir)
        segs = [s for s in app_rel.split(os.sep) if s not in (".",) and not (s.startswith("(") and s.endswith(")"))]
        routes.append("/" + "/".join(segs))
    if routes:
        e["routes"] = sorted(set(routes))
    return e


def has_route(folder):
    return any(re.match(r"^(page|route)\.(t|j)sx?$", os.path.basename(f)) for f in walk(folder))


def areas_of(app_path, kind):
    """[(area_id, folder, type)] — type: feature | shared | tests | app."""
    out = [("_app", app_path, "app")]  # files directly in the app folder (config, scripts)
    for d in sorted(os.listdir(app_path)):
        full = os.path.join(app_path, d)
        if not os.path.isdir(full) or d in IGNORE_DIRS or d.startswith("."):
            continue
        if d != "src":
            out.append((d, full, "tests" if d in ("test", "tests", "e2e", "__tests__") else "shared"))
            continue
        out.append(("_src", full, "shared"))  # files directly in src/
        for s in sorted(os.listdir(full)):
            sf = os.path.join(full, s)
            if not os.path.isdir(sf) or s in IGNORE_DIRS:
                continue
            if kind == "nextjs" and s == "app":
                out.append(("_routes-root", sf, "feature"))  # files directly in app/ = "/"
                for r in sorted(os.listdir(sf)):
                    rf = os.path.join(sf, r)
                    if not os.path.isdir(rf):
                        continue
                    if r.startswith("(") and r.endswith(")"):
                        for g in sorted(os.listdir(rf)):
                            if os.path.isdir(os.path.join(rf, g)):
                                out.append((g, os.path.join(rf, g), "feature"))
                    else:
                        out.append((r.strip("[]"), rf, "feature" if has_route(rf) else "shared"))
            elif s in ("modules", "features"):
                for m in sorted(os.listdir(sf)):
                    if os.path.isdir(os.path.join(sf, m)):
                        out.append((m, os.path.join(sf, m), "feature"))
            else:
                out.append((s, sf, "feature" if kind == "package" and s == "components" else "shared"))
    return out


def collect(app_dir, kind):
    """The app's areas and, for each, the files it owns (a file belongs to its deepest area)."""
    areas = areas_of(app_dir, kind)
    seen, files_for = set(), {aid: [] for aid, _, _ in areas}
    for aid, folder, typ in sorted(areas, key=lambda x: -len(x[1])):
        if typ == "app" or aid in ("_src", "_routes-root"):
            cands = [os.path.join(folder, f) for f in sorted(os.listdir(folder))
                     if os.path.isfile(os.path.join(folder, f))]
        else:
            cands = list(walk(folder))
        for f in cands:
            n = os.path.basename(f)
            if f in seen or (typ == "app" and not ROOT_FILES.match(n)) or \
                    (typ != "app" and not n.endswith(SOURCE_EXT) and n != "package.json"):
                continue
            seen.add(f)
            files_for[aid].append(f)
    return areas, files_for


def build_project(p):
    root = project_root(p)
    cfg = yaml.safe_load(read(os.path.join(root, ".agent", "project.yaml")) or "") or {}
    apps = cfg.get("apps") or {}
    idx = index_dir(p)
    proj = {"project": p, "code": cfg.get("code"), "built": str(date.today()),
            "how": "show <project> <app> → features; show <project> <app> <feature> → files", "apps": []}
    changed = 0
    claimed_top = set()
    for name, a in apps.items():
        path = (a or {}).get("path")
        kind = (a or {}).get("kind", "other")
        if not path or not os.path.isdir(os.path.join(root, path)):
            continue
        claimed_top.add(path.split("/")[0])
        app_dir = os.path.join(root, path)
        old_app = load_json(os.path.join(idx, "%s.json" % name)) or {}
        pkg = load_json(os.path.join(app_dir, "package.json")) if os.path.exists(os.path.join(app_dir, "package.json")) else {}
        app = {"app": name, "kind": kind, "path": path, "purpose": (a or {}).get("purpose"),
               "scripts": sorted((pkg or {}).get("scripts", {}).keys()),
               "patterns": old_app.get("patterns", {}), "areas": []}
        areas, files_for = collect(app_dir, kind)
        app_dir_for_routes = os.path.join(app_dir, "src", "app") if kind == "nextjs" else app_dir
        for aid, folder, typ in areas:
            fl = files_for[aid]
            if not fl:
                continue
            fid = re.sub(r"[^A-Za-z0-9_-]+", "-", aid)
            rel_feature = "%s/%s.json" % (name, fid)
            fpath = os.path.join(idx, name, "%s.json" % fid)
            prev = load_json(fpath) or {}
            old = {e["path"]: e for e in prev.get("files", [])} if prev.get("version") == INDEX_VERSION else {}
            entries = []
            for f in fl:
                rel = os.path.relpath(f, root)
                e = file_entry(f, rel, kind, app_dir_for_routes, old.get(rel))
                if e is not old.get(rel):
                    changed += 1
                entries.append(e)
            write_json(fpath, {"version": INDEX_VERSION, "app": name, "area": aid, "type": typ,
                               "path": os.path.relpath(folder, root), "files": entries})
            roles = {}
            for e in entries:
                roles[e["role"]] = roles.get(e["role"], 0) + 1
            routes = sorted({r for e in entries for r in e.get("routes", [])})
            entry = {"area": aid, "type": typ, "path": os.path.relpath(folder, root),
                     "index": rel_feature, "files": len(entries), "roles": roles}
            if routes:
                entry["routes"] = routes
            app["areas"].append(entry)
        # drop feature files whose area disappeared
        keep = {os.path.basename(x["index"]) for x in app["areas"]}
        fdir = os.path.join(idx, name)
        if os.path.isdir(fdir):
            for f in os.listdir(fdir):
                if f.endswith(".json") and f not in keep:
                    os.remove(os.path.join(fdir, f))
        write_json(os.path.join(idx, "%s.json" % name), app)
        proj["apps"].append({"app": name, "kind": kind, "path": path, "index": "%s.json" % name,
                             "features": sum(1 for x in app["areas"] if x["type"] == "feature"),
                             "files": sum(x["files"] for x in app["areas"])})
    top = [f for f in sorted(os.listdir(root)) if os.path.isfile(os.path.join(root, f)) and ROOT_FILES.match(f)]
    other = [d for d in sorted(os.listdir(root)) if os.path.isdir(os.path.join(root, d))
             and d not in IGNORE_DIRS and not d.startswith(".") and d not in claimed_top]
    proj["root_files"] = top
    proj["other_folders"] = other
    write_json(os.path.join(idx, "index.json"), proj)
    return proj, changed


def kit_summary():
    kit = os.path.join(DEVOS, ".agent")

    def desc(path):
        t = read(path) or ""
        m = re.match(r"^---\n(.*?)\n---", t, re.S)
        try:
            d = (yaml.safe_load(m.group(1)) or {}).get("description", "") if m else ""
        except yaml.YAMLError:
            d = ""
        d = re.sub(r"\s+", " ", str(d)).strip()
        return d if len(d) <= 140 else d[:139] + "…"
    skills = []
    sd = os.path.join(kit, "skills")
    for s in sorted(os.listdir(sd)) if os.path.isdir(sd) else []:
        f = os.path.join(sd, s, "SKILL.md")
        if os.path.exists(f):
            skills.append({"name": s, "about": desc(f)})
    agents = [{"name": f[:-3], "about": desc(os.path.join(kit, "agents", f))}
              for f in sorted(os.listdir(os.path.join(kit, "agents"))) if f.endswith(".md")]
    rules = sorted(os.path.relpath(f, kit) for f in walk(os.path.join(kit, "rules")) if f.endswith(".md"))
    scripts = sorted(f for f in os.listdir(os.path.join(kit, "scripts")) if f.endswith(".py"))
    workflows = sorted(f for f in os.listdir(os.path.join(kit, "workflows")) if f.endswith(".yaml"))
    return {"path": ".agent", "skills": skills, "agents": agents, "rules": rules,
            "scripts": scripts, "workflows": workflows}


def build(only=None):
    root = load_json(ROOT_INDEX) or {}
    plist = {x["project"]: x for x in root.get("projects", [])}
    for p in projects():
        if only and p != only:
            continue
        proj, changed = build_project(p)
        plist[p] = {"project": p, "path": "projects/%s" % p,
                    "index": "projects/%s/.agent/index/index.json" % p,
                    "apps": [a["app"] for a in proj["apps"]], "built": proj["built"]}
        print("%s: %d apps, %d files re-read" % (p, len(proj["apps"]), changed))
    for p in list(plist):
        if p not in projects():
            del plist[p]
    write_json(ROOT_INDEX, {"devos": DEVOS.split(os.sep)[-1], "built": str(date.today()),
                            "how": "show <project> → apps → features → files; show kit → kit",
                            "kit": kit_summary(), "projects": [plist[k] for k in sorted(plist)]})


def need(p):
    path = os.path.join(index_dir(p), "index.json")
    data = load_json(path)
    if not data:
        sys.exit("no index for %s — run: code-scout.py build %s" % (p, p))
    return data


def show(args):
    if not args:
        root = load_json(ROOT_INDEX)
        if not root:
            sys.exit("no dev-os index — run: code-scout.py build")
        k = root["kit"]
        print("dev-os index (built %s)" % root["built"])
        print("kit: %d skills · %d agents · %d rules · %d scripts · workflows: %s   (show kit)"
              % (len(k["skills"]), len(k["agents"]), len(k["rules"]), len(k["scripts"]), ", ".join(k["workflows"])))
        for p in root["projects"]:
            print("project %s → apps: %s   (show %s)" % (p["project"], ", ".join(p["apps"]), p["project"]))
        return
    if args[0] == "kit":
        k = (load_json(ROOT_INDEX) or {}).get("kit") or kit_summary()
        for s in k["skills"]:
            print("skill  %-24s %s" % (s["name"], s["about"]))
        for a in k["agents"]:
            print("agent  %-24s %s" % (a["name"], a["about"]))
        print("rules  " + ", ".join(k["rules"]))
        print("scripts " + ", ".join(k["scripts"]))
        return
    p = args[0]
    proj = need(p)
    if len(args) == 1:
        print("%s (built %s)" % (p, proj["built"]))
        for a in proj["apps"]:
            print("app %-12s %-8s %-18s %d features · %d files   (show %s %s)"
                  % (a["app"], a["kind"], a["path"], a["features"], a["files"], p, a["app"]))
        if proj.get("other_folders"):
            print("other folders: " + ", ".join(proj["other_folders"]))
        return
    app = load_json(os.path.join(index_dir(p), "%s.json" % args[1]))
    if not app:
        sys.exit("no app %s in %s" % (args[1], p))
    if len(args) == 2:
        print("%s/%s (%s) %s — scripts: %s" % (p, app["app"], app["kind"], app["path"], ", ".join(app["scripts"])))
        for x in app["areas"]:
            roles = ", ".join("%s %d" % kv for kv in sorted(x["roles"].items()))
            print("%-8s %-20s %-36s %s%s" % (x["type"], x["area"], x["path"], roles,
                                            ("  routes: " + " ".join(x["routes"])) if x.get("routes") else ""))
        if app.get("patterns"):
            print("patterns (copy these):")
            for kind, v in sorted(app["patterns"].items()):
                print("  %-14s %s%s" % (kind, v["path"], ("  — " + v["note"]) if v.get("note") else ""))
        else:
            print("patterns: none yet (code-scout agent fills them)")
        return
    area = next((x for x in app["areas"] if x["area"] == args[2] or os.path.basename(x["index"])[:-5] == args[2]), None)
    if not area:
        sys.exit("no feature %s in %s/%s" % (args[2], p, args[1]))
    feat = load_json(os.path.join(index_dir(p), area["index"]))
    print("%s/%s/%s (%s) %s" % (p, args[1], area["area"], area["type"], area["path"]))
    for e in feat["files"]:
        print("%-14s %s%s%s" % (e["role"], e["path"],
                                 ("  [" + ", ".join(e["symbols"]) + "]") if e.get("symbols") else "",
                                 ("  " + " ".join(e["routes"])) if e.get("routes") else ""))


def all_features(p):
    proj = need(p)
    for a in proj["apps"]:
        app = load_json(os.path.join(index_dir(p), a["index"])) or {}
        for x in app.get("areas", []):
            feat = load_json(os.path.join(index_dir(p), x["index"])) or {}
            yield a["app"], x, feat


def find(p, term):
    t = term.lower()
    hits = 0
    for app, area, feat in all_features(p):
        if t in area["area"].lower() or t in area["path"].lower():
            print("feature  %s/%s  %s" % (app, area["area"], area["path"]))
            hits += 1
        for e in feat.get("files", []):
            blob = " ".join([e["path"]] + e.get("symbols", []) + e.get("routes", [])).lower()
            if t in blob:
                print("file     %s/%s  %s (%s)%s" % (app, area["area"], e["path"], e["role"],
                                                   ("  " + " ".join(e["routes"])) if e.get("routes") else ""))
                hits += 1
    if not hits:
        print("not found in the index: %s (new, or index stale — run status)" % term)


def for_files(p, paths):
    wanted = [x.strip("/") for x in paths]
    feats = [(app, area, feat) for app, area, feat in all_features(p)]
    out = set()
    for w in wanted:
        exact = [(app, area) for app, area, feat in feats if any(e["path"] == w for e in feat.get("files", []))]
        if exact:
            out.update((app, area["area"]) for app, area in exact)
            continue
        # a new file: the deepest area whose folder holds it
        holders = [(len(area["path"]), app, area) for app, area, _ in feats
                   if area["type"] != "app" and (w + "/").startswith(area["path"] + "/")]
        if holders:
            _, app, area = max(holders, key=lambda x: x[0])
            out.add((app, area["area"]))
    for app, aid in sorted(out):
        show([p, app, aid])
        print()


def status(p):
    proj = need(p)
    root = project_root(p)
    cfg = yaml.safe_load(read(os.path.join(root, ".agent", "project.yaml")) or "") or {}
    known = {}
    for app, area, feat in all_features(p):
        for e in feat.get("files", []):
            known[e["path"]] = e["hash"]
    current = {}
    for name, a in (cfg.get("apps") or {}).items():
        path = (a or {}).get("path")
        if path and os.path.isdir(os.path.join(root, path)):
            _, files_for = collect(os.path.join(root, path), (a or {}).get("kind", "other"))
            for fl in files_for.values():
                for f in fl:
                    current[os.path.relpath(f, root)] = f
    new = [r for r in current if r not in known]
    gone = [r for r in known if r not in current]
    changed = [r for r in current if r in known and
               hashlib.sha1((read(current[r]) or "").encode("utf-8", "replace")).hexdigest()[:10] != known[r]]
    print("%s index built %s: %d changed · %d new · %d removed files%s"
          % (p, proj["built"], len(changed), len(new), len(gone),
             "" if not (changed or new or gone) else " — run: code-scout.py build %s" % p))
    for label, lst in (("changed", changed), ("new", new), ("removed", gone)):
        for r in sorted(lst)[:20]:
            print("  %-8s %s" % (label, r))


def set_pattern(p, app_name, kind, path, note):
    f = os.path.join(index_dir(p), "%s.json" % app_name)
    app = load_json(f)
    if not app:
        sys.exit("no app %s in %s" % (app_name, p))
    if not os.path.exists(os.path.join(project_root(p), path)):
        sys.exit("no such file in %s: %s" % (p, path))
    app.setdefault("patterns", {})[kind] = {"path": path, "note": note}
    write_json(f, app)
    print("pattern %s → %s" % (kind, path))


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = a[0], a[1:]
    if not os.path.isdir(os.path.join(DEVOS, ".agent")):
        sys.exit("run from dev-os/ (the folder holding .agent/ and projects/)")
    if cmd == "build":
        build(rest[0] if rest else None)
    elif cmd == "show":
        show(rest)
    elif cmd == "find" and len(rest) >= 2:
        find(rest[0], " ".join(rest[1:]))
    elif cmd == "for-files" and len(rest) >= 2:
        for_files(rest[0], rest[1:])
    elif cmd == "status" and rest:
        status(rest[0])
    elif cmd == "set-pattern" and len(rest) >= 4:
        set_pattern(rest[0], rest[1], rest[2], rest[3], " ".join(rest[4:]))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
