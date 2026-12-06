#!/usr/bin/env python3
"""Validate every SKILL.md in the repository.

Checks: YAML frontmatter with name and description; name format, length and
match with the folder; description length and a 'Use when/for/before/after/during' trigger
trigger; unique names; a disclaimer in the body; worked example present for
sub-skills; orchestrators only route to skills that exist; every script has
tests; relative links resolve; no em dash characters anywhere in the repo's
text files; every skill appears in the README catalog.

Usage: python3 tools/lint_skills.py [repo_root]
Exit code 0 when clean, 1 with a list of problems otherwise.
"""
import pathlib
import re
import sys

import yaml

USE_RE = re.compile(r"\bUse (when|for|before|after|during|whenever)\b")

SKILL_ROOTS = ("roles", "pillars", "shared")
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ALLOWED_KEYS = {"name", "description", "license", "metadata", "allowed-tools", "compatibility"}
TEXT_EXT = {".md", ".py", ".json", ".yml", ".yaml", ".toml", ".txt", ".csv", ".cfg", ""}
EM_DASH = "\u2014"
LINK_RE = re.compile(r"\]\(((?!https?://|mailto:|#)[^)\s]+)\)")
SKILL_REF_RE = re.compile(r"`((?:cio|vc|pipeline|negotiation|investor-pipeline|shared|gulf)-[a-z0-9-]+)`")


def split_frontmatter(text):
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---", 4)
    if end == -1:
        return None, text
    return text[4:end], text[end + 4:]


def find_skills(root):
    out = []
    for base in SKILL_ROOTS:
        out += sorted((root / base).glob("**/SKILL.md"))
    return out


def lint(root):
    root = pathlib.Path(root).resolve()
    problems, names = [], {}
    skills = find_skills(root)
    if not skills:
        problems.append("no SKILL.md files found")
    for p in skills:
        rel = p.relative_to(root)
        folder = p.parent
        text = p.read_text(encoding="utf-8")
        fm, body = split_frontmatter(text)
        if fm is None:
            problems.append(f"{rel}: missing YAML frontmatter delimited by ---")
            continue
        try:
            meta = yaml.safe_load(fm) or {}
        except yaml.YAMLError as e:
            problems.append(f"{rel}: frontmatter is not valid YAML ({e.__class__.__name__})")
            continue
        if not isinstance(meta, dict):
            problems.append(f"{rel}: frontmatter must be a mapping")
            continue
        extra = set(meta) - ALLOWED_KEYS
        if extra:
            problems.append(f"{rel}: unexpected frontmatter keys {sorted(extra)}")
        name, desc = meta.get("name"), meta.get("description")
        if not isinstance(name, str) or not NAME_RE.match(name or ""):
            problems.append(f"{rel}: name must be lowercase letters, digits and single hyphens")
        elif len(name) > 64:
            problems.append(f"{rel}: name longer than 64 characters")
        elif name != folder.name:
            problems.append(f"{rel}: name '{name}' does not match folder '{folder.name}'")
        if isinstance(name, str):
            if name in names:
                problems.append(f"{rel}: duplicate name '{name}' (also {names[name]})")
            names[name] = rel
        if not isinstance(desc, str) or not desc.strip():
            problems.append(f"{rel}: description missing")
        else:
            if not 40 <= len(desc) <= 1024:
                problems.append(f"{rel}: description must be 40 to 1024 characters (has {len(desc)})")
            if not USE_RE.search(desc):
                problems.append(f"{rel}: description must say when to use the skill (for example 'Use when ...' or 'Use before ...')")
        if len(body.strip()) < 200:
            problems.append(f"{rel}: body is too short to be useful")
        if "advice" not in body.lower():
            problems.append(f"{rel}: body needs a not-advice disclaimer")
        is_orch = folder.name.endswith("-orchestrator")
        examples = folder / "examples"
        if not is_orch and not (examples.is_dir() and any(x.is_file() for x in examples.iterdir())):
            problems.append(f"{rel}: sub-skill needs at least one file in examples/")
        scripts = sorted((folder / "scripts").glob("*.py")) if (folder / "scripts").is_dir() else []
        for s in scripts:
            if not (folder / "tests" / f"test_{s.stem}.py").is_file():
                problems.append(f"{rel}: script {s.name} has no tests/test_{s.stem}.py")
        for m in LINK_RE.finditer(body):
            target = m.group(1).split("#")[0]
            if target and not (folder / target).exists():
                problems.append(f"{rel}: broken relative link '{target}'")
    all_names = set(names)
    for p in skills:
        folder = p.parent
        if folder.name.endswith("-orchestrator"):
            body = p.read_text(encoding="utf-8")
            for ref in set(SKILL_REF_RE.findall(body)):
                if ref not in all_names:
                    problems.append(f"{p.relative_to(root)}: routes to unknown skill '{ref}'")
    readme = root / "README.md"
    if readme.is_file():
        rt = readme.read_text(encoding="utf-8")
        for n in sorted(all_names):
            if f"`{n}`" not in rt:
                problems.append(f"README.md: catalog is missing `{n}`")
    else:
        problems.append("README.md missing")
    for f in root.rglob("*"):
        if not f.is_file() or ".git" in f.parts or "__pycache__" in f.parts or f.suffix not in TEXT_EXT:
            continue
        if any(part.startswith(".venv") for part in f.parts):
            continue
        try:
            t = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if EM_DASH in t:
            problems.append(f"{f.relative_to(root)}: contains an em dash")
    return problems, sorted(all_names)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    root = argv[0] if argv else pathlib.Path(__file__).resolve().parent.parent
    problems, names = lint(root)
    for x in problems:
        print(f"ERROR {x}")
    print(f"{len(names)} skills checked, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
