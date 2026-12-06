# Worked example: three SAFEs and then a seed round, for a fictional company

Fictional example. "Ostra Health" (fictional) and every number are invented.

Start: founders 9,000,000 shares; unissued pool 1,000,000.

SAFEs (all post-money):
- Angel 1: USD 250k at USD 5m cap: 5.0%
- Accelerator: USD 500k at USD 5m cap: 10.0%
- Angel 2: USD 500k at USD 8m cap: 6.25%

Total SAFE ownership of Company Capitalization: 21.25%. The founders and pool hold the remaining 78.75% before the seed. Founders alone go from 90% to 70.9% (90% x 78.75%) before any new money.

Seed: USD 3m at USD 15m pre-money, new pool equal to 10% of post-money, created pre-money.

Model with `vc-cap-table-dilution`:

```json
{"holders": [{"name": "Founders", "shares": 9000000}, {"name": "Pool", "shares": 1000000, "class": "pool"}],
 "events": [
  {"type": "safe", "name": "Angel 1", "amount": 250000, "cap": 5000000},
  {"type": "safe", "name": "Accelerator", "amount": 500000, "cap": 5000000},
  {"type": "safe", "name": "Angel 2", "amount": 500000, "cap": 8000000},
  {"type": "priced", "name": "Seed", "pre_money": 15000000, "investors": [{"name": "Seed lead", "amount": 3000000}], "pool_target_post": 0.10}]}
```

Script output (fully diluted after the seed): founders 56.42%; pool 10.00%; Angel 1 3.98%; Accelerator 7.96%; Angel 2 4.98% (SAFEs together 16.92%); seed lead 16.67% (3 / 18). The SAFE holders end below 21.25% because the seed's new money and the pool top-up dilute them after conversion.

Lesson: the three SAFEs cost the founders about 19 points before the seed. A priced round after the second SAFE would have capped that cost.
