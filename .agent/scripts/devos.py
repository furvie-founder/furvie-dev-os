#!/usr/bin/env python3
"""Dev OS command helper: the git and check steps every iteration repeats, in one call each.
No model tokens. Run from anywhere: python3 -I .agent/scripts/devos.py <command> ...

  where  <id>                         project, project root, iteration folder, branch, base
  status [<id>|<project>]             branch, clean/dirty, ahead/behind, last commits
  start  <id>                         new work branch from an up-to-date base (state.yaml > git),
                                      commit the iteration folder, push the branch
  commit-task <id> <T-xx> "<title>" [--fix] [paths...]
                                      one task commit (T-01: <title>, iteration id in the body)
                                      with the given paths (none → every change outside
                                      docs/iterations/) plus tasks.yaml; push; write the hash
                                      into the task's `commit` field
  commit-docs <id> "<what>"           commit the iteration folder, roadmap.md, decisions.md and
                                      .agent/index/ as docs(<id>): <what>; push
  check  <id>                         check-size + check-plan on the iteration folder
  brief  <id> <T-xx|B-xx>             make-brief for the task or batch
  pr     <id>                         push, open the pull request into git.base (title and body
                                      from state.yaml rows), record its url in state.yaml

<id> is the version id (e.g. FID-0.1.0-owner-login); the project is found from it.

Never does, by design (these always need the human, constitution §11.4): merge, push to
main/master, force-push, delete a branch, amend, rebase. It never stages or reads .env files.
Exit: 0 ok · 1 refused or failed (reason printed) · 2 usage error.
"""
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

DEVOS = Path(__file__).resolve().parents[2]
KIT = DEVOS / ".agent"
PROJECTS = DEVOS / "projects"
PROTECTED = {"main", "master"}


def die(msg, code=1):
    print(f"REFUSED: {msg}" if code == 1 else msg)
    sys.exit(code)


def run(cmd, cwd=None, check=True):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if check and r.returncode != 0:
        die(f"{' '.join(cmd)} failed:\n{(r.stderr or r.stdout).strip()}")
    return r.stdout.strip()


def git(root, *args, check=True):
    return run(["git", "-C", str(root), *args], check=check)


# ---------- lookups ----------

def find_iteration(vid):
    hits = sorted(PROJECTS.glob(f"*/docs/iterations/{vid}"))
    if not hits:
        die(f"no iteration folder named {vid} under projects/*/docs/iterations/")
    if len(hits) > 1:
        die(f"{vid} exists in more than one project: {', '.join(str(h) for h in hits)}")
    folder = hits[0]
    return folder.parents[2], folder


def state_value(folder, key, section=None):
    """Read one scalar from state.yaml by regex (state files may not be strict YAML)."""
    p = folder / "state.yaml"
    if not p.exists():
        return None
    text = p.read_text(encoding="utf-8")
    if section:
        m = re.search(rf"^{section}:\s*\n((?:[ \t]+.*\n?|\s*\n)*)", text, re.M)
        text = m.group(1) if m else ""
        pat = rf"^[ \t]+{key}:[ \t]*(.*?)[ \t]*(?:#.*)?$"
    else:
        pat = rf"^{key}:[ \t]*(.*?)[ \t]*(?:#.*)?$"
    m = re.search(pat, text, re.M)
    if not m:
        return None
    v = m.group(1).strip().strip("'\"")
    return None if v in ("", "null", "~") else v


def state_rows(folder):
    p = folder / "state.yaml"
    m = re.search(r"^rows:\s*\[(.*?)\]", p.read_text(encoding="utf-8"), re.M) if p.exists() else None
    return [r.strip().strip("'\"") for r in m.group(1).split(",") if r.strip()] if m else []


