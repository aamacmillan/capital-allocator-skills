---
name: pipeline-warm-intro-mapping
description: "Map and rank warm introduction paths to each target investor: connectors (portfolio founders, co-investors, angels, advisers, customers), path strength scoring, the double opt-in protocol, the forwardable blurb, and a tracker of asks so no connector is overused. Use when a target list exists and the next step is getting introduced, or when cold outreach is not converting."
---

# Warm intro mapping

Investors weight introductions by who makes them. An introduction from a founder they backed carries more than one from a stranger who met them once. This skill finds the strongest path to each target and protects the connectors' goodwill.

Not financial, investment, tax or legal advice. All asks are drafts for the founder to send personally.

## Inputs

- Qualified target list with named partners.
- The founders' and advisers' networks (exported contacts, shared investors, customers, former colleagues). Personal data stays local; never upload a contact list to a third-party service without consent.

## Path strength (score each path)

| Connector type | Base strength |
|---|---|
| Founder the partner backed, who knows the company well | 5 |
| Co-investor who has done several deals with the partner | 4 |
| Customer of the company who knows the partner | 4 |
| Angel or adviser who knows the partner professionally | 3 |
| Former colleague of the partner | 3 |
| Second-degree connection with a weak tie | 1 |

Adjust: +1 if the connector has seen the product or invested; -1 if the connector has made an intro to this partner in the last 30 days; -2 if the connector is uncertain about the company.

## Protocol

1. Choose the strongest path per target. One path per partner; two intros to the same partner from different people look disorganised.
2. Ask the connector first with a short note and the forwardable blurb (from `pipeline-pitch-narrative`). Ask whether they feel comfortable, and let them decline easily.
3. Connector uses double opt-in: asks the investor before connecting. Provide a blurb they can forward unchanged.
4. Log the ask, date, and outcome in the CRM (`pipeline-crm-and-follow-up`).
5. Thank the connector and report back on the outcome, whatever it was.
6. Cap: at most three asks per connector per raise unless they offer more.

## Output template

```
INTRO MAP: <company>, <date>
| Target partner | Best path (connector, relationship) | Strength | Backup path | Ask status |
Connector load: | Connector | Asks made | Cap |
Drafts: ask notes per connector (for the founder to send)
```

See [examples/intro-map-worked-example.md](examples/intro-map-worked-example.md).
