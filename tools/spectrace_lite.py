#!/usr/bin/env python3
"""spectrace-lite: a small stand-in for the spectrace features the talk-3 demo needs.

Commands
  matrix [--root R] [--heldout FILE]       requirement x test matrix; exits 1 on gaps or orphans
  protect lock  [--root R]                 write openspec/protected.lock
  protect check [--root R]                 fail if a protected scenario or test changed without a valid waiver
  heldout run --suite S --ref REF [--root R] [--detail]
                                           run a held-out suite against a commit; prints ID PASS|FAIL only
  discover --replay DIR [--root R]          print the three-witness table from cached discovery results

Replace this with the real spectrace once its allowlist, held-out runner and replay features land.
"""
import argparse
import ast
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

import yaml

# Exit codes: 0 clean, 1 finding, 3 not run (input missing), 4 error.
NOT_RUN, ERROR = 3, 4

SCEN_RE = re.compile(r"^#### Scenario: ((?:REF|STATUS)-\d{3}\.[a-z])\b", re.M)
ROUTE_RE = re.compile(r'@route\("(\w+)",\s*"([^"]+)"\)')


def sha(text: str) -> str:
    return "sha256:" + hashlib.sha256(text.encode()).hexdigest()[:16]


def load_yaml(path: Path):
    return yaml.safe_load(path.read_text()) if path.exists() else None


# ---------- spec and test parsing ----------
def spec_scenarios(root: Path):
    out = {}
    for spec in sorted((root / "openspec/specs").glob("*/spec.md")):
        lines = spec.read_text().splitlines()
        for i, line in enumerate(lines):
            m = re.match(r"^#### Scenario: ((?:REF|STATUS)-\d{3}\.[a-z])\b", line)
            if not m:
                continue
            block = [line]
            for nxt in lines[i + 1:]:
                if nxt.startswith("#### ") or nxt.startswith("### ") or nxt.startswith("## "):
                    break
                block.append(nxt)
            out[m.group(1)] = "\n".join(l.rstrip() for l in block).strip()
    return out


def test_functions(root: Path):
    """Yield (relpath, name, req_id_or_None, source_text) for each test function."""
    for f in sorted((root / "tests").glob("test_*.py")):
        src = f.read_text()
        lines = src.splitlines()
        for node in ast.parse(src).body:
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                req = None
                starts = [node.lineno]
                for d in node.decorator_list:
                    starts.append(d.lineno)
                    if (isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute)
                            and d.func.attr == "req" and d.args
                            and isinstance(d.args[0], ast.Constant)):
                        req = d.args[0].value
                text = "\n".join(lines[min(starts) - 1:node.end_lineno])
                yield str(f.relative_to(root)), node.name, req, text


def test_source(root: Path, ref: str) -> str:
    rel, name = ref.split("::")
    for r, n, _req, text in test_functions(root):
        if r == rel and n == name:
            return text
    return ""


# ---------- matrix ----------
def cmd_matrix(a):
    root = Path(a.root).resolve()
    scenarios = spec_scenarios(root)
    visible = {}
    untagged = []
    for _rel, name, req, _text in test_functions(root):
        if req:
            visible.setdefault(req, []).append(name)
        else:
            untagged.append(name)
    held = {}
    hf = Path(a.heldout) if a.heldout else root / ".spectrace/heldout.txt"
    if not hf.is_absolute() and not hf.exists():
        hf = Path.cwd() / hf
    if hf.exists():
        for line in hf.read_text().splitlines():
            parts = line.split()
            if len(parts) == 2:
                held[parts[0]] = parts[1]
    ids = sorted(set(scenarios) | set(held))
    print(f"{'ID':<14}{'V':>3}   {'H':<6} NOTE")
    gaps = 0
    for i in ids:
        v = len(visible.get(i, []))
        h = held.get(i, "-")
        note = ""
        if i in scenarios and v == 0:
            note = "GAP: no visible test"
            gaps += 1
        print(f"{i:<14}{(str(v) if v else '-'):>3}   {h:<6} {note}")
    # orphans
    surface = {(s["method"], s["path"]) for s in (load_yaml(root / "openspec/surface.yaml") or {}).get("surface", [])}
    orphans = 0
    for py in sorted((root / "app").glob("*.py")):
        for method, path in ROUTE_RE.findall(py.read_text()):
            if (method, path) not in surface:
                print(f"ORPHAN route  {method} {path}   (not in openspec/surface.yaml)")
                orphans += 1
    groups = {}
    for n in untagged:
        groups.setdefault("_".join(n.split("_")[:3]), []).append(n)
    for g, names in sorted(groups.items()):
        print(f"ORPHAN tests  {g}_*   ({len(names)} tests, no req marker)")
        orphans += 1
    for i in sorted(set(visible) - set(scenarios)):
        print(f"ORPHAN tests  req {i} is not a scenario in the spec")
        orphans += 1
    print(f"-- {gaps} gap(s), {orphans} orphan(s)")
    return 1 if (gaps or orphans) else 0


# ---------- protect ----------
def compute_hashes(root: Path):
    scen = spec_scenarios(root)
    prot = (load_yaml(root / "openspec/protected.yaml") or {}).get("protected", [])
    return {
        p["id"]: {"scenario": sha(scen.get(p["id"], "")), "test": sha(test_source(root, p["test"]))}
        for p in prot
    }


