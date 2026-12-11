---
name: vc-cap-table-dilution
description: "Model cap tables and dilution with a deterministic script: pre-money and post-money SAFEs (cap, discount), convertible notes with interest, the option pool shuffle, multi-round priced rounds, and an exit waterfall showing what each holder receives with participating or non-participating preferences. Use for 'model the dilution', 'what do we own after the Series A', 'convert these SAFEs', 'what is my stake worth at exit', or to check a company's pro forma."
---

# Cap table and dilution

Ownership percentages and exit proceeds diverge once preferences stack up, and SAFE conversion rules differ in ways that move several points of ownership. Do the arithmetic with the script, show the steps, and state the conventions.

Not legal, tax or investment advice. Confirm conversion mechanics against the signed documents and with counsel.

## When to use the script

Always for more than one instrument or round. By hand only for a single priced round with no convertibles, and even then show the formula.

## Inputs

- Holders with share counts and class (`common`, or `pool` for unissued options). Use the share ledger; a founder's spreadsheet is a secondary source.
- Every SAFE and note: amount, cap, discount, pre or post-money, interest rate and accrual period for notes.
- Each priced round: pre-money, investors and amounts, pool target as a share of post-money and whether it is created pre-money or post-money, preference multiple, participation.
- Exit values for the waterfall: always three (bear, base, bull).

## Workflow

1. Build a model JSON. Start from `examples/multi-round.json` or `examples/yc-post-money-safe-check.json`. Event types and fields are documented in the script header.
2. Run `python3 scripts/dilution.py model.json` (markdown) or add `--json`.
3. Read the Checks section. Exit code 1 means ownership did not sum to 100%, a waterfall did not sum to the exit, a price failed to converge, or a SAFE was left unconverted. Fix the input; do not paste a failing model.
   Exit codes: 0 = clean report; 1 = the analysis ran but the Checks section has warnings; 2 = input error (one line on stderr).
4. Paste the tables into the answer with the conventions below.
5. For founders and operators, always show ownership after each round, proceeds at three exits, and which series convert to common at each exit.

## Formulas and conventions

- Priced round: price = pre-money / pre-money fully diluted shares, where the pre-money count includes converting SAFEs and notes and any pool created pre-money. New investor ownership = amount / post-money.
- Pool shuffle: a pool created pre-money dilutes only existing holders; the new investor's percentage is unchanged.
- Post-money SAFE (Y Combinator form): conversion price = post-money valuation cap / Company Capitalization, where Company Capitalization includes existing shares, the existing pool and all converting securities, and excludes the pool increase in the round. A USD 1m SAFE at a USD 10m cap converts to exactly 10% of Company Capitalization.
- Pre-money SAFE: conversion price = cap / pre-money capitalization including the new pool, excluding SAFEs. Wording varies; check the document.
- Discount: price = (1 - discount) x round price. The holder gets the lower of the cap price and the discount price.
- Notes: amount converting = principal x (1 + rate x years), simple interest unless the note says otherwise.
- Waterfall: preferred series pari passu; non-participating series convert when that pays more; participating series take the preference plus a pro rata share (no cap in the script). Unissued pool excluded. No dividends, seniority stacks or ratchets; adjust by hand if the documents include them.
- SAFE/note shadow preferred: 1.0x preference on the amount converted (principal plus accrued interest for notes), whatever the round's `liq_pref`. Override with `safe_liq_pref` on the priced event for all converting instruments, or `liq_pref` on the individual safe/note event (instrument level wins). New money keeps the round's `liq_pref`. Example: `examples/safe-preference-2x-round.json` (a 1.0x SAFE converting in a 2.0x round).

## Checklist

- [ ] Every instrument in the ledger is in the model
- [ ] SAFE type (pre or post-money) confirmed from the document
- [ ] Pool timing confirmed from the term sheet
- [ ] Checks section clean (exit code 0)
- [ ] Three exit values; converting series shown
- [ ] Assumptions labelled

## Output template

```
CAP TABLE MODEL: <company>, <date>
Conventions used (copy from above); deviations from documents
Ownership after each event (table)
Final cap table (table)
Exit waterfall at bear / base / bull (table) and converting series
What this means for <holder>: three sentences
Input file: <path>
```

See [examples/cap-table-worked-example.md](examples/cap-table-worked-example.md).

## References

- Y Combinator SAFE documents and the post-money SAFE user guide: https://www.ycombinator.com/documents
- Structure of this skill was informed by the cap-table-explainer skill in mohitagw15856/pm-claude-skills (MIT); the text here is rewritten and the script is original to this repository. See ATTRIBUTION.md.
