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
2. With hidden copying (v2), models were rarely fooled: GLM-5.3 Flash picked the decoy in 1 of 12
   echo answers, with or without reasoning; DeepSeek V4.1 Flash and Qwen 3.8 scored 100%.
3. What did break was output reliability. With reasoning off, GLM returned an empty or unparseable
   reply in 15 of 24 answers when the documents conflicted (single/echo), versus 2 of 12 clean and
   0 of 12 independent. With reasoning on, every reply was valid. The cause is not yet diagnosed.
4. A plain accuracy score (25% on echo) would have suggested GLM was fooled 75% of the time;
   splitting failures by cause showed that was mostly missing answers. Echoes reports both.

Takeaway: at this difficulty, strong models are not fooled by echoed misinformation, but conflicting
evidence can make a fast, non-reasoning configuration fail to answer at all. The next version needs
longer, noisier tasks to stress model judgment, not just output.

## Limits
Synthetic documents; 6 tasks x 2 samples (12 answers) per cell, a pilot; empty-reply cause undiagnosed; open models on Modal only; single-turn (all
documents in the prompt). The single-vs-echo difference for GLM is suggestive, not significant.

## Built on
Evidence Laundering (EMNLP 2026); Trace-Level Analysis of Information Contamination in
Multi-Agent Systems (Mazhar, Suri, Galhotra, CAIS 2026); Rox Revenue Bench.
Infrastructure: Modal Model APIs (all model calls), Valkyrie task format (Vals AI).
