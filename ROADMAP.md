# Roadmap

## v0.1 (this release)

- `roles/cio`, `roles/vc`
- `pillars/investor-pipeline`, `pillars/negotiation`
- `shared/gulf-regulatory-routes`

## Planned

These are not built yet. Each will follow the same pattern: an orchestrator, sub-skills with worked examples, deterministic scripts with tests for the maths, and disclaimers.

### roles/fund-manager-gp (planned)
- Fund formation and structure choice
- LP fundraising (reusing the investor-pipeline pillar)
- Portfolio construction and reserves (extending `vc-follow-on-decisions`)
- Fund economics: management fee, carry waterfall, GP commitment
- LP reporting

### roles/wealth-family-office (planned)
- Family investment policy and governance
- Liquidity planning across generations
- Direct investing and co-investment process
- Manager oversight (reusing `cio-manager-selection`)

### roles/hedge-fund (planned; analysis only)
- Research process and idea documentation
- Risk and exposure review
- Performance attribution
- Scope limit: analysis only. No trade execution, order placement or investment advice.

## Other candidates

- More jurisdictions in `shared/` (for example Saudi Arabia, the UK and Singapore)
- A test fixture set for the lint tool covering more failure cases
