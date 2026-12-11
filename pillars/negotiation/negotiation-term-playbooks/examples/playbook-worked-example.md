# Worked example: founder markup position on a fictional Series A

Fictional example. Company, fund and numbers are invented.

| Term | Their draft | Our ask | Fallback | Trade | Owner |
|---|---|---|---|---|---|
| Valuation and pool | USD 36m pre, 18% post pool in pre | USD 36m pre, 12% pool sized to hiring plan | 14% with a true-up returning unused shares at the next round | Accept their information rights as drafted | CEO |
| Liquidation preference | 1x participating, uncapped | 1x non-participating | Participation capped at 2x | Accept a USD 34m pre-money if non-participating | CEO |
| Board | 2 founders, 2 investors | 2 founders, 1 investor, 1 independent agreed by both | 2-1 now, independent added within 12 months | Lead gets the right to approve the independent | CEO |
| Protective provisions | Includes annual budget approval | Series-level matters only | Debt threshold USD 1m | | Counsel |
| Founder vesting | Re-vest 4 years from close | 40% vested at signing, 3 years for the rest, double trigger 100% | 25% vested, double trigger 50% | | Counsel |
| No-shop | 60 days | 30 days | 45 days | | Counsel |
| Adviser fees | 2% of all capital raised, 12 month tail on any introduced investor, USD 15k monthly retainer not credited | 2% of introduced capital only, 6 month tail on a named list, retainer credited against success fee, expenses capped at USD 10k | 2% of introduced capital, 12 month tail on a named list, retainer credited at 50%, expenses capped at USD 20k | Accept a USD 25k minimum fee on the first closing | CEO |

Priority order: preference, pool, board. Valuation is the trade currency.

Proceeds check before sending (with `offer_compare.py`): moving from 1x participating uncapped to 1x non-participating at USD 34m pre-money increases proceeds to common at a USD 80m exit; confirm the figure with the actual cap table before using it in the conversation.
