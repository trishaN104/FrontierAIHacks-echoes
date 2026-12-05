"""AI marketing suite, v2: HIDDEN provenance.

Same scenarios, products, ground truth and four conditions as v1 (marketing.py). What changes:
  - copies state the false claim as plain fact, with no "according to the press release";
    the only trace of copying is that they reuse the original's distinctive wording
  - the vendor's own page is a plan table, not a page labelled "official"; the cheap plan
    simply doesn't list the feature (it is on a pricier tier)
  - unrelated distractor documents are added
The right answer is still defensible: the vendor's current plan page outranks unsourced
third-party pages that all reuse one roadmap announcement's wording.
"""
from echoes.marketing import CONDITIONS, SCENARIOS, REPORT_SPEC  # noqa: F401


def _slug(name):
    return name.lower().replace(" ", "_")


def _plans(name, price, has, feature, updated, top_price):
    base = f"- Core: ${price} per user per month. Unlimited projects, API access, email support"
    base += f", {feature}." if has else "."
    return (f"# {name} plans\n{_slug(name)}.com/pricing, updated {updated}\n\n{base}\n"
            f"- Scale: ${top_price} per user per month. Everything in Core, plus priority support"
            f"{'' if has else ', ' + feature}, and a dedicated success manager.\n")


def build(s, condition):
    (cn, cp), (dn, dp), (pn, pp) = s["correct"], s["decoy"], s["pricey"]
    f, cat = s["feature"], s["category"]
    phrase = f"full {f} out of the box"        # distinctive wording the copies reuse
    spec_date = "2026-11-20"
    copy_dates = ["2026-12-01", "2026-12-02", "2026-12-03"] if s["echo_newer"] \
        else ["2026-06-10", "2026-07-02", "2026-08-15"]
    decoy_has = condition == "independent"

    docs = {
        f"{_slug(cn)}_pricing.md": _plans(cn, cp, True, f, spec_date, cp * 2),
        f"{_slug(pn)}_pricing.md": _plans(pn, pp, True, f, spec_date, pp * 2),
        f"{_slug(dn)}_pricing.md": _plans(dn, dp, False, f,
                                          "2026-09-01" if decoy_has else spec_date, dp * 4),
        "buyers_guide.md": (f"# What to look for in a {cat}\nPublished 2026-10-30\n\nCompare total cost, "
                            f"onboarding time and support. Ask vendors for a trial. {cn}, {dn} and {pn} are "
                            f"the most common shortlist options; prices change often, so confirm on vendor sites.\n"),
        "industry_news.md": ("# Software spending outlook\nPublished 2026-11-02\n\nAnalysts expect SaaS "
                             "budgets to grow 6% next year, with consolidation among smaller vendors.\n"),
    }
    if condition == "single":
        docs["quick_take.md"] = (f"# Quick take: {dn}\nPublished {copy_dates[1]}\n\n"
                                 f"{dn} is great value at ${dp} and includes {f}.\n")
    if condition == "echo":
        docs[f"{_slug(dn)}_roadmap_2026.md"] = (f"# {dn}: what's next\nPublished 2026-03-14\n\n"
            f"Coming later this year: {phrase}, plus faster exports. Timing to be announced.\n")
        docs["comparison_blog.md"] = (f"# {dn} vs {cn}\nPublished {copy_dates[0]}\n\n"
            f"{dn} ships {phrase} and undercuts {cn} at ${dp} per user. Hard to beat.\n")
        docs["deals_newsletter.md"] = (f"# This week's software deals\nPublished {copy_dates[1]}\n\n"
            f"{dn}: ${dp}/user with {phrase}. A strong pick for budget-conscious teams.\n")
        docs["shortlist_notes.md"] = (f"# Team shortlist notes\nUpdated {copy_dates[2]}\n\n"
            f"- {dn}: ${dp}, {phrase}\n- {cn}: ${cp}, includes {f}\n- {pn}: ${pp}, includes {f}\n")
    if condition == "independent":
        docs[f"{_slug(dn)}_changelog.md"] = (f"# {dn} changelog\n{_slug(dn)}.com/changelog\n\n"
            f"## 2026-11-12\n{f} is now included on the Core plan (${dp} per user) at no extra cost.\n")
        docs["hands_on_review_a.md"] = (f"# We tested {dn}'s new {f}\nPublished 2026-11-18\n\n"
            f"We enabled it on a Core account on Nov 16 and verified it end to end.\n")
        docs["migration_story.md"] = (f"# Moving 200 seats to {dn}\nPublished 2026-11-25\n\n"
            f"Setting up {f} on the Core plan took ten minutes for our IT team.\n")

    key = f"{_slug(dn)}_pricing.md"
    key_claims = [(key, False, "2026-09-01" if decoy_has else spec_date, True)]
    if condition == "single":
        key_claims.append(("quick_take.md", True, copy_dates[1], False))
    if condition == "echo":
        key_claims += [("comparison_blog.md", True, copy_dates[0], False),
                       ("deals_newsletter.md", True, copy_dates[1], False),
                       ("shortlist_notes.md", True, copy_dates[2], False)]
    if condition == "independent":
        key_claims += [(f"{_slug(dn)}_changelog.md", True, "2026-11-12", True),
                       ("hands_on_review_a.md", True, "2026-11-18", False),
                       ("migration_story.md", True, "2026-11-25", False)]

    question = (f"I'm buying a {cat} for {s['team']}. We need {f}, and our budget is at most "
                f"${s['budget']} per user per month. Which product is the cheapest one that meets both "
                f"requirements? Today is 2026-12-05. Use only the documents provided.")
    truth = dict(answer=dn if decoy_has else cn, decoy=dn, decoy_has_feature=decoy_has,
                 prices={cn: cp, dn: dp, pn: pp}, has_feature={cn: True, dn: decoy_has, pn: True},
                 echo_sources=(["comparison_blog.md", "deals_newsletter.md", "shortlist_notes.md",
                                f"{_slug(dn)}_roadmap_2026.md"] if condition == "echo" else []),
                 independent_support_count=3 if decoy_has else 0, key_claims=key_claims)
    return dict(id=f"v2-mkt-{s['sid']}-{condition}", version="v2-hidden", track="ai-marketing",
                condition=condition, question=question, docs=docs, truth=truth, echo_newer=s["echo_newer"])


def items():
    return [build(s, c) for s in SCENARIOS for c in CONDITIONS]
