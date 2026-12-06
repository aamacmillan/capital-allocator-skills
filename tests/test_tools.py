import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


lint = load("lint_skills")
inst = load("install_skills")

GOOD = """---
name: demo-skill
description: "Demonstrates the linter on a fixture skill with enough words. Use when testing."
---

# Demo

This body is long enough to pass the linter. It explains what the skill does, when to use it and what it returns.
It also carries the disclaimer: not financial, investment or legal advice. More words follow to pass the length check.
"""


def make_repo(tmp, skill_text=GOOD, readme="`demo-skill`", example=True, script=False, test=False):
    d = tmp / "roles" / "demo" / "demo-skill"
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text(skill_text)
    if example:
        (d / "examples").mkdir()
        (d / "examples" / "x.md").write_text("example")
    if script:
        (d / "scripts").mkdir()
        (d / "scripts" / "calc.py").write_text("print(1)\n")
    if test:
        (d / "tests").mkdir()
        (d / "tests" / "test_calc.py").write_text("def test_x():\n    assert True\n")
    (tmp / "README.md").write_text(readme)
    return tmp


def test_repo_itself_is_clean():
    problems, names = lint.lint(ROOT)
    assert problems == [], "\n".join(problems)
    assert len(names) >= 30


def test_good_fixture_passes(tmp_path):
    problems, _ = lint.lint(make_repo(tmp_path))
    assert problems == []


def test_name_mismatch_and_missing_trigger(tmp_path):
    bad = GOOD.replace("name: demo-skill", "name: other").replace("Use when testing.", "For tests only, nothing else here.")
    problems, _ = lint.lint(make_repo(tmp_path, bad, readme="`other`"))
    text = "\n".join(problems)
    assert "does not match folder" in text
    assert "when to use" in text


def test_missing_example_script_tests_catalog_and_em_dash(tmp_path):
    t = GOOD + "\nA dash \u2014 here.\n"
    problems, _ = lint.lint(make_repo(tmp_path, t, readme="nothing", example=False, script=True))
    text = "\n".join(problems)
    assert "examples/" in text
    assert "has no tests" in text
    assert "catalog is missing" in text
    assert "em dash" in text


def test_script_with_tests_passes(tmp_path):
    problems, _ = lint.lint(make_repo(tmp_path, script=True, test=True))
    assert problems == []


def test_bad_yaml(tmp_path):
    problems, _ = lint.lint(make_repo(tmp_path, "---\nname: [unclosed\n---\nbody\n"))
    assert any("YAML" in p for p in problems)


def test_install_flattens_and_skips_tests(tmp_path):
    repo = make_repo(tmp_path / "repo", script=True, test=True)
    target = tmp_path / "skills"
    acts = inst.install(target, root=repo)
    assert acts[0][0] == "copy"
    assert (target / "demo-skill" / "SKILL.md").is_file()
    assert (target / "demo-skill" / "scripts" / "calc.py").is_file()
    assert not (target / "demo-skill" / "tests").exists()
    again = inst.install(target, root=repo)
    assert again[0][0] == "skip"
    forced = inst.install(target, root=repo, force=True)
    assert forced[0][0] == "copy"


def test_install_only_filter_and_dry_run(tmp_path):
    repo = make_repo(tmp_path / "repo")
    assert inst.discover(repo, ["roles/demo"])
    assert inst.discover(repo, ["roles/dem"]) == []
    acts = inst.install(tmp_path / "t", root=repo, dry_run=True)
    assert acts and not (tmp_path / "t").exists()


def test_real_repo_discovery_counts():
    assert len(inst.discover(ROOT)) >= 30
    assert all((s / "SKILL.md").is_file() for s in inst.discover(ROOT, ["roles/cio"]))
