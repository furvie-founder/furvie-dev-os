#!/usr/bin/env python3
"""Pre-flight check before an iteration starts: Node, package manager, Docker, gh, free ports.

Usage: python3 -I preflight.py <project-root>
Prints one line per check: OK, WARN or FAIL. Exit code 1 only if a line is FAIL.
Never reads .env files and never prints environment values. Changes nothing.
"""
import json
import re
import shutil
import socket
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
lines = []


def add(level, text):
    lines.append((level, text))


def run(cmd, timeout=20):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout, cwd=root)
        return r.returncode, (r.stdout or "").strip()
    except Exception:
        return 1, ""


def with_nvm(cmd):
    """Run cmd the way an agent does: after `nvm use` when nvm exists."""
    nvm = Path.home() / ".nvm" / "nvm.sh"
    if nvm.exists():
        return run(f"bash -c 'source {nvm} >/dev/null 2>&1; nvm use >/dev/null 2>&1; {cmd}'")
    return run(cmd)


# 1. Node and package manager
nvmrc = root / ".nvmrc"
rc, ver = with_nvm("node -v")
if rc != 0 or not ver:
    add("FAIL", "node not found (install Node, or nvm and then `nvm use`)")
else:
    if nvmrc.exists():
        want = re.sub(r"^v", "", nvmrc.read_text().strip()).split(".")[0]
        have = ver.lstrip("v").split(".")[0]
        if want == have:
            add("OK", f"node {ver} matches .nvmrc ({want})")
        else:
            add("FAIL", f"node {ver} but .nvmrc wants {want}: run `nvm install {want}` then `nvm use`")
    else:
        add("OK", f"node {ver} (no .nvmrc)")
if (root / "pnpm-lock.yaml").exists():
    rc, pv = with_nvm("pnpm -v")
    add("OK" if rc == 0 else "FAIL", f"pnpm {pv}" if rc == 0 else "pnpm not found (needed: pnpm-lock.yaml exists)")

# 2. Docker, only if the project has a compose file
compose = [p for p in root.glob("*.y*ml") if re.match(r"(docker-)?compose.*\.ya?ml$", p.name)]
containers = ""
if compose:
    rc, _ = run("docker info", timeout=30)
    if rc == 0:
        add("OK", f"docker is running ({compose[0].name} found)")
        containers = run("docker ps --format '{{.Names}}|{{.Ports}}'")[1]
    else:
        add("WARN", f"docker is not running, but {compose[0].name} needs it: start Docker")

# 3. gh, only if the remote is GitHub
rc, remote = run("git remote get-url origin")
if rc == 0 and "github.com" in remote:
    gh = shutil.which("gh") or str(Path.home() / ".local/bin/gh")
    if not Path(gh).exists():
        add("WARN", "gh is not installed: needed to open the pull request at close")
    elif run(f"'{gh}' auth status")[0] != 0:
        add("WARN", "gh is not logged in: run `gh auth login` (needed for the pull request at close)")
    else:
        add("OK", "gh is installed and logged in")

# 4. Ports: app ports from package.json config.port, host ports from compose files
ports = {}
for pkg in list(root.glob("apps/*/package.json")) + [root / "package.json"]:
    try:
        port = json.loads(pkg.read_text()).get("config", {}).get("port")
    except Exception:
        port = None
    if port and str(port).isdigit():
        ports[int(port)] = f"{pkg.parent.name} dev"
for c in compose:
    text = c.read_text()
    for m in re.finditer(r"""["']?(?:[\d.]+:)?(?:\$\{\w+:-(\d+)\}|(\d+)):\d+["']?""", text):
        p = int(m.group(1) or m.group(2))
        if p >= 1024:
            ports.setdefault(p, c.name)
for p in sorted(ports):
    with socket.socket() as s:
        s.settimeout(0.5)
        busy = s.connect_ex(("127.0.0.1", p)) == 0
    if not busy:
        add("OK", f"port {p} is free ({ports[p]})")
        continue
    owner = ""
    for row in containers.splitlines():
        name, _, mapped = row.partition("|")
        if re.search(rf":{p}->", mapped):
            owner = f" by container {name}"
    if not owner:
        m = re.search(r'users:\(\("([^"]+)",pid=(\d+)', run(f"ss -ltnpH 'sport = :{p}'")[1])
        if m:
            owner = f" by {m.group(1)} (pid {m.group(2)})"
    add("WARN", f"port {p} is in use{owner} ({ports[p]} wants it): stop it or pick another port")

order = {"FAIL": 0, "WARN": 1, "OK": 2}
for level, text in sorted(lines, key=lambda x: order[x[0]]):
    print(f"{level:4} {text}")
fails = sum(1 for l, _ in lines if l == "FAIL")
warns = sum(1 for l, _ in lines if l == "WARN")
print(f"preflight: {fails} fail, {warns} warn")
sys.exit(1 if fails else 0)
