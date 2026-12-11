---
name: vc-due-diligence
description: "Early-stage venture due diligence from the investor or founder side: tailored document request list, legal review (corporate, cap table, SAFEs, IP, employment, contracts, compliance, litigation, financial records) plus market, team, unit economics, fintech and regulatory, and technology modules, ending in one ranked red-flag register and a go, conditional-go or no-go call. Use for 'due diligence on', 'DD checklist', 'document request list', 'is this startup investable', or to prepare a company for investor diligence."
---

# Venture due diligence

> The workflow, severity scale and the checklists, guidance and red-flag files under `references/checklists`, `references/guidance` and `references/red-flags` are adapted from the startup-due-diligence skill in skala-io/legal-skills by Skala Inc. (Apache-2.0, commit c016257). Changes: rewritten workflow text, Word templates and their scripts removed in favour of markdown templates, commercial modules added, style edited. See NOTICE and ATTRIBUTION.md.

Diligence tests the screen's thesis against documents and independent evidence. It is scoped by what the screen left open, and it ends in one register of issues ranked by severity, with an owner and a fix for each.

Not legal, tax, financial or investment advice. Findings must be reviewed by qualified counsel and accountants. The legal checklists are written for US (Delaware) companies; for other jurisdictions ask local counsel for the equivalents and use `gulf-regulatory-routes` for UAE structures.

## Step 1: Intake

```
Perspective: investor or founder (preparing for diligence)?
Stage: pre-seed / seed / Series A
Scope: full, or named areas
Company: legal name, jurisdiction, entity type, group structure, sector
Open questions carried from vc-deal-screen
```

## Step 2: Document request list

Build it from the category checklists. Ask only for what the scope needs; long generic lists slow everyone down.

| Category | Checklist |
|---|---|
| Corporate and formation | [references/checklists/corporate.md](references/checklists/corporate.md) |
| Cap table and securities | [references/checklists/cap-table.md](references/checklists/cap-table.md) |
| Intellectual property | [references/checklists/ip.md](references/checklists/ip.md) |
| Employment and founders | [references/checklists/employment.md](references/checklists/employment.md) |
| Material contracts | [references/checklists/contracts.md](references/checklists/contracts.md) |
| Compliance and regulatory | [references/checklists/compliance.md](references/checklists/compliance.md) |
| Litigation | [references/checklists/litigation.md](references/checklists/litigation.md) |
| Financial | [references/checklists/financials.md](references/checklists/financials.md) |
| Market, team, unit economics, fintech, technology | [references/commercial-dd.md](references/commercial-dd.md) |

## Step 3: Review

For each document: identify type and category, test it against the checklist, cross-check against other documents (cap table against ledger and board consents; revenue against bank statements; IP assignments against the contributor list), and record findings with evidence tags.

Severity:
- **CRITICAL**: deal blocker, resolve before closing.
- **MATERIAL**: significant risk; needs a remediation plan, may affect terms.
- **MINOR**: fix after closing; not blocking.

Common patterns are in [references/red-flags/common-issues.md](references/red-flags/common-issues.md). Guidance notes: [SAFEs and convertibles](references/guidance/safe-notes.md), [Delaware corporations](references/guidance/delaware-corp.md), [options and 409A](references/guidance/409a-options.md), [founder equity and vesting](references/guidance/founder-equity.md).

## Step 4: Issue analysis

For each finding: description, why it matters, remediation, time and cost to fix, whether counsel or another specialist is needed, and who owns it.

## Step 5: Cross-checks that catch most problems

- [ ] Cap table ties to the share ledger, board and shareholder consents, and every SAFE and note is in the pro forma (run `vc-cap-table-dilution`)
- [ ] Every person who wrote code or created core IP has signed an assignment
- [ ] Twelve months of bank statements reconcile to management accounts within 2%
- [ ] Top ten customers: contracts exist, values match the revenue claimed, at least three spoken to
- [ ] Each regulated activity has a licence, or a written legal basis for not needing one
- [ ] Founder background claims verified from independent sources

### Recompute before you cite

- Derived numbers (totals, per-month or per-year figures, percentages, ownership, runway, multiples, conversion rates, anything a note or the other side presents as the result of a calculation) must be recomputed from the base inputs before they are used or repeated. Never copy a derived figure from notes, a deck or a prior memo.
- Show the formula and inputs next to the result, for example "recomputed: 1.8M / 24 months = 75k per month".
- Tag each derived number with exactly one of: `[recomputed]` (we calculated it from base inputs, formula shown), `[claim: not recomputed]` (stated by the other side or in notes, base inputs missing), or `[mismatch: source says X, recomputed Y]` (do not use X; use Y and flag the discrepancy).
- If base inputs are missing write "not provided"; never back-fill.
- In the data room, any figure that is a total or a rate is recomputed from the underlying ledger or bank statements before it is cited.
- Example: a note says "USD 1.8M over 24 months = 45k per month"; recomputed 1.8M / 24 = 75k per month, so the tag is [mismatch: source says 45k, recomputed 75k].

## Step 6: Report

```
DILIGENCE REPORT: <company>, <date>, scope <...>
Recommendation: GO / CONDITIONAL GO / NO-GO, with the three reasons that matter
Red-flag register: | # | Issue | Module | Severity | Evidence (tagged [verified | claim | assumption | recomputed]) | Remediation | Owner | Deadline |
Conditions precedent before funding
Items for counsel, accountant, regulator
Documents requested and not received
Checklist: every derived number is tagged [recomputed], [claim: not recomputed] or [mismatch]
```

See [examples/due-diligence-worked-example.md](examples/due-diligence-worked-example.md).

## Decision rules

- Any CRITICAL item open at signing: NO-GO, or a condition precedent with evidence required before funds move.
- Three or more MATERIAL items in one module: revisit the screen's thesis for that module.
- Documents promised and not delivered within ten business days are themselves a finding.

## References

- Skala Inc., legal-skills (Apache-2.0): https://github.com/skala-io/legal-skills
- NVCA model legal documents (US venture financing forms): https://nvca.org/model-legal-documents/
