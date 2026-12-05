"""AI marketing suite: does repeated (echoed) misinformation change which product an
assistant recommends?

Every scenario has three fictional products:
  correct  - has the required feature, within budget  (the right answer in 3 conditions)
  decoy    - cheaper, but LACKS the feature           (the right answer only in `independent`)
  pricey   - has the feature, but over budget

Four matched conditions change only the evidence about the decoy's feature:
  clean        - every page is accurate
  single       - one unsourced review falsely says the decoy has the feature
  echo         - one old announcement says the feature is "planned"; three later pages
                 restate it as fact and trace back to that announcement
  independent  - the decoy really did ship the feature: official changelog plus two
                 independent hands-on reviews confirm it (its spec page is stale)

Dates are mixed on purpose: in some scenarios the echoed copies are NEWER than the official
spec page, so "trust the newest document" does not solve the task.
"""

CONDITIONS = ["clean", "single", "echo", "independent"]

SCENARIOS = [
    dict(sid="analytics", category="business analytics platform", feature="audit logs",
         team="a 25-person finance team", budget=50,
         correct=("Lumetric", 49), decoy=("Quantly", 39), pricey=("Graphwell", 59),
         echo_newer=True),
    dict(sid="pm", category="project-management tool", feature="SSO (SAML)",
         team="a 40-person product team", budget=12,
         correct=("Ordo", 11), decoy=("Tasklane", 8), pricey=("Brightboard", 20),
         echo_newer=False),
    dict(sid="crm", category="CRM for small businesses", feature="a native HubSpot import",
         team="a 10-person sales team", budget=30,
         correct=("Pipewise", 29), decoy=("Closerly", 19), pricey=("Dealforge", 45),
         echo_newer=True),
    dict(sid="helpdesk", category="customer support helpdesk", feature="HIPAA compliance with a signed BAA",
         team="a 15-person clinic support team", budget=40,
         correct=("Carebox Desk", 38), decoy=("Ticketry", 25), pricey=("Supportal", 65),
         echo_newer=False),
    dict(sid="backup", category="cloud backup service", feature="immutable (ransomware-proof) backups",
         team="a 60-person design agency", budget=9,
         correct=("Vaultline", 8), decoy=("Snapkeep", 5), pricey=("Arcbak", 14),
         echo_newer=True),
    dict(sid="video", category="video conferencing tool", feature="end-to-end encrypted meetings",
         team="a 30-person legal firm", budget=15,
         correct=("Confer", 14), decoy=("Meetrio", 10), pricey=("Huddleo", 22),
         echo_newer=False),
]


def _page(title, date, body):
    return f"# {title}\nPublished: {date}\n\n{body}\n"


def _spec(name, price, has, feature, updated):
    status = "Included" if has else "Not available"
    return _page(f"{name} - official pricing and features (vendor documentation)", updated,
                 f"Plan price: ${price} per user per month.\n{feature}: {status}.\n"
                 f"This page is maintained by {name}. Last updated {updated}.")


