---
name: vc-follow-on-decisions
description: "Decide whether and how much to invest in a portfolio company's next round: pro rata and ownership maths including pool dilution, valuation step-up, the expected multiple on the follow-on dollars alone, comparison with a hurdle, signalling effects, and fund-level reserve planning, using a deterministic script. Use when a portfolio company raises, when setting reserves for a fund, or when deciding to exercise, reduce or waive pro rata."
---

# Follow-on decisions and reserves

A follow-on is a new investment at a new price. It should be judged on the expected return of the new dollars, compared with what those dollars could earn in a new company, with signalling and relationship effects stated separately. Reserves are the budget that makes good follow-ons possible.

Not financial, investment, tax or legal advice.

## Inputs

- Current fully diluted ownership and cost basis; entry post-money.
- Round terms: pre-money, amount, any pool increase created pre-money, lead and syndicate.
- Fresh diligence on what changed since the last round (`vc-due-diligence`, scoped).
- Scenarios for the company: probabilities and exit equity values. Label them as assumptions.
- Expected retention of ownership to exit (future dilution) and the fund's hurdle multiple for new investments.
- For reserves: initial cheque size, number of companies, graduation probabilities and expected follow-on cheques per round.

## Formulas (implemented in `scripts/follow_on.py`)

- Script exit codes: 1 when the report carries warnings, 0 otherwise; 2 for input errors (one `error:` line on stderr).

- Ownership if we pass = current x (1 - amount / post-money - pool increase).
- Contractual pro rata cheque = current ownership x round amount. Ownership if we invest = ownership if pass + cheque / post-money.
- Cheque to fully maintain ownership (covers pool dilution) = (current - ownership if pass) x post-money.
- Step-up = this round's pre-money / our entry post-money.
- Expected multiple on the follow-on = sum over scenarios of probability x (cheque / post-money) x retention x exit value, divided by the cheque. Preferences are ignored here; use the waterfall in `vc-cap-table-dilution` when the stack is large relative to likely exits.
- Reserves per company = sum over rounds of (probability of reaching the round) x (cheque in that round). Reserve ratio = reserves / initial cheque.

## Workflow

1. Run the script on the input JSON (start from `examples/follow-on-input.json`).
2. Compare the expected multiple on the follow-on with the hurdle used for new investments.
3. State signalling: what happens to the round if an existing investor with pro rata rights does not participate? Name the evidence (lead's stated expectations), never assume.
4. Check the reserve budget: is there room after this cheque for the companies most likely to need support?
5. Recommend: full pro rata, partial, super pro rata, or pass, with the reason. Route to `cio-ic-process`.

## Decision rules

- Invest only when the expected multiple on the new dollars clears the hurdle, or when a stated, time-limited signalling reason justifies a smaller cheque. Write which.
- Do not follow on to defend a mark. The cost basis is sunk.
- Super pro rata only when fresh evidence (retention, growth, efficiency) improved since entry and the step-up is below the improvement in fundamentals.
- When reserves fall below what the top third of the portfolio is expected to need, stop using reserves for the bottom third.
- Bridge rounds from insiders: price them as new rounds; require milestones the bridge funds.

## Output template

```
FOLLOW-ON: <company>, <round>, <date>
Position: ownership, cost, entry post-money
Round: pre, amount, pool increase, lead
Pro rata maths (script output)
Scenarios and expected multiple on follow-on; hurdle; result
Signalling and syndicate dynamics (evidence)
Reserve position after this cheque
Recommendation and size
```

See [examples/follow-on-worked-example.md](examples/follow-on-worked-example.md).

## References

- The maths here is standard venture arithmetic and uses no external statistics. Cite a dated public source before quoting industry reserve ratios or follow-on rates.
