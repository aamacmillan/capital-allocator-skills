#!/usr/bin/env python3
"""Copy skills from this repository into a flat skills folder.

Agents that read SKILL.md (Claude Code, Cursor and others) look for one folder
per skill directly under their skills directory. This repository nests skills
by role and pillar, so this script flattens them.

Usage:
  python3 tools/install_skills.py --list
  python3 tools/install_skills.py --target ~/.claude/skills
  python3 tools/install_skills.py --target .cursor/skills --only roles/vc --only shared
  python3 tools/install_skills.py --target DIR --dry-run
  python3 tools/install_skills.py --target DIR --force      # replace existing copies

Copies each skill folder without its tests/ and caches. Writes only inside
--target. Never deletes anything outside the skill folders it replaces.
"""
import argparse
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL_ROOTS = ("roles", "pillars", "shared")
IGNORE = shutil.ignore_patterns("tests", "__pycache__", "*.pyc", ".pytest_cache")


def discover(root=ROOT, only=None):
    found = []
    for base in SKILL_ROOTS:
        for p in sorted((root / base).glob("**/SKILL.md")):
            rel = p.parent.relative_to(root).as_posix()
            if only and not any(rel == o.rstrip("/") or rel.startswith(o.rstrip("/") + "/") for o in only):
                continue
            found.append(p.parent)
    return found


def install(target, only=None, force=False, dry_run=False, root=ROOT):
    target = pathlib.Path(target).expanduser()
    skills = discover(root, only)
    if not skills:
        raise SystemExit("no skills matched")
    actions = []
    for s in skills:
        dest = target / s.name
        if dest.exists() and not force:
            actions.append(("skip", s.name, "exists (use --force to replace)"))
            continue
        actions.append(("copy", s.name, str(dest)))
        if not dry_run:
            target.mkdir(parents=True, exist_ok=True)
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(s, dest, ignore=IGNORE)
    return actions


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--target")
    ap.add_argument("--only", action="append", help="limit to a path such as roles/cio or pillars/negotiation")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    if a.list:
        for s in discover(ROOT, a.only):
            print(f"{s.name:45s} {s.relative_to(ROOT).as_posix()}")
        return 0
    if not a.target:
        ap.error("--target is required unless --list is given")
    for act, name, note in install(a.target, a.only, a.force, a.dry_run):
        print(f"{act:5s} {name:45s} {note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
