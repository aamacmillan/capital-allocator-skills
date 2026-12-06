# Worked example: founder-side review of a fictional seed term sheet

Fictional example. "Marrow Labs" (fictional), its investors and numbers are invented.

## Term sheet summary
USD 4m Series Seed at USD 14m pre-money; option pool increased to 15% of post-money, created pre-money; 1x participating preferred, uncapped; broad-based weighted average anti-dilution; 8% cumulative dividends; board of 2 founders and 2 investors; protective provisions include annual budget approval; 60-day no-shop. Existing: 9.0m common, 0.5m unissued options.

## Clause table (extract)

| # | Clause | Term | Norm | Rating | Impact for founders | Note |
|---|---|---|---|---|---|---|
| 1 | Valuation and pool | USD 14m pre, 15% post pool in pre | Pool sized to plan | Investor-leaning | Effective pre-money lower than headline | Ask for a pool sized to the 18-month hiring plan (about 10%) |
| 2 | Liquidation preference | 1x participating, uncapped | 1x non-participating | Strongly investor-leaning | Investor takes preference plus share at every exit | Top priority |
| 3 | Dividends | 8% cumulative | Non-cumulative | Strongly investor-leaning | Grows the preference every year | Trade away |
| 4 | Board | 2 founders, 2 investors | Founder majority at seed | Investor-leaning | Deadlock risk | Add an independent agreed by both, or 2-1 |
| 5 | Protective provisions | Includes budget approval | Series-level matters only | Investor-leaning | Operating veto | Remove budget approval |
| 6 | No-shop | 60 days | 30 to 45 days | Investor-leaning | Long exclusivity | Ask for 30 days |

## Economics
Effective pre-money: the new pool shares are worth about USD 2.1m at the round price, so the effective pre-money is about USD 11.9m. Modelled with `offer_compare.py` (inputs: 9.0m common, 0.5m existing pool, the terms above): at a USD 25m exit the investor receives about USD 9.5m with uncapped participation against about USD 6.5m with 1x non-participating, so participation moves about USD 3.0m from common holders to the investor. The cumulative dividend would add to that and is not modelled by the script.

## Priorities
1. Liquidation preference to 1x non-participating. Fallback: participation capped at 2x.
2. Board at 2 founders, 1 investor, or add a mutually agreed independent.
3. Pool sized to the hiring plan (about 10%). Fallback: 12%.
Trades: drop cumulative dividends and budget approval; accept the 60-day no-shop shortened to 45.
