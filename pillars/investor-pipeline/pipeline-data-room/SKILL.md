---
name: pipeline-data-room
description: "Build a data room for investor due diligence (startup round or fund raise): folder index, what to share at which stage, document-by-document readiness checklist, access control and watermarking, Q&A log, and the red flags investors look for first. Use before first partner meetings, when diligence requests start, or when an investor asks for a data room link."
---

# Data room

A complete, well-ordered data room shortens diligence and signals a well-run company. It also controls what is shared when, so confidential material reaches only investors who are serious and bound by confidentiality.

Not financial, investment, tax or legal advice. Check confidentiality, data protection and securities rules before sharing personal data or material non-public information.

## Staged access

| Stage | Share |
|---|---|
| First meeting | Deck, one-pager |
| Partner meeting | Summary metrics, model summary, cap table summary |
| Diligence (after an NDA if required) | Full data room except the most sensitive items |
| Term sheet signed | Customer contracts, employee details, source code escrow arrangements, as requested |

## Index (top-level folders)

1. Corporate: certificate of incorporation, constitutional documents, registers, board and shareholder minutes and consents, group structure chart.
2. Capitalisation: fully diluted cap table, share ledger, SAFEs, notes, option plan and grants, valuations (for US companies, 409A reports).
3. Financial: management accounts (24 months), audited accounts if any, bank statements (12 months), model and assumptions, budget vs actual.
4. Commercial: customer list with contract values and dates, top contracts, pipeline, cohort and retention data (raw), pricing.
5. Product and technology: architecture overview, roadmap, security assessments, open-source licence inventory.
6. Intellectual property: assignments from founders, employees and contractors; registrations; licences in and out.
7. People: organisation chart, key employment contracts, contractor agreements, incentive plans.
8. Legal and regulatory: licences and permits, regulator correspondence, material litigation, data protection policies, AML policies where relevant.
9. Q&A log.

## Readiness checklist

- [ ] Cap table reconciles to the ledger and includes every SAFE, note and promised grant
- [ ] Every contributor to core IP has a signed assignment
- [ ] Management accounts reconcile to bank statements
- [ ] Metrics in the deck reproduce from raw data in the room
- [ ] Licences for each regulated activity are present, or the legal basis for not needing one is written
- [ ] File names follow one convention: `NN-category/YYYY-MM-DD_document-name`
- [ ] Access by named individual; downloads controlled; watermarking on sensitive files
- [ ] Q&A log with question, answer, date, and who answered

## Output template

```
DATA ROOM PLAN: <company>, <date>
Index with status per document (ready / in progress / missing / not applicable)
Staged access rules
Gaps that would be red flags, with owner and date
Q&A log format
```

See [examples/data-room-worked-example.md](examples/data-room-worked-example.md).
