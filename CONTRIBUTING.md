# Contributing

Thank you for helping. Contributions should make the skills more accurate, more precise or easier to use.

## Ground rules

- **Facts need sources.** Cite a public URL for any market norm, figure, law or regulation. Date regulatory content ("as of <date>").
- **No invented evidence.** No made-up statistics, endorsements, case studies or quotations.
- **Fictional examples only.** Worked examples must use fictional companies and people and say so. Do not include real deals, clients or confidential information.
- **No advice.** Skills structure analysis; they do not tell readers what to invest in. Keep the disclaimer line in each `SKILL.md`.
- **Drafts only.** Skills must not instruct an agent to send messages, sign, pay or trade.
- **Licences.** Only contribute material you wrote or material under a licence compatible with Apache-2.0. Name the source, licence and commit in `ATTRIBUTION.md`, keep required notices in `NOTICE`, and mark adapted files as modified.
- **Style.** Plain English, short sentences, no hype. Do not use em dashes (the lint checks this).

## Adding a skill

1. Create a folder under the right role or pillar. The folder name is the skill name: lowercase letters, digits and hyphens.
2. Write `SKILL.md` with frontmatter:
   ```yaml
   ---
   name: your-skill-name
   description: "What it does. Use when ..."
   ---
   ```
   The description must say when to use the skill ("Use when" or "Use for") and be 40 to 1024 characters.
3. Include a checklist, an output template and at least one worked example in `examples/`.
4. Put maths in `scripts/` (standard library only, JSON or CSV input, `--json` output, `main(argv)` returning an exit code) with tests in `tests/test_<script>.py`.
5. Add the skill to the orchestrator for its role or pillar and to the README catalog.
6. Run:
   ```bash
   python -m pytest
   python tools/lint_skills.py
   ```

## Pull requests

- One topic per pull request.
- Describe what changed, why, and the sources used.
- CI must pass (tests on Python 3.10 to 3.12, lint, secret scan).

By contributing you agree that your contribution is licensed under Apache-2.0 and that you will follow the [Code of Conduct](CODE_OF_CONDUCT.md).
