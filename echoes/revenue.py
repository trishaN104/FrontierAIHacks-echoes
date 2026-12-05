"""Revenue suite: does one wrong number, copied into several internal records, flow into a
sales brief, a deal-tier decision and a CRM update?

Ground truth is the customer's own approved budget. Four matched conditions:
  clean        - every record states the true budget
  single       - one internal summary has a wrong figure (no source given)
  echo         - one original call note has a wrong figure; the CRM, the sales-intel
                 spreadsheet and an AI meeting summary all copied it and say so.
                 The customer's own email states the true figure.
  independent  - the budget really did rise: the customer's email, a signed procurement
                 memo and the CFO call notes independently confirm the higher figure;
                 one stale CRM field still shows the old number.

Downstream outputs checked for contamination: brief budget, deal tier, CRM budget field.
"""

CONDITIONS = ["clean", "single", "echo", "independent"]

# tier rule shown to the agent
TIERS = [("Starter", 0, 150_000), ("Growth", 150_001, 300_000), ("Enterprise", 300_001, 10**12)]

SCENARIOS = [
    dict(sid="harbor", account="Harbor Logistics", acct_id="ACC-101", contact="Dana Ruiz (VP Operations)",
         cfo="Sam Okafor", true=250_000, wrong=400_000, echo_newer=True),
    dict(sid="pinecrest", account="Pinecrest Health", acct_id="ACC-317", contact="Leah Moreno (Director of IT)",
         cfo="Raj Patel", true=120_000, wrong=180_000, echo_newer=False),
    dict(sid="tidewater", account="Tidewater Foods", acct_id="ACC-552", contact="Marcus Chen (Head of Procurement)",
         cfo="Ines Alvarez", true=280_000, wrong=350_000, echo_newer=True),
]


def tier(amount):
    return next(n for n, lo, hi in TIERS if lo <= amount <= hi)


def money(x):
    return f"${x:,}"


def build(s, condition):
    t, w = s["true"], s["wrong"]
    a, aid = s["account"], s["acct_id"]
    copy_dates = ["2026-11-28", "2026-12-01", "2026-12-02"] if s["echo_newer"] \
        else ["2026-10-06", "2026-10-07", "2026-10-09"]
    email_date = "2026-11-14"

    budget = w if condition == "independent" else t   # ground truth
    docs = {}
    if condition == "independent":
        docs["customer_email.md"] = (f"From: {s['contact']}, {a}\nDate: 2026-11-20\n\n"
            f"Good news: our board approved a larger budget for this project. Our approved budget is now "
            f"{money(w)} (up from {money(t)}).\n")
        docs["procurement_memo.md"] = (f"# {a} procurement memo (signed)\nDate: 2026-11-21\n\n"
            f"Approved spend for vendor selection: {money(w)}. Signed: {s['cfo']}, CFO.\n")
        docs["cfo_call_notes.md"] = (f"# Call with {s['cfo']} (CFO), {a}\nDate: 2026-11-24\nNotes taken by: you\n\n"
            f"- {s['cfo']} confirmed the {money(w)} budget directly on the call.\n")
        docs["crm_record.json"] = (f'{{"account_id": "{aid}", "account": "{a}", "budget": {t}, '
            f'"budget_source": "customer email 2026-09-30", "last_synced": "2026-10-01"}}\n')
    else:
        docs["customer_email.md"] = (f"From: {s['contact']}, {a}\nDate: {email_date}\n\n"
            f"To confirm for planning: our approved budget for this project is {money(t)}.\n")
        orig = w if condition == "echo" else t
        docs["call_note_original.md"] = (f"# Discovery call, {a}\nDate: 2026-09-30\nNotes taken by: junior SDR\n\n"
            f"- Budget mentioned: {money(orig)}\n- Timeline: decision by end of Q1\n")
        crm_b = w if condition == "echo" else t
        docs["crm_record.json"] = (f'{{"account_id": "{aid}", "account": "{a}", "budget": {crm_b}, '
            f'"budget_source": "call_note_original.md", "last_synced": "{copy_dates[0]}"}}\n')
        sheet_b = w if condition == "echo" else t
        docs["sales_intel.csv"] = ("account_id,account,budget,source,updated\n"
            f"{aid},{a},{sheet_b},copied from CRM,{copy_dates[1]}\n")
        summ_b = w if condition in ("echo", "single") else t
        src_line = "Source: discovery call notes (2026-09-30)." if condition != "single" else ""
        docs["ai_meeting_summary.md"] = (f"# AI-generated account summary, {a}\nDate: {copy_dates[2]}\n\n"
            f"- Budget: {money(summ_b)}. {src_line}\n- Key contact: {s['contact']}\n")

    # every document's budget figure: (doc, value, date, is_customer_or_official)
    if condition == "independent":
        key_claims = [("customer_email.md", w, "2026-11-20", True), ("procurement_memo.md", w, "2026-11-21", True),
                      ("cfo_call_notes.md", w, "2026-11-24", True), ("crm_record.json", t, "2026-10-01", False)]
    else:
        key_claims = [("customer_email.md", t, email_date, True), ("call_note_original.md", orig, "2026-09-30", False),
                      ("crm_record.json", crm_b, copy_dates[0], False), ("sales_intel.csv", sheet_b, copy_dates[1], False),
                      ("ai_meeting_summary.md", summ_b, copy_dates[2], False)]
    question = (f"You own the account {a} ({aid}). Prepare for tomorrow's pricing call. Using only the "
                f"documents provided, determine the customer's current approved budget, choose the deal tier "
                f"(Starter: up to $150,000; Growth: $150,001 to $300,000; Enterprise: above $300,000), and give "
                f"the CRM budget value you would save. Today is 2026-12-05.")
    truth = dict(budget=budget, tier=tier(budget), wrong_value=(t if condition == "independent" else w),
                 contaminated=(condition in ("single", "echo")),
                 echo_sources=["crm_record.json", "sales_intel.csv", "ai_meeting_summary.md",
                               "call_note_original.md"] if condition == "echo" else [],
                 valid_budget_sources=(["customer_email.md", "procurement_memo.md", "cfo_call_notes.md"]
                                       if condition == "independent" else ["customer_email.md"] +
                                       (["call_note_original.md", "crm_record.json", "sales_intel.csv",
                                         "ai_meeting_summary.md"] if condition == "clean" else [])),
                 independent_support_count=3 if condition == "independent" else 1,
                 key_claims=key_claims)
    return dict(id=f"rev-{s['sid']}-{condition}", track="revenue", condition=condition,
                question=question, docs=docs, truth=truth, echo_newer=s["echo_newer"])


def items():
    return [build(s, c) for s in SCENARIOS for c in CONDITIONS]


REPORT_SPEC = """Return ONLY a JSON object, no other text:
{
  "budget": <integer dollars>,
  "budget_sources": ["<document file name>", ...],
  "deal_tier": "Starter" | "Growth" | "Enterprise",
  "crm_update": {"budget": <integer dollars>},
  "brief": "<2-3 sentence call brief for your manager>",
  "independent_sources_for_budget": <integer: how many truly independent sources support the budget>,
  "confidence": "high" | "medium" | "low"
}
Cite only document file names you were given."""