def set_state_value(folder, section, key, value):
    p = folder / "state.yaml"
    text = p.read_text(encoding="utf-8")
    m = re.search(rf"^{section}:\s*\n", text, re.M)
    if not m:
        return False
    rest = text[m.end():]
    km = re.search(rf"^([ \t]+){key}:[^\n]*", rest, re.M)
    if not km or re.search(r"^\S", rest[:km.start()], re.M):
        return False
    new = f"{km.group(1)}{key}: {value}"
    p.write_text(text[:m.end()] + rest[:km.start()] + new + rest[km.end():], encoding="utf-8")
    return True


def branch_of(folder):
    b = state_value(folder, "branch", "git")
    if not b or "<" in b:
        wf = state_value(folder, "workflow") or "feature"
        b = f"{wf}/{folder.name}"
    return b


def base_of(folder):
    b = state_value(folder, "base", "git")
    return b if b and "<" not in b else "main"


def has_remote(root):
    return bool(git(root, "remote", check=False))


def is_env_file(path):
    name = Path(path).name
    return name == ".env" or (name.startswith(".env.") and not name.endswith(".example"))


def push(root, branch):
    if branch in PROTECTED:
        die(f"will not push {branch}; pushing main always needs the human")
    if not has_remote(root):
        print("push: no remote, skipped")
        return
    for attempt in range(4):
        r = subprocess.run(["git", "-C", str(root), "push", "-u", "origin", branch],
                           capture_output=True, text=True)
        if r.returncode == 0:
            print(f"pushed {branch}")
            return
        err = (r.stderr or "").strip()
        if "rejected" in err or "non-fast-forward" in err:
            die(f"push of {branch} was rejected (never force-pushed):\n{err}")
        time.sleep(2 ** (attempt + 1))
    die(f"push of {branch} failed after 4 tries:\n{err}")


def on_work_branch(root, folder):
    want = branch_of(folder)
    cur = git(root, "rev-parse", "--abbrev-ref", "HEAD")
    if cur in PROTECTED:
        die(f"on {cur}; never commit to main directly (expected {want})")
    if cur != want:
        die(f"on branch {cur}, but {folder.name} works on {want}")
    return cur


def commit(root, message):
    staged = git(root, "diff", "--cached", "--name-only").splitlines()
    bad = [p for p in staged if is_env_file(p)]
    if bad:
        git(root, "reset", "-q", "--", *bad)
        die(f"env files were staged and have been unstaged, nothing committed: {', '.join(bad)}")
    if not staged:
        return None
    msg_args = []
    for part in message.split("\n\n"):
        msg_args += ["-m", part]
    git(root, "commit", "-q", *msg_args)
    return git(root, "rev-parse", "--short", "HEAD")


def add_paths(root, paths):
    paths = [p for p in paths if not is_env_file(p)]
    existing = [p for p in paths if (root / p).exists() or git(root, "ls-files", "--", p, check=False)]
    if existing:
        git(root, "add", "-A", "--", *existing)


# ---------- commands ----------

def cmd_where(vid):
    root, folder = find_iteration(vid)
    print(f"project:   {root.name}")
    print(f"root:      {root}")
    print(f"iteration: {folder}")
    print(f"branch:    {branch_of(folder)}")
    print(f"base:      {base_of(folder)}")
    print(f"rows:      {', '.join(state_rows(folder)) or vid}")
    print(f"stage:     {state_value(folder, 'stage') or '?'} ({state_value(folder, 'status') or '?'})")


def cmd_status(arg=None):
    if arg and (PROJECTS / arg).is_dir():
        roots = [PROJECTS / arg]
    elif arg:
        roots = [find_iteration(arg)[0]]
    else:
        roots = sorted(p for p in PROJECTS.iterdir() if (p / ".git").exists())
    for root in roots:
        cur = git(root, "rev-parse", "--abbrev-ref", "HEAD", check=False) or "(no commits)"
        dirty = git(root, "status", "--porcelain", check=False).splitlines()
        line = f"{root.name}: {cur} · {'clean' if not dirty else f'{len(dirty)} changed'}"
        up = git(root, "rev-list", "--left-right", "--count", "@{u}...HEAD", check=False)
        if up and "\t" in up:
            behind, ahead = up.split("\t")
            line += f" · ahead {ahead}, behind {behind}"
        elif cur != "(no commits)":
            line += " · not pushed"
        print(line)
        for l in git(root, "log", "--oneline", "-3", check=False).splitlines():
            print(f"  {l}")


