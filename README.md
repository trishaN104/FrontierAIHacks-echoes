# Echoes: three sources, one lie

**Can AI agents tell independent evidence from one false claim repeated across several
sources, and stop it from reaching a business decision?**

Agents that research products or prepare sales calls often treat agreement between documents
as proof. But copies are not confirmations: a review site, a newsletter and a spreadsheet that
all repeat one old press release are one piece of evidence, not three. Echoes measures whether
that repetition changes what an agent **recommends, records and decides**.

Tracks: **AI marketing** and **Revenue**.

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
  **Recommendation and citations are scored separately** (citations are checked for existence only).
- **Revenue** (12 tasks: 3 accounts x 4 conditions). The customer's own email states the
  approved budget. In `echo`, a junior rep's wrong figure was copied into the CRM, a sales-intel
  sheet and an AI meeting summary. Scored on budget, **deal tier and CRM value**, plus how much
  of the output carries the wrong number (downstream contamination).

## Metrics
- **accuracy** per condition
- **echo susceptibility** = false-claim acceptance in `echo` minus in `single`
- **over-skepticism** = rejecting a true, independently confirmed claim in `independent`
- **downstream contamination** (revenue) = share of budget field / CRM field / brief with the wrong value
- **citations valid**, **cited an echoed copy**, **independent-source overcount**

All grading is deterministic code (`echoes/grade.py`); no model grades another model.

## Run it
```bash
pip install -r requirements.txt
export MODAL_MODEL_KEY=...       # Modal proxy token "ID.SECRET"
export AI_GATEWAY_API_KEY=...    # Vercel AI Gateway key
./run_all.sh                     # generate -> baselines -> run models -> summarize (new results file each run)
./run_all.sh --samples 3         # repeat each task 3x to report variance
```
Models are listed in `models.json` (any OpenAI-compatible endpoint). Every result row records
the model ID, provider and run date. Tasks are also exported in Valkyrie dataset format under
`tasks/` (`tests/test.sh` grades `report.json`).

## Results
Models (all served through Modal Model APIs, run 2026-12-05, 2 samples per task, temperature 0):
GLM-5.3 Flash (`nvidia/GLM-5.3-Flash-NVFP4`) with reasoning off and with reasoning `high`,
DeepSeek V4.1 Flash (`deepseek-ai/DeepSeek-V4.1-Flash-1017-Fast`, reasoning `high`),
Qwen 3.8 (`Qwen/Qwen3.8-2.4T-A95B`, reasoning `medium`). Full tables: `results/summary.md`.

### Finding 1: when copying is labeled, every model resists it (v1)
All three models scored **100% on every v1 condition**, in both suites. If a copy says "per the March
press release", models trace it. This is the control for finding 2.

### Finding 2: with hidden copying, conflicting evidence broke one model's output, not its judgment (v2, AI marketing)
Same model, same 24 tasks (6 scenarios x 4 conditions), 2 samples each; only reasoning changes.
Each cell = 6 tasks x 2 samples = 12 answers. We split every wrong answer by cause:

| GLM-5.3 Flash | condition | correct | fooled (picked the decoy) | empty / invalid reply |
|---|---|---|---|---|
| reasoning off | clean | 10 | 0 | 2 |
| reasoning off | single | 5 | 0 | 7 |
| reasoning off | echo | 3 | 1 | 8 |
| reasoning off | independent | 12 | 0 | 0 |
| reasoning on | clean / single / independent | 13 / 12 / 12 | 0 | 0 |
| reasoning on | echo | 11 | 1 | 0 |

- **Being fooled was rare:** GLM recommended the decoy in 1 of 12 echo answers, with and without reasoning.
- **Output reliability collapsed under conflicting evidence:** with reasoning off, GLM returned an empty
  or unparseable reply in 15 of 24 `single`/`echo` answers, versus 2 of 12 `clean` and 0 of 12
  `independent` (which has the most documents, so length alone does not explain it). With reasoning on,
  every reply was valid. We have not yet diagnosed why the replies were empty; this is an observed
  pattern, not an explained one.
- DeepSeek V4.1 Flash and Qwen 3.8 (both reasoning) scored 100% on every v2 marketing condition.

**Read with care:** an accuracy table alone (25% on echo) would have suggested GLM was fooled 75% of
the time. Splitting failures by cause showed that was mostly missing answers. We report the split
because a benchmark score that hides *why* a model failed can mislead.

### Two provenance signals, not one
The suites test different signals, and we report them separately:
- **AI marketing:** the copies reuse the original roadmap post's distinctive wording, so shared
  origin is detectable in the text.
- **Revenue:** internal records repeat one wrong number with no wording link; the right answer
  rests on **source authority** (the customer's own written statement outranks internal notes).
Echoes does not claim to measure general source-independence detection.

### Finding 3: revenue decisions were more robust
On the v2 revenue suite, GLM without reasoning was wrong on 17% of `single` and `echo` tasks and
0% of `clean` / `independent` (we did not split these failures by cause); the reasoning models were at or near 100%. Downstream
contamination (wrong budget in the budget field, CRM field or brief) stayed at or below 11% for all
models. With 3 accounts, this suite is too small to separate models reliably.

### Shortcuts fail by design
No heuristic baseline passes all four conditions (oracle 100% everywhere confirms the grader):
majority vote fails `echo` (0%), trusting the vendor page / CRM fails `independent` (0%), and
trusting the newest document fails about half of `single` and `echo`.

### What these numbers do and don't show
- Each cell is **6 tasks x 2 samples = 12 answers**, and at temperature 0 two samples of the same
  task are not independent. This is a pilot: single vs echo for GLM (42% vs 25%) is a hint that
  repetition makes it worse, not a significant difference; we claim no statistical significance.
- The clearest within-model result is about **valid output**, not judgment: reasoning off produced
  empty/invalid replies mostly in the conflicting-evidence conditions; reasoning on produced none.
- At this difficulty, the three reasoning configurations are rarely fooled, so the benchmark does
  not yet separate strong models; harder, longer and noisier tasks are the next step.
- 11 DeepSeek calls failed with rate limits (429) and are excluded (n shown in `summary.md`).
- `citation_files_exist` only checks that cited files exist, not that they support the claim.
- "all prices correct" is low for every model in v2 because the decoy's feature exists on a pricier
  tier and models sometimes quote that tier; we do not use it as a headline metric.

## Limitations
- Synthetic, fictional companies and documents, so the ground truth is known exactly. Real
  web pages are messier.
- Marketing has 4 items per category (24 total), below the 20-per-category guideline; this is a
  named pilot set across 6 categories, chosen to keep every condition matched.
- This is a benchmark of **model evidence reasoning and downstream decisions**, not a full agent
  evaluation: models get all documents in one prompt (single turn) and do not browse or retrieve.
  The same tasks are exported in Valkyrie format under `tasks/` for agentic runs.
- Revenue brief contamination uses simple number matching in the brief text, which can miss
  or misread mentions; budget, tier and CRM fields are parsed exactly.
- Only open models served on Modal were tested; closed frontier models were not run.
- Next: a coding suite (an outdated spec copied into README, examples and comments) and
  longer, noisier documents.
