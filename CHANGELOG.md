# Changelog

## Unreleased

Fixes and additions after the first public commit (December 2026):

- Fixed: `dilution.py` gave SAFEs and notes converting in a priced round the round's liquidation preference multiple (for example 2x). Converted SAFEs and notes now get a 1.0x preference on the amount converted (principal plus accrued interest for notes), with explicit overrides `safe_liq_pref` on the priced event and `liq_pref` on a single safe or note. Regression tests and a fictional example (`safe-preference-2x-round.json`) added.
- Added: UAE regulatory coverage with evidence tags for BNPL and short-term credit (CBUAE Finance Companies Regulation), Open Finance (CBUAE Open Finance Regulation), AECB credit reporting, and finder and introducer rules, plus a list of topics not covered. Items from secondary sources are marked "verify".
- Fixed: Art. 184 of Federal Decree-Law No. 6 of 2025 is described as a transition period that ended on 16 September 2026 unless extended by the CBUAE Board. VARA scope is worded consistently (Emirate of Dubai, mainland and free zones, excluding DIFC).
- Fixed: all ten scripts report missing or unreadable files, invalid JSON and missing or invalid keys as one clear line on stderr with exit code 2, instead of a traceback. The exit code on analysis warnings is unchanged (1).
- Added: `fee_deal_compare.py` in `negotiation-preparation` for adviser fee deals (monthly retainer, success fee, tail period, retainer credit), an adviser fees playbook in `negotiation-term-playbooks`, and a fictional example. `offer_compare.py` no longer needs company shares when only a zone-of-possible-agreement or scorecard check is requested.
- Added: a "recompute before you cite" step in `vc-deal-screen`, `vc-due-diligence`, `pipeline-investor-readiness`, `pipeline-financial-model-check` and the VC evidence ledger. Derived numbers are tagged `[recomputed]`, `[claim: not recomputed]` or `[mismatch: source says X, recomputed Y]`.
- Changed: evidence tags are `[verified | claim | assumption | recomputed]` across the suite; the README defines them.
- Changed: the default stage probabilities and cadences for `pipeline-conversion-metrics` are listed in its SKILL.md.
- Changed: ATTRIBUTION.md uses the current upstream repository name, skala-io/skala-legal-skills.

## 0.1.0

- First version: CIO and VC roles, investor-pipeline and negotiation pillars, shared UAE regulatory reference.
- Ten deterministic scripts with pytest tests.
- Skill lint, installer, CI and secret scanning.
- Review pass (6 December 2026): README section on what the suite does not do; secret-scan workflow runs gitleaks directly; UAE regulatory citations updated and Art. 184 wording checked against the official article text.
