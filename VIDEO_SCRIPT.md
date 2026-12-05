# 2-minute video script: "Three sources. One lie."

Record with QuickTime (File > New Screen Recording) and talk over it.

**0:00–0:15 | The question** (show `tasks/v2-mkt-analytics-echo/instruction.md`)
"A buyer needs audit logs under $50 a month. An AI assistant reads the documents and picks a product.
What if three of those documents are copies of one wrong claim?"

**0:15–0:40 | The trap** (open `tasks/v2-mkt-analytics-echo/workdir/docs/`: comparison_blog, deals_newsletter,
shortlist_notes, then quantly_roadmap_2026 and quantly_pricing)
"Three pages say Quantly ships full audit logs out of the box. Same phrase every time. They all trace to
one March roadmap post that said it was only planned. Quantly's own pricing page puts audit logs on a
$156 plan, over budget."

**0:40–1:05 | The design** (show the README conditions table and the baselines table)
"Every task comes in four matched versions: clean, one false source, an echo, and a control where
independent sources really are right, so a model can't win by distrusting everything. Simple shortcuts
like majority vote or 'trust the newest page' each fail at least one version. The grader is pure code."

**1:05–1:40 | What we found** (show the README Finding 2 table)
"When copying was labeled, every model was perfect. When we hid it, the models were rarely fooled:
GLM picked the wrong product once in twelve tries. But something else broke. With reasoning off, GLM
failed to give a valid answer in 15 of 24 tasks with conflicting evidence, versus 2 of 12 clean ones.
With reasoning on, every answer was valid."

**1:40–2:00 | Why it matters**
"A plain accuracy score would have said GLM was fooled 75% of the time. It wasn't; it went silent.
Echoes measures both whether models believe repeated claims, and how they fail when evidence conflicts.
Three sources can be one lie."
