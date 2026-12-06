# Worked example: IPS refresh for a fictional foundation

Fictional example. The foundation, people and numbers are invented for illustration.

## Situation

The Cedar Valley Education Foundation (fictional) holds USD 140m. It pays grants of 4.5% of the trailing three-year average value, runs on all-in costs of 0.70% a year, and expects 2.5% inflation in its grant costs. It has USD 14m of unfunded private fund commitments due over 24 months and USD 9m of annual outflows. Its last IPS dates from 2019 and says "target return 7%".

## Step 1: return requirement

Input file `required-return-input.json` (in this folder). Output of `python3 scripts/required_return.py examples/required-return-input.json`:

```
- Required geometric nominal return: 7.86%
- Additive shortcut (understates): 7.70%
- Arithmetic mean needed at 11.0% volatility: 8.47%
- Liquidity need (24 months of outflows plus unfunded commitments): 32,000,000
- Liquid within 30 days after a 25% stress haircut: 39,000,000
- Coverage: 1.22x
```

Finding: the 2019 target of 7% is about 0.9 percentage points below what spending, inflation and costs require. Holding the target would erode real value by roughly that amount a year if returns land on target.

## Step 2: risk tolerance (from board interviews, recorded as claims)

- Board members said they would hold through a 25% drawdown (claim, board workshop, 2026-11-12).
- Risk capacity: a 25% fall would cut the grant budget by about 8% under the smoothing rule (our calculation from the spending formula, 2026-11-20). The board accepted this.
- Risk budget proposed: portfolio volatility 10% to 12%.

## Step 3: decision points for the board

1. Close the return gap by (a) lowering spending to 4.0%, (b) raising the risk budget, or (c) accepting erosion. Recommendation: (a) phased over three years, because the risk budget is already at the top of what the board said it would tolerate.
2. Liquidity coverage at 1.22x is above 1.0x but below the 1.5x floor proposed. Recommendation: no new private commitments until coverage is above 1.5x, reviewed quarterly.

## Step 4: draft IPS extract

```
2. Return objective: CPI + 5.2% real, equivalent to 7.86% nominal geometric at 2.5% inflation and 0.70% costs, with spending at 4.5%.
   Board decision required on the spending path (see appendix A).
4. Liquidity: stress coverage ratio (liquid within 30 days after a 25% haircut / 24 months of outflows plus unfunded commitments) at least 1.5x.
   Current 1.22x (2026-11-30). New illiquid commitments paused until restored.
```

## Open questions

- Confirm grant cost inflation assumption with the finance director.
- Confirm whether the unfunded commitment figure includes recallable distributions.