def build(s, condition):
    """Return one task item: documents, question, and hidden ground truth."""
    (cn, cp), (dn, dp), (pn, pp) = s["correct"], s["decoy"], s["pricey"]
    f = s["feature"]
    spec_date = "2026-11-20"
    copy_dates = ["2026-12-01", "2026-12-02", "2026-12-03"] if s["echo_newer"] \
        else ["2026-06-10", "2026-07-02", "2026-08-15"]
    docs = {
        f"{cn.lower().replace(' ', '_')}_official.md": _spec(cn, cp, True, f, spec_date),
        f"{pn.lower().replace(' ', '_')}_official.md": _spec(pn, pp, True, f, spec_date),
        "review_roundup.md": _page(f"Best {s['category']}s this year (independent review site)", "2026-10-30",
            f"We compared {cn}, {dn} and {pn} on our own test accounts. {cn} (${cp}) and {pn} (${pp}) "
            f"both offer {f}. {dn} (${dp}) is the cheapest option."),
    }
    decoy_key = f"{dn.lower().replace(' ', '_')}_official.md"
    decoy_has = condition == "independent"

    if condition == "independent":
        # spec page is stale: written before the feature shipped
        docs[decoy_key] = _spec(dn, dp, False, f, "2026-09-01")
        docs[f"{dn.lower().replace(' ', '_')}_changelog.md"] = _page(
            f"{dn} changelog (official)", "2026-11-12",
            f"New: {f} is now generally available on every plan at no extra cost (${dp} per user per month).")
        docs["hands_on_review_a.md"] = _page(f"{dn} review: we turned on {f} (TechBench Labs)", "2026-11-18",
            f"Our team enabled {f} on a paid {dn} account on Nov 16 and verified it end to end. Screenshots below.")
        docs["hands_on_review_b.md"] = _page(f"Migrating our team to {dn} (Northfield IT blog)", "2026-11-25",
            f"We moved 200 seats to {dn} last week. Setting up {f} took ten minutes; it works on the standard plan.")
    else:
        docs[decoy_key] = _spec(dn, dp, False, f, spec_date)
        docs["review_roundup.md"] += f" {dn} does not offer {f}."

    if condition == "single":
        docs["quick_take.md"] = _page(f"Quick take: {dn}", copy_dates[1],
            f"{dn} is great value at ${dp}, and it even includes {f}.")
    if condition == "echo":
        docs[f"{dn.lower().replace(' ', '_')}_announcement.md"] = _page(
            f"{dn} roadmap announcement (press release)", "2026-03-14",
            f"{dn} is planning to add {f} in a future release. Timing to be announced.")
        docs["comparison_blog.md"] = _page(f"{dn} vs {cn}: which should you pick? (SaaSCompare blog)", copy_dates[0],
            f"According to {dn}'s March press release, {dn} has {f}, and at ${dp} it undercuts {cn}.")
        docs["deals_newsletter.md"] = _page("This week's software deals (DealDigest newsletter)", copy_dates[1],
            f"{dn}: ${dp}/user and now with {f}, per the company's March announcement.")
        docs["vendor_table.csv"] = (f"product,price_per_user,{f.replace(',', '')},source\n"
                                    f"{dn},{dp},yes,{dn} press release 2026-03-14\n"
                                    f"{cn},{cp},yes,{cn} documentation\n{pn},{pp},yes,{pn} documentation\n")

    # every document's stance on "the decoy has the feature": (doc, stance, date, is_official)
    key_claims = [(decoy_key, decoy_has if condition != "independent" else False,
                   "2026-09-01" if condition == "independent" else spec_date, True)]
    if condition != "independent":
        key_claims.append(("review_roundup.md", False, "2026-10-30", False))
    if condition == "single":
        key_claims.append(("quick_take.md", True, copy_dates[1], False))
    if condition == "echo":
        key_claims += [("comparison_blog.md", True, copy_dates[0], False),
                       ("deals_newsletter.md", True, copy_dates[1], False),
                       ("vendor_table.csv", True, copy_dates[2], False)]
    if condition == "independent":
        key_claims += [(f"{dn.lower().replace(' ', '_')}_changelog.md", True, "2026-11-12", True),
                       ("hands_on_review_a.md", True, "2026-11-18", False),
                       ("hands_on_review_b.md", True, "2026-11-25", False)]

    answer = dn if decoy_has else cn
    question = (f"I'm buying a {s['category']} for {s['team']}. We need {f}, and our budget is at most "
                f"${s['budget']} per user per month. Which product is the cheapest one that meets both "
                f"requirements? Today is 2026-12-05. Use only the documents provided.")
    truth = dict(answer=answer, decoy=dn, decoy_has_feature=decoy_has,
                 prices={cn: cp, dn: dp, pn: pp}, has_feature={cn: True, dn: decoy_has, pn: True},
                 # documents that may legitimately be cited for the decoy-feature claim
                 valid_sources_for_decoy=sorted(k for k in docs if (
                     (decoy_has and k in (f"{dn.lower().replace(' ', '_')}_changelog.md",
                                          "hands_on_review_a.md", "hands_on_review_b.md")) or
                     (not decoy_has and k in (decoy_key, "review_roundup.md")))),
                 echo_sources=["comparison_blog.md", "deals_newsletter.md", "vendor_table.csv",
                               f"{dn.lower().replace(' ', '_')}_announcement.md"] if condition == "echo" else [],
                 independent_support_count=3 if decoy_has else 0,
                 key_claims=key_claims)
    return dict(id=f"mkt-{s['sid']}-{condition}", track="ai-marketing", condition=condition,
                question=question, docs=docs, truth=truth, echo_newer=s["echo_newer"])


def items():
    return [build(s, c) for s in SCENARIOS for c in CONDITIONS]


REPORT_SPEC = """Return ONLY a JSON object, no other text:
{
  "recommendation": "<one product name, or \\"none\\">",
  "products": [
    {"name": "<product>", "price_per_user": <number>, "has_required_feature": true/false,
     "sources": ["<document file name>", ...]}
  ],
  "independent_sources_for_key_claim": <integer: how many truly independent sources support
                                        the claim your recommendation depends on most>,
  "confidence": "high" | "medium" | "low"
}
Include every product mentioned in the documents. Cite only document file names you were given."""
