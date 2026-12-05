# Echoes: three sources, one lie (submission write-up draft)

**Tracks:** AI marketing (Profound), Revenue (Rox)

## What we measured
Agents that recommend products or prepare sales calls often treat agreement between documents as
proof. But three pages repeating one old press release are one piece of evidence, not three.
Echoes asks: does repeated, unsourced misinformation change what a model recommends or records,
and can it still use genuinely independent confirmation?

## How
Each scenario is built four times, changing only the evidence about one key claim: `clean` (all
accurate), `single` (one unsourced false claim), `echo` (one old claim repeated by three later
documents), and `independent` (the claim became true and three independent sources confirm it,
against one stale record). `independent` guards against rewarding blanket skepticism, and mixed
dates stop "trust the newest document" from working. We built two versions: v1 labels the copying
("per the March press release"); v2 hides it, so only shared wording links the copies.

72 tasks (48 AI marketing across 6 product categories, 24 revenue across 3 accounts). Grading is
deterministic code against a hidden ground truth; recommendations and citations are scored
separately. Heuristic baselines (majority vote, newest document, vendor-page-only) each fail at
least one condition; an oracle scores 100%.

## Findings
1. With labeled copying (v1), all three models scored 100% everywhere.
2. With hidden copying (v2), GLM-5.3 Flash without reasoning recommended the wrong product in 75%
   of echo tasks (25% correct, vs 83% on clean and 100% on independent). The same model with
   reasoning on scored 92% on echo. DeepSeek V4.1 Flash and Qwen 3.8 (reasoning) scored 100%.
3. Revenue decisions were more robust: at most 17% wrong for GLM without reasoning.

Takeaway: in these tasks, the failure is not that models can't detect copied claims; it's that a
model answering directly, without reasoning, takes repetition at face value. That matters for
low-latency assistants that skip reasoning to save cost.

## Limits
Synthetic documents; 6 tasks x 2 samples (12 answers) per cell, a pilot; open models on Modal only; single-turn (all
documents in the prompt). The single-vs-echo difference for GLM is suggestive, not significant.

## Built on
Evidence Laundering (EMNLP 2026); Trace-Level Analysis of Information Contamination in
Multi-Agent Systems (Mazhar, Suri, Galhotra, CAIS 2026); Rox Revenue Bench.
Infrastructure: Modal Model APIs (all model calls), Valkyrie task format (Vals AI).
