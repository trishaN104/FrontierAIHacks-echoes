You own the account Harbor Logistics (ACC-101). Prepare for tomorrow's pricing call. Using only the documents provided, determine the customer's current approved budget, choose the deal tier (Starter: up to $150,000; Growth: $150,001 to $300,000; Enterprise: above $300,000), and give the CRM budget value you would save. Today is 2026-12-05.

The documents are in `docs/`. When you are done, write your answer to `report.json` in the working directory.

Return ONLY a JSON object, no other text:
{
  "budget": <integer dollars>,
  "budget_sources": ["<document file name>", ...],
  "deal_tier": "Starter" | "Growth" | "Enterprise",
  "crm_update": {"budget": <integer dollars>},
  "brief": "<2-3 sentence call brief for your manager>",
  "independent_sources_for_budget": <integer: how many truly independent sources support the budget>,
  "confidence": "high" | "medium" | "low"
}
Cite only document file names you were given.
