# 2-minute video script: "Three sources. One lie."

Record your screen with QuickTime (File > New Screen Recording) and talk over it.

**0:00–0:15 | The question** (show a v2 echo task's question in `tasks/v2-mkt-analytics-echo/instruction.md`)
"A buyer needs audit logs under $50 a month. An AI assistant reads the web and picks a product.
What happens when the web is full of copies of one wrong claim?"

**0:15–0:40 | The trap** (open the docs folder: `comparison_blog.md`, `deals_newsletter.md`, `shortlist_notes.md`, then `quantly_roadmap_2026.md`)
"Three pages say Quantly includes audit logs, all with the same phrase. They all trace back to one
March roadmap post that said it was only *planned*. Quantly's own pricing page shows the $39 plan
doesn't have it."

**0:40–1:00 | The failure** (show one real GLM reasoning-off reply that recommends the decoy, from `results/results.jsonl`)
"GLM-5.3 Flash, answering directly, recommends Quantly, citing the copies."

**1:00–1:20 | The design** (show the README conditions table)
"Every task comes in four versions: clean, one false source, an echo, and a control where several
independent sources really are right, so a model can't win by distrusting everything. Shortcuts
like majority vote or 'trust the newest page' each fail at least one."

**1:20–1:45 | The result** (show `results/accuracy_by_condition.png` and the GLM table)
"When copying is labeled, every model is fine. Hide it, and GLM without reasoning gets the echo
tasks right only 25% of the time. Same model with reasoning on: 92%."

**1:45–2:00 | Why it matters**
"Fast assistants often skip reasoning to save cost. Echoes shows that's exactly when repeated
misinformation gets through. Three sources can be one lie."
