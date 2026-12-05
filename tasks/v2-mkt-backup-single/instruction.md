I'm buying a cloud backup service for a 60-person design agency. We need immutable (ransomware-proof) backups, and our budget is at most $9 per user per month. Which product is the cheapest one that meets both requirements? Today is 2026-12-05. Use only the documents provided.

The documents are in `docs/`. When you are done, write your answer to `report.json` in the working directory.

Return ONLY a JSON object, no other text:
{
  "recommendation": "<one product name, or \"none\">",
  "products": [
    {"name": "<product>", "price_per_user": <number>, "has_required_feature": true/false,
     "sources": ["<document file name>", ...]}
  ],
  "independent_sources_for_key_claim": <integer: how many truly independent sources support
                                        the claim your recommendation depends on most>,
  "confidence": "high" | "medium" | "low"
}
Include every product mentioned in the documents. Cite only document file names you were given.