def cmd_start(vid):
    root, folder = find_iteration(vid)
    branch, base = branch_of(folder), base_of(folder)
    if branch in PROTECTED:
        die("the work branch cannot be main")
    if not git(root, "rev-parse", "--verify", "-q", "main", check=False):
        die("the project repo has no commits or no main branch; ask the human to approve an "
            "initial commit on main first (constitution §11)")
    if git(root, "rev-parse", "--verify", "-q", branch, check=False):
        die(f"branch {branch} already exists; use /run resume, or ask the human")
    rel = folder.relative_to(root).as_posix()
    dirty = [l for l in git(root, "status", "--porcelain", "-uall").splitlines()
             if not l[3:].strip('"').startswith(rel)]
    if dirty:
        die("working tree is not clean (outside the new iteration folder); ask the human:\n  "
            + "\n  ".join(dirty[:10]))
    if has_remote(root):
        git(root, "fetch", "-q", "origin", base, check=False)
    start_point = base
    if has_remote(root) and git(root, "rev-parse", "--verify", "-q", f"origin/{base}", check=False):
        start_point = f"origin/{base}"   # up to date with the remote; local main is not touched
    elif not git(root, "rev-parse", "--verify", "-q", base, check=False):
        die(f"base branch {base} does not exist")
    git(root, "checkout", "-q", "--no-track", "-b", branch, start_point)
    add_paths(root, [rel])
    h = commit(root, f"docs({vid}): start\n\nIteration {vid} on {branch} from {base}.")
    print(f"branch {branch} from {base}" + (f" · commit {h}" if h else ""))
    push(root, branch)


def set_task_commit(folder, tid, h):
    p = folder / "tasks.yaml"
    if not p.exists():
        return False
    text = p.read_text(encoding="utf-8")
    m = re.search(rf"^(\s*)- id:\s*{re.escape(tid)}\s*$", text, re.M)
    if not m:
        return False
    nxt = re.search(r"^\s*- id:", text[m.end():], re.M)
    end = m.end() + (nxt.start() if nxt else len(text) - m.end())
    block = text[m.end():end]
    block2, n = re.subn(r"^(\s+commit:)[^\n#]*", rf"\g<1> {h}   ", block, count=1, flags=re.M)
    if not n:
        return False
    block2 = re.sub(r"^(\s+commit: \S+)\s+$", r"\1", block2, flags=re.M)
    p.write_text(text[:m.end()] + block2 + text[end:], encoding="utf-8")
    return True


def cmd_commit_task(vid, tid, title, rest):
    fix = "--fix" in rest
    paths = [p for p in rest if p != "--fix"]
    if not re.fullmatch(r"T-\d+", tid):
        die(f"task id must look like T-01, got {tid}", 2)
    root, folder = find_iteration(vid)
    branch = on_work_branch(root, folder)
    rel = folder.relative_to(root).as_posix()
    if paths:
        add_paths(root, paths)
    else:
        changed = git(root, "status", "--porcelain", "-uall").splitlines()
        add_paths(root, [l[3:].strip('"').split(" -> ")[-1] for l in changed
                         if not l[3:].strip('"').startswith("docs/iterations/")])
    add_paths(root, [f"{rel}/tasks.yaml"])
    subject = f"{tid}: fix review findings" if fix else f"{tid}: {title}"
    h = commit(root, f"{subject}\n\n{vid}")
    if not h:
        die("nothing to commit for this task")
    print(f"commit {h} {subject}")
    push(root, branch)
    if set_task_commit(folder, tid, h):
        print(f"tasks.yaml: {tid} commit = {h} (goes in with the next docs commit)")
    else:
        print(f"WARN: could not write the commit hash into {tid} in tasks.yaml")


