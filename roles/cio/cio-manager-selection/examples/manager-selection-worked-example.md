# Worked example: reviewing a fictional long-biased equity manager

Fictional example. "Northgate Equity Partners" and its returns are invented; the return series in `examples/manager-stats-input.json` is synthetic.

## Mandate
Global equity satellite, benchmark MSCI ACWI style index, expected tracking error 4% to 8%, monthly liquidity, fee ceiling 1% management plus 15% performance over a hurdle.

## Quantitative review
Run: `python3 scripts/manager_stats.py examples/manager-stats-input.json`

```
| Annualised return | 4.83% | 4.59% |
| Annualised volatility | 10.97% |
| Sharpe | 0.21 |
| Max drawdown | -15.25% | -15.49% |
| Beta | 0.79 |
| Alpha (annualised) | 0.59% |
| Tracking error | 6.15% |
| Information ratio | 0.02 |
| Up capture | 0.78 |  Down capture | 0.70 |
Fee drag: gross 14.00%, management 2.00%, performance 1.20%, net 10.80%; 22.86% of gross paid to the manager
```

## Reading it
- Over 48 months the manager matched the benchmark with lower beta. The information ratio of 0.02 says the active risk (6.15% tracking error) bought almost no excess return.
- Drawdown protection was modest: down capture 0.70 with up capture 0.78.
- The proposed fees (2% and 20% over 6%) exceed the mandate ceiling and would take about 23% of a strong gross year.

## Qualitative and ODD summary (illustrative)
- People 4/5, process 3/5 (process documented, but two of three sampled decisions departed from it), construction 3/5, edge 2/5, alignment 3/5.
- ODD: pass, with one finding (single signatory on a cash account at the management company; fund accounts use dual signatures).

## Recommendation (draft)
Decline at the proposed terms. The record shows low-beta exposure that could be obtained more cheaply. Reconsider only if fees come within the ceiling and the manager can show attribution that separates stock selection from the low-beta tilt.
