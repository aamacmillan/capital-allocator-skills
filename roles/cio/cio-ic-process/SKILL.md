---
name: cio-ic-process
description: "Run an investment committee: agenda, pre-read standards, the IC memo (Bessemer-style structure with evidence tags), an adversarial partner-room debate, decision rules and voting, minutes, conditions precedent and post-decision reviews. Use when a recommendation must go to a committee, when writing or reviewing an IC memo, or when auditing past decisions. Works for fund, family office, endowment and venture committees."
---

# Investment committee process and IC memo

A committee adds value when it tests a recommendation against evidence and records why it decided. This skill sets the pre-read standard, writes the memo, stages a structured challenge before the meeting, and keeps a decision log that can be audited later.

Not financial, investment, tax or legal advice. The committee decides; this skill prepares.

## Inputs

- The recommendation and its analysis (from `cio-asset-allocation`, `cio-manager-selection`, `vc-deal-screen`, `vc-due-diligence`, `vc-follow-on-decisions` or similar).
- The IPS or fund strategy the decision is measured against.
- Committee charter: quorum, voting rule, conflicts procedure, delegated limits.

## Workflow

1. **Pre-read standard.** Circulated at least three business days before the meeting. One memo per decision. Every material number carries an evidence tag: `[verified | claim | assumption | recomputed] · source · as-of date`. Definitions: verified = checked against a primary source we read; claim = stated by the counterparty (founder, manager, company); assumption = ours; recomputed = our own calculation from base inputs, with the formula shown.
2. **Write the memo** using [references/ic-memo-template.md](references/ic-memo-template.md). Lead with the decision requested and the deal line (amount, instrument, valuation, ownership).
3. **Pre-mortem.** Three most likely ways the decision fails, each with a leading indicator and the date it would show.
4. **Partner-room challenge.** Before the meeting, run the four-voice debate in [references/partner-room-debate.md](references/partner-room-debate.md). Record which objections are answered, which are open, and which are structural.
5. **Meeting.** Presenter has ten minutes; questions follow the memo order; dissent is minuted with reasons. Conflicted members leave for discussion and vote.
6. **Decision record.** Use the template below. Conditions precedent are specific and checkable.
7. **Post-decision review.** At 12 and 36 months, compare outcomes with the memo's stated expectations and the pre-mortem indicators. Record whether the decision was good given what was known, separately from whether the outcome was good.

## Decision rules

- A memo without a stated recommendation is returned unread.
- Any number without a source is treated as an assumption, and the memo must say so.
- Votes follow the charter. If the charter is silent, a recommendation needs a majority of non-conflicted members and no unresolved veto from risk or operations.
- Conditions precedent must be satisfied and evidenced before funds move.
- Passed deals are logged with the real reason, so the pass can be reviewed later.

## Decision record template

```
DECISION RECORD <id>
Date / Members present / Conflicts declared and handled
Decision requested
Decision: APPROVED / APPROVED WITH CONDITIONS / DECLINED / DEFERRED (to <date>, pending <item>)
Vote and dissent (names and reasons)
Conditions precedent (owner, evidence required, deadline)
Expectations to review at 12 and 36 months (metrics and thresholds)
Pre-mortem indicators to monitor
```

## Checklist

- [ ] Recommendation and deal line in the first paragraph
- [ ] Evidence tags on every material number
- [ ] Thesis and anti-thesis, each in three sentences
- [ ] Outcomes analysis with probabilities and multiples
- [ ] Risks with mitigants; pre-mortem with indicators
- [ ] Partner-room debate run; open objections listed
- [ ] Conditions precedent specific and owned
- [ ] Decision record completed and filed

See [examples/ic-memo-worked-example.md](examples/ic-memo-worked-example.md).

## References

- Bessemer Venture Partners publishes past investment memos: https://www.bvp.com/memos
- Hustle Fund, investment memo template (evidence tags, decision snapshot): https://www.hustlefund.vc/post/investment-memo-template
- Sequoia Capital, "Writing a Business Plan" (company-side section list): https://www.sequoiacap.com/article/writing-a-business-plan/
- Gary Klein, "Performing a Project Premortem", Harvard Business Review (September 2007).
- The partner-room debate is adapted from the MIT-licensed vc-partner-meeting skill by Mohit Aggarwal; see ATTRIBUTION.md.
