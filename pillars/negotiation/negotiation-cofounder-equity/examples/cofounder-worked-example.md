# Worked example: an operator joining a fictional startup for reduced fees

Fictional example. "Pinewharf Logistics" (fictional) and every number are invented.

An experienced operator normally charges USD 30,000 a month. Pinewharf offers USD 12,000 a month cash for 18 months plus equity. The last SAFE was at a USD 12m post-money cap.

Run: `python scripts/fees_for_equity.py examples/fees-for-equity-input.json`

Script output (summary):
- Forgone fees: (30,000 - 12,000) x 18 = USD 324,000
- Cash-equivalent stake at USD 12m post-money: 2.70%
- With a 2.0x risk and illiquidity premium: 5.40%
- Expected at exit if 65% survives later rounds: 3.51%
- Alternative: the fee gap accrued as a post-money SAFE at a USD 12m cap converts to 2.70%
- Vesting of 600,000 shares over 36 months with a 6-month cliff: 0 at month 5; 100,000 at month 6; 233,333 at month 14
- Bad leaver at month 14 under the company's draft (unvested forfeited, vested bought back at cost of USD 0.0001): the operator keeps no shares and receives USD 23

## Reading the result

The company's draft bad-leaver clause turns 14 months of reduced fees (USD 252,000 forgone by then) into USD 23. That clause matters more than the headline percentage.

## Draft terms summary

- Structure: ordinary shares with reverse vesting, 600,000 shares
- Economics: asks for 5.4% (the premium stake); walk-away 4.0%
- Vesting: 36 months from the agreement date, 6-month cliff, double-trigger acceleration of 100%
- Leaver: bad leaver limited to fraud or serious breach found by a court or an agreed arbitrator; vested shares always retained otherwise; fair market value from an independent valuer
- IP: prior frameworks and other clients' work excluded
- Fallback if the company will not move on leaver terms: take the fee gap as a post-money SAFE (2.70% at the cap), which leaver terms rarely touch

Draft for the operator's counsel. Nothing has been agreed or sent.
