# capital-allocator-skills

Agent skills for people who allocate capital and people who raise it: a chief investment officer, a venture investor, and founders or managers running a raise or a negotiation. Each skill is a folder with a `SKILL.md` (the [Agent Skills](https://agentskills.io) format used by Claude Code, Cursor and other agents), checklists, output templates, worked examples on fictional companies, and, where there is maths, a deterministic Python script with tests.

Version 0.1.1. Author: Anna A. MacMillan.

> Not financial, investment, tax or legal advice. The skills structure analysis and drafting; decisions and documents need qualified professionals. See [DISCLAIMER.md](DISCLAIMER.md).

The regulatory content in these skills was prepared from publicly available, open-source materials on the relevant laws and rules as of December 2026. It is general information, not legal advice; confirm with the regulator or qualified counsel before relying on it.

## Structure

```
roles/
  cio/        investment policy, asset allocation, risk budget, manager selection, IC process
  vc/         sourcing, deal screen, due diligence, term sheets, cap tables, board work, follow-ons
pillars/
  investor-pipeline/   readiness, narrative, model check, investor ICP, sourcing, intros, outreach drafts, CRM, data room, metrics
  negotiation/         preparation, term playbooks, concessions, closing, SAFEs and priced rounds, co-founder equity
shared/
  gulf-regulatory-routes/   UAE regulators (CBUAE, CMA, ADGM, DIFC, VARA); BNPL, Open Finance, credit reporting and finder rules at summary level with evidence tags; other UAE topics are gaps; dated
```

Each role and pillar has an orchestrator skill that says which sub-skill to use, in what order, and what each hands to the next.

## Quickstart

Requirements: Python 3.10 or later for the scripts and installer. The scripts use only the standard library.

```bash
git clone <this repository> capital-allocator-skills
cd capital-allocator-skills
python3 tools/install_skills.py --list
```

Agents look for one folder per skill directly under their skills directory, so the installer flattens the role and pillar folders.

**Claude Code** (personal skills):

```bash
python3 tools/install_skills.py --target ~/.claude/skills
```

For one project only, use `--target .claude/skills` inside that project.

**Cursor** (project skills):

```bash
python3 tools/install_skills.py --target /path/to/project/.cursor/skills
```

**Other agents**: copy the folders to wherever your agent reads `SKILL.md` files, or point it at a folder you install into with `--target`. Use `--only roles/vc --only shared` to install a subset, `--dry-run` to preview and `--force` to replace earlier copies.

**Run a script directly**:

```bash
python3 roles/vc/vc-cap-table-dilution/scripts/dilution.py roles/vc/vc-cap-table-dilution/examples/multi-round.json
python3 pillars/investor-pipeline/pipeline-conversion-metrics/scripts/funnel.py \
  pillars/investor-pipeline/pipeline-conversion-metrics/examples/pipeline.csv \
  --config pillars/investor-pipeline/pipeline-conversion-metrics/examples/config.json
```

Every script accepts `--json` for machine-readable output.

## Catalog

| Skill | Area | What it does | Script |
|---|---|---|---|
| `cio-orchestrator` | CIO | Routes CIO work across policy, allocation, risk, managers and IC | |
| `cio-investment-policy` | CIO | Drafts or reviews an investment policy statement; required return and liquidity coverage | `required_return.py` |
| `cio-asset-allocation` | CIO | Strategic allocation, policy ranges, rebalancing with illiquid holdings, denominator effect | `rebalance.py` |
| `cio-risk-budget` | CIO | Risk decomposition, tracking error, risk-budget weights, stress tests | `risk_budget.py` |
| `cio-manager-selection` | CIO | Manager sourcing, diligence, scoring and monitoring; performance statistics and fee drag | `manager_stats.py` |
| `cio-ic-process` | CIO | IC agenda, pre-read standards, IC memo template, partner-room debate, decision log | |
| `vc-orchestrator` | VC | Routes venture work from sourcing to follow-on decisions | |
| `vc-sourcing` | VC | Thesis map, channel mix and sourcing metrics | |
| `vc-deal-screen` | VC | Evidence-first screen with an evidence ledger and red-flag kill shots | |
| `vc-due-diligence` | VC | Document request list, legal, commercial and financial diligence, red flags | |
| `vc-term-sheet-review` | VC | Clause-by-clause term sheet review from either side | |
| `vc-cap-table-dilution` | VC | Cap tables through SAFEs, notes, pool and priced rounds; exit waterfall | `dilution.py` |
| `vc-board-work` | VC | Board pack review, KPI questions, minutes and follow-ups | |
| `vc-follow-on-decisions` | VC | Pro rata maths, follow-on scenarios against a hurdle, reserve planning | `follow_on.py` |
| `investor-pipeline-orchestrator` | Investor pipeline | Routes a raise from readiness to close | |
| `pipeline-investor-readiness` | Investor pipeline | Readiness score by evidence area with a fix-first list | |
| `pipeline-pitch-narrative` | Investor pipeline | Narrative, deck outline and forwardable blurb | |
| `pipeline-financial-model-check` | Investor pipeline | Cash bridge, margin, runway, burn multiple, CAC payback and forecast realism checks | `model_check.py` |
| `pipeline-investor-icp` | Investor pipeline | Ideal investor profile with fit scoring | |
| `pipeline-sourcing-and-qualification` | Investor pipeline | Target list building and qualification | |
| `pipeline-warm-intro-mapping` | Investor pipeline | Ranks warm introduction paths | |
| `pipeline-outreach-sequences` | Investor pipeline | Outreach drafts for review; never sends | |
| `pipeline-crm-and-follow-up` | Investor pipeline | CRM stages, required fields, follow-up cadence, weekly review | |
| `pipeline-data-room` | Investor pipeline | Data room index and staged disclosure | |
| `pipeline-conversion-metrics` | Investor pipeline | Funnel conversion, weighted pipeline, coverage and stale contacts | `funnel.py` |
| `negotiation-orchestrator` | Negotiation | Routes a negotiation from preparation to post-close | |
| `negotiation-preparation` | Negotiation | Interests, BATNA, walk-away, ZOPA, offer comparison and scoring, adviser fee deal comparison | `offer_compare.py`, `fee_deal_compare.py` |
| `negotiation-term-playbooks` | Negotiation | Ask, fallback and trade for each major term | |
| `negotiation-concession-strategy` | Negotiation | Concession budget, conditional trades, position log | |
| `negotiation-closing-and-post-close` | Negotiation | Closing tracker, funds-flow controls, first 90 days | |
| `negotiation-safe-and-priced-rounds` | Negotiation | SAFEs, notes and priced rounds explained with maths | |
| `negotiation-cofounder-equity` | Negotiation | Founder splits, vesting, leaver terms, fees-for-equity | `fees_for_equity.py` |
| `gulf-regulatory-routes` | Shared | UAE regulatory map and decision tree, dated, with official sources; BNPL, Open Finance, AECB and finder rules at summary level with evidence tags; other UAE topics are gaps | |

### Planned (not in v0.1)

| Role | Status | Scope |
|---|---|---|
| `roles/fund-manager-gp` | planned | Fund formation, LP fundraising, portfolio construction, fund economics |
| `roles/wealth-family-office` | planned | Family investment policy, governance, liquidity and succession planning |
| `roles/hedge-fund` | planned | Analysis only: research process, risk and performance review. No trade execution and no investment advice |

See [ROADMAP.md](ROADMAP.md).

### Evidence tags

Every material number carries one of four tags: `[verified | claim | assumption | recomputed]`.

- `verified`: checked against a primary source we read.
- `claim`: stated by the counterparty (founder, manager, company).
- `assumption`: ours.
- `recomputed`: our own calculation from base inputs, with the formula shown.

The UAE regulatory skill additionally uses source-status tags: `[verified: official text read <date>]`, `[reported by secondary source, verify]`, `[not verified, verify with counsel]`.

## Quality rules

- Worked examples use fictional companies and say so.
- Every script is deterministic, uses the standard library, and has pytest tests.
- `tools/lint_skills.py` checks frontmatter, names, descriptions, links, examples, test coverage of scripts, catalog entries and punctuation style.
- Regulatory content is dated and links to official sources.
- Outreach skills produce drafts only.

## What this does not do

- It is not financial, investment, tax, accounting or legal advice, and it is not a recommendation to buy, sell or hold any security or asset. See [DISCLAIMER.md](DISCLAIMER.md).
- It does not send messages, sign documents, move money or place trades. Outreach and negotiation skills produce drafts for a human to review.
- Scripts only do arithmetic on the inputs you give them. They do not check that the inputs or the legal documents are correct.
- The UAE regulatory map is a dated research aid. BNPL and consumer credit, Open Finance, AECB credit reporting and finder rules are covered at summary level with evidence tags; other UAE topics are gaps. It does not decide which licence a firm needs; that is a question for qualified counsel.
- It is not a complete diligence file, term sheet or fund document. Counsel and accountants still have to review the live papers.
- Planned roles in [ROADMAP.md](ROADMAP.md), including the hedge-fund role, are not built. The planned hedge-fund work is analysis only: no trade execution and no investment advice.
- Citations and worked examples are not endorsements of any firm, product or regulator.

## Development

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest
python tools/lint_skills.py
pre-commit install   # optional: gitleaks, lint and tests before each commit
```

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence and attribution

Apache-2.0. See [LICENSE](LICENSE), [NOTICE](NOTICE) and [ATTRIBUTION.md](ATTRIBUTION.md). Some reference files are adapted from skala-io/skala-legal-skills (Apache-2.0) and mohitagw15856/pm-claude-skills (MIT).

Check figures and sources before relying on them.