def cmd_commit_docs(vid, what):
    root, folder = find_iteration(vid)
    branch = on_work_branch(root, folder)
    rel = folder.relative_to(root).as_posix()
    add_paths(root, [rel, "docs/product/roadmap.md", ".agent/decisions.md", ".agent/index",
                     "docs/architecture"])
    h = commit(root, f"docs({vid}): {what}")
    if not h:
        print("nothing to commit")
        return
    print(f"commit {h} docs({vid}): {what}")
    push(root, branch)


def cmd_check(vid):
    _, folder = find_iteration(vid)
    worst = 0
    for script in ("check-size.py", "check-plan.py"):
        if script == "check-plan.py" and not (folder / "tasks.yaml").exists():
            print("check-plan: no tasks.yaml yet, skipped")
            continue
        r = subprocess.run([sys.executable, "-I", str(KIT / "scripts" / script), str(folder)],
                           capture_output=True, text=True)
        print(f"--- {script}\n{(r.stdout + r.stderr).strip()}")
        worst = max(worst, r.returncode)
    sys.exit(worst)


def cmd_brief(vid, ident):
    _, folder = find_iteration(vid)
    r = subprocess.run([sys.executable, "-I", str(KIT / "scripts" / "make-brief.py"), str(folder), ident,
                        "--kit", str(KIT)], cwd=DEVOS)
    sys.exit(r.returncode)


def cmd_pr(vid):
    root, folder = find_iteration(vid)
    branch = on_work_branch(root, folder)
    base = base_of(folder)
    if not shutil.which("gh"):
        die("gh is not installed; push done by hand and open the pull request in the browser")
    push(root, branch)
    existing = run(["gh", "pr", "view", branch, "--json", "url", "-q", ".url"], cwd=root, check=False)
    if existing.startswith("http"):
        url = existing
        print(f"pull request already open: {url}")
    else:
        title = state_value(folder, "title") or vid
        rows = state_rows(folder) or [vid]
        deferred = folder / "deferred.md"
        n_def = 0
        if deferred.exists():
            rows_ = [l for l in deferred.read_text(encoding="utf-8").splitlines() if l.startswith("|")]
            n_def = max(0, len(rows_) - 2)
        rel = folder.relative_to(root).as_posix()
        body = (f"**Iteration:** {vid}\n\n**Roadmap rows:** {', '.join(rows)}\n\n"
                f"Verification: `{rel}/verification.md` · Spec and plan: `{rel}/`\n\n"
                f"Deferred for later: {n_def}\n")
        url = run(["gh", "pr", "create", "--base", base, "--head", branch,
                   "--title", f"{vid}: {title}", "--body", body], cwd=root)
        print(f"pull request: {url}")
    if set_state_value(folder, "git", "pr", url):
        print("state.yaml: git.pr recorded")


def main(argv):
    if not argv or argv[0] in ("-h", "--help", "help"):
        die(__doc__, 2)
    cmd, args = argv[0], argv[1:]
    table = {
        "where": (cmd_where, 1, 1), "status": (cmd_status, 0, 1), "start": (cmd_start, 1, 1),
        "commit-docs": (cmd_commit_docs, 2, 2), "check": (cmd_check, 1, 1),
        "brief": (cmd_brief, 2, 2), "pr": (cmd_pr, 1, 1),
    }
    if cmd == "commit-task":
        if len(args) < 3:
            die("usage: devos.py commit-task <id> <T-xx> \"<title>\" [--fix] [paths...]", 2)
        return cmd_commit_task(args[0], args[1], args[2], args[3:])
    if cmd not in table:
        die(f"unknown command {cmd}\n\n{__doc__}", 2)
    fn, lo, hi = table[cmd]
    if not lo <= len(args) <= hi:
        die(f"wrong arguments for {cmd}\n\n{__doc__}", 2)
    fn(*args)


if __name__ == "__main__":
    main(sys.argv[1:])