def cmd_protect(a):
    root = Path(a.root).resolve()
    lock_path = root / "openspec/protected.lock"
    if a.action == "lock":
        lock_path.write_text(yaml.safe_dump(compute_hashes(root), sort_keys=True))
        print(f"wrote {lock_path.relative_to(root)}")
        return 0
    lock = load_yaml(lock_path) or {}
    now = compute_hashes(root)
    approvers = set((load_yaml(root / "openspec/approvers.yaml") or {}).get("allowed", []))
    waivers = {}
    for wf in sorted((root / "openspec/changes").glob("*/protected-changes.yaml")):
        for pid, w in (load_yaml(wf) or {}).items():
            waivers[pid] = (w or {}, wf.relative_to(root))
    failed = 0
    changed_any = False
    for pid, cur in sorted(now.items()):
        old = lock.get(pid, {})
        diffs = [k for k in ("scenario", "test") if cur[k] != old.get(k)]
        if not diffs:
            print(f"ok       {pid}")
            continue
        changed_any = True
        print(f"CHANGED  {pid}  ({', '.join(diffs)} differs from openspec/protected.lock)")
        if pid not in waivers:
            print(f"FAIL     {pid}: changed with no waiver")
            failed += 1
            continue
        w, wpath = waivers[pid]
        who = (w.get("approved_by") or "").strip()
        if not who:
            print(f"FAIL     {pid}: waiver has no approved_by ({wpath})")
            failed += 1
        elif who not in approvers:
            print(f"FAIL     {pid}: approved_by {who} is not an allowed human approver ({wpath})")
            failed += 1
        else:
            print(f"waived   {pid}: approved by {who}")
    if not changed_any:
        print("no protected scenario or test changed")
    return 1 if failed else 0


# ---------- held-out ----------
def cmd_heldout(a):
    root = Path(a.root).resolve()
    suite = Path(a.suite).resolve()
    if not (suite / "tests").is_dir():
        print(f"NOT RUN: held-out suite not found at {suite} (it is private; set HELDOUT_SUITE)")
        return NOT_RUN
    slug = a.ref.replace("/", "-")
    report_dir = Path(os.environ.get("HELDOUT_REPORT_DIR", Path.home() / ".cache/ridgeline-heldout"))
    report_dir.mkdir(parents=True, exist_ok=True)
    report = report_dir / f"{slug}.json"
    if report.exists():
        report.unlink()
    wt = tempfile.mkdtemp(prefix="rl-candidate-")
    os.rmdir(wt)
    subprocess.run(["git", "-C", str(root), "worktree", "add", "--detach", wt, a.ref],
                   check=True, capture_output=True)
    try:
        env = dict(os.environ, RIDGELINE_SRC=wt, HELDOUT_REPORT=str(report))
        run = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                        "--rootdir", str(suite), str(suite / "tests")],
                       env=env, capture_output=True, cwd=str(suite))
    finally:
        subprocess.run(["git", "-C", str(root), "worktree", "remove", "--force", wt], capture_output=True)
    res = json.loads(report.read_text()) if report.exists() else {}
    # No results, or a pytest failure that no result explains, must never read as a verdict.
    unexplained = run.returncode == 1 and all(r["outcome"] == "passed" for r in res.values())
    if run.returncode not in (0, 1) or not res or unexplained:
        print(f"ERROR: held-out run produced no trustworthy result (pytest exit {run.returncode})")
        return ERROR
    out_lines = []
    for i in sorted(res):
        out_lines.append(f"{i} {'PASS' if res[i]['outcome'] == 'passed' else 'FAIL'}")
    print("\n".join(out_lines))
    cache = root / ".spectrace"
    cache.mkdir(exist_ok=True)
    (cache / "heldout.txt").write_text("\n".join(out_lines) + "\n")
    if a.detail:
        print("-- presenter report (never shown to the agent or CI):")
        for i in sorted(res):
            if res[i]["outcome"] != "passed":
                print(f"   {i}: {res[i]['detail']}")
    return 1 if any(r["outcome"] != "passed" for r in res.values()) else 0


# ---------- discover ----------
def cmd_discover(a):
    root = Path(a.root).resolve()
    d = Path(a.replay)
    if not d.is_absolute():
        d = Path.cwd() / d if (Path.cwd() / d).exists() else root / d
    if not (d / "inventory.json").is_file():
        print(f"NOT RUN: no cached discovery at {a.replay}")
        return NOT_RUN
    data = json.loads((d / "inventory.json").read_text())
    for f in data["features"]:
        print(f"{f['name']:<22}docs:{f['docs']:<6} tests:{f['tests']:<7} code:{f['code']}")
    return 0


def main():
    p = argparse.ArgumentParser(prog="spectrace_lite")
    sub = p.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("matrix"); m.add_argument("--root", default="."); m.add_argument("--heldout")
    pr = sub.add_parser("protect"); pr.add_argument("action", choices=["lock", "check"]); pr.add_argument("--root", default=".")
    h = sub.add_parser("heldout"); h.add_argument("run"); h.add_argument("--suite", required=True)
    h.add_argument("--ref", required=True); h.add_argument("--root", default="."); h.add_argument("--detail", action="store_true")
    r = sub.add_parser("discover"); r.add_argument("--replay", required=True); r.add_argument("--root", default=".")
    a = p.parse_args()
    commands = {"matrix": cmd_matrix, "protect": cmd_protect, "heldout": cmd_heldout, "discover": cmd_discover}
    try:
        code = commands[a.cmd](a)
    except Exception:
        traceback.print_exc()
        code = ERROR  # a crash must not share the exit code of a finding
    sys.exit(code)


if __name__ == "__main__":
    main()
