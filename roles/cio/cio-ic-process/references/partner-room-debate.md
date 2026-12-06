# Partner-room debate

Adapted from the vc-partner-meeting skill in mohitagw15856/pm-claude-skills by Mohit Aggarwal (MIT licence; copyright and permission notice in LICENSES/MIT-pm-claude-skills.txt). Changes: rewritten for investment committees of any asset class, merged with an evidence-ledger rule, output aligned with the IC decision record, and style edited.

Use it before the real meeting to surface the objections a committee will raise. It is a structured reading of the evidence and makes no prediction about how any real person will vote.

## Four voices

Each voice speaks at least twice, and they must disagree somewhere.

| Voice | Weighs | Known failure mode (show it) |
|---|---|---|
| Champion | Why this could work; quality of the team or manager | Falls for the story, discounts risk |
| Sceptic | Why it fails: competition, moat, timing, execution | Kills things that later work |
| Pattern-matcher | Comparable deals and cautionary cases, with dates | Fights the last cycle |
| Portfolio-maths | Size, ownership, dilution, fund or portfolio return impact, reserves | Passes on good but small outcomes |

## Rules

- Every number comes from the memo or is flagged by the speaker as an assumption.
- When the memo is silent on something material, the voices say so; that silence is a finding.
- Portfolio-maths computes: entry ownership, dilution to exit, exit range, proceeds, multiple on the cheque, and what share of the fund or sleeve it could return.
- The verdict follows the strongest argument, which may not be the Champion's.

## Output

```
PARTNER-ROOM DEBATE: <decision>, <date>
Transcript: 12 to 20 exchanges, at least one disagreement left open
Verdict: APPROVE / TRACK (named milestone) / DECLINE (the real reason; separately, the courteous version)
What we would need to believe: three testable statements
Objections: | Objection | Raised by | Answerable before IC? | How |
Strongest single action before the meeting
```
