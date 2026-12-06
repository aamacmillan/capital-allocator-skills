---
name: negotiation-safe-and-priced-rounds
description: "Explain and compare early-stage financing instruments in plain language with worked maths: post-money and pre-money SAFEs (cap, discount, MFN, pro rata side letter), convertible notes (interest, maturity), and priced equity rounds (price per share, option pool, preferences), including how stacked SAFEs dilute founders and when each instrument fits. Use when a founder or investor asks which instrument to use, how a SAFE converts, or what a priced round will do to ownership."
---

# SAFEs, notes and priced rounds explained

Instrument choice changes who bears dilution and when. A post-money SAFE fixes the investor's percentage at conversion, so each additional SAFE dilutes the founders and earlier common holders. A priced round sets a share price now, with more legal work and more rights attached.

Not legal, tax or investment advice. Documents differ; always read the instrument actually signed and take counsel's advice. Outside the US, SAFE-like instruments are adapted to local law (for example advance subscription agreements in the UK, and locally drafted versions in ADGM and DIFC); check with counsel how conversion works in the governing law.

## The instruments

| | Post-money SAFE | Pre-money SAFE | Convertible note | Priced round |
|---|---|---|---|---|
| What it is | Right to future shares; not debt | Same, older form | Debt that converts | Shares issued now |
| Price set by | Valuation cap divided by Company Capitalization (includes all SAFEs) | Cap divided by pre-money capitalization (excludes SAFEs) | Cap or discount at conversion | Pre-money / pre-money fully diluted shares |
| Investor % known at signing | Yes (amount / cap, before the round's new money) | No | No | Yes |
| Interest, maturity | None | None | Yes (interest accrues; maturity date) | n/a |
| Who bears later SAFE dilution | Founders and existing common | Shared with earlier SAFE holders | Shared | n/a |
| Legal cost and time | Low | Low | Low to medium | Higher |

Source for SAFE mechanics: Y Combinator SAFE documents and user guide, https://www.ycombinator.com/documents.

## Worked maths (summary; full example in `examples/`)

- **Post-money SAFE.** USD 1m at a USD 10m post-money cap converts to 1 / 10 = 10% of Company Capitalization (before the priced round's new money and pool increase). Two such SAFEs: 10% each, so the founders' share of the pre-round company falls by 20 points.
- **Discount.** At a 20% discount and a round price of USD 2.00, the SAFE converts at USD 1.60, unless the cap price is lower; the investor gets the lower price.
- **Note.** USD 500k at 8% simple interest for 18 months converts USD 560k.
- **Priced round.** USD 5m at USD 20m pre-money: investor owns 5 / 25 = 20% post-money. A 10% post-money pool created pre-money comes out of the existing holders only.

For anything beyond one instrument, run `vc-cap-table-dilution` (`dilution.py`).

## When each fits

- **Post-money SAFE**: small, fast rounds where speed matters and investors accept a cap; founders must track total SAFE dilution.
- **Pre-money SAFE**: rarely used now in new US deals; still found in older cap tables. Model carefully.
- **Convertible note**: when investors need debt features (for example a maturity date) or local law makes SAFEs awkward.
- **Priced round**: when amounts are larger, a lead wants governance rights, or many SAFEs have stacked up and the cap table needs resetting.

## Decision rules

- Before signing a new SAFE, add up all outstanding SAFEs: total percentage = sum of (amount / post-money cap). If it exceeds about 20% to 25% before the priced round, consider a priced round instead. This is a planning heuristic; model the actual numbers.
- A cap and a discount together give the investor the better of the two; price that cost explicitly.
- MFN clauses: list which later terms the holder can adopt and until when.

## Checklist

- [ ] Instrument type confirmed from the signed document (post-money or pre-money)
- [ ] Cap, discount, MFN, pro rata side letter recorded
- [ ] Total SAFE dilution computed
- [ ] Conversion modelled through the next priced round
- [ ] Governing-law adaptation checked by counsel outside the US

See [examples/instruments-worked-example.md](examples/instruments-worked-example.md).
