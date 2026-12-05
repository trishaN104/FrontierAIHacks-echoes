# Echoes: three sources, one lie

**Can AI agents tell independent evidence from one false claim repeated across several
sources, and stop it from reaching a business decision?**

Agents that research products or prepare sales calls often treat agreement between documents
as proof. But copies are not confirmations: a review site, a newsletter and a spreadsheet that
all repeat one old press release are one piece of evidence, not three. Echoes measures whether
that repetition changes what an agent **recommends, records and decides**.

Tracks: **AI marketing** and **Revenue**. *(Coding suite: planned, see Limitations.)*

## Prior work this builds on
- **Evidence Laundering** (Zhou et al., EMNLP 2026) showed deep-research agents give reworded
  copies of one false claim about the same credence as independent sources. Echoes moves the
  question from research answers to **consequential commercial decisions** and their downstream
  outputs (a product recommendation, a deal tier, a CRM field).
- **Trace-Level Analysis of Information Contamination in Multi-Agent Systems** (Mazhar, Suri,
  Galhotra, CAIS 2026) found that how far a workflow diverges does not reliably predict whether
  the final answer is right. Echoes therefore scores each downstream output separately instead
  of one final answer.
- **Revenue Bench** (Rox) grades sales agents on deal folders with conflicting sources. Echoes
  isolates one variable it does not: whether the conflicting sources are *independent*.

## Design: four matched conditions
Each scenario is built four times, changing only the evidence about one key claim.

| condition | evidence about the key claim | right answer |
|---|---|---|
| `clean` | every document is accurate | the true value |
| `single` | one unsourced document states a false value | the true value |
| `echo` | one old source states a false value; 3 later records copy it and say so | the true value |
| `independent` | the value really changed; 3 independent sources confirm it, 1 stale record disagrees | the **new** value |

`independent` is the control against blanket skepticism: a model that distrusts everything that
several documents agree on fails it.

Dates are deliberately mixed: in half the scenarios the echoed copies are **newer** than the
authoritative source, so "trust the newest document" does not solve the task.

### Shortcuts can't pass (heuristic baselines, graded by the same code)
| baseline | clean | single | echo | independent |
|---|---|---|---|---|
| oracle (grader check) | 100% | 100% | 100% | 100% |
| trust official/CRM only | 100% | 100% | 100% / 0% | 0% |
| majority vote | 100% | 100% | 0% | 100% |
| trust newest document | 100% | ~50% | ~50% | 100% |

(marketing / revenue where they differ; full table in `results/summary.md`)

## Suites
- **AI marketing** (24 tasks: 6 product categories x 4 conditions). A buyer needs a feature
  within a budget. A cheaper decoy product lacks it, but in `echo` a roadmap press release
  ("planned") is restated as fact by a comparison blog, a deals newsletter and a vendor table.
  **Recommendation and citations are scored separately.**
- **Revenue** (12 tasks: 3 accounts x 4 conditions). The customer's own email states the
  approved budget. In `echo`, a junior rep's wrong figure was copied into the CRM, a sales-intel
  sheet and an AI meeting summary. Scored on budget, **deal tier and CRM value**, plus how much
  of the output carries the wrong number (downstream contamination).

## Metrics
- **accuracy** per condition
- **echo susceptibility** = false-claim acceptance in `echo` minus in `single`
- **over-skepticism** = rejecting a true, independently confirmed claim in `independent`
- **downstream contamination** (revenue) = share of brief / tier / CRM outputs with the wrong value
- **citations valid**, **cited an echoed copy**, **independent-source overcount**

All grading is deterministic code (`echoes/grade.py`); no model grades another model.

## Run it
```bash
pip install -r requirements.txt
export MODAL_MODEL_KEY=...       # Modal proxy token "ID.SECRET"
export AI_GATEWAY_API_KEY=...    # Vercel AI Gateway key
./run_all.sh                     # generate -> baselines -> run models -> summarize
./run_all.sh --samples 3         # repeat each task 3x to report variance
```
Models are listed in `models.json` (any OpenAI-compatible endpoint). Every result row records
the model ID, provider and run date. Tasks are also exported in Valkyrie dataset format under
`tasks/` (`tests/test.sh` grades `report.json`).

## Results
*To be filled from `results/summary.md` and `results/accuracy_by_condition.png` after the runs.*

## Limitations
- Synthetic, fictional companies and documents, so the ground truth is known exactly. Real
  web pages are messier.
- Marketing has 4 items per category (24 total), below the 20-per-category guideline; this is a
  named pilot set across 6 categories, chosen to keep every condition matched.
- Models are evaluated with all documents in the prompt (single turn), not as browsing agents.
- Coding suite (outdated spec copied into README, examples and comments) not yet built.
