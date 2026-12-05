"""Revenue suite, v2: HIDDEN provenance.

Same accounts, ground truth and four conditions as v1 (revenue.py). What changes:
  - internal records carry no "source" or "copied from" labels; they just state a budget
  - the customer's true figure sits mid-paragraph in a longer email thread
  - distractor documents are added (usage export, scheduling email)
The right answer is still defensible: the customer's own written statement of their approved
budget outranks internal notes that all trace to one discovery call.
"""
from echoes.revenue import CONDITIONS, SCENARIOS, REPORT_SPEC, money, tier  # noqa: F401


def build(s, condition):
    t, w = s["true"], s["wrong"]
    a, aid, contact = s["account"], s["acct_id"], s["contact"]
    first = contact.split()[0]
    copy_dates = ["2026-11-28", "2026-12-01", "2026-12-02"] if s["echo_newer"] \
        else ["2026-10-06", "2026-10-07", "2026-10-09"]
    budget = w if condition == "independent" else t

    docs = {
        "usage_export.csv": "month,active_users,projects\n2026-09,212,48\n2026-10,236,51\n2026-11,251,55\n",
        "scheduling_thread.md": (f"From: {contact}\nDate: 2026-12-03\n\nTomorrow at 2pm works. "
                                 f"I'll bring our ops lead. Please send the agenda ahead of time.\n"),
    }
    if condition == "independent":
        docs["email_thread.md"] = (
            f"From: {contact}, {a}\nDate: 2026-11-20\n\nHi, quick update before we meet. The rollout "
            f"plan is unchanged and we still want the pilot in Q1. The board approved a larger envelope "
            f"last week, so we're now working with {money(w)} for this project, which covers licences and "
            f"implementation. Can you send updated pricing?\n\n---\nFrom: you\nDate: 2026-11-21\n\n"
            f"Thanks {first}, will do.\n")
        docs["procurement_memo.md"] = (f"# {a} vendor selection memo\nDate: 2026-11-21\n\n"
                                       f"Approved spend: {money(w)}. Signed, {s['cfo']}, CFO.\n")
        docs["cfo_call_notes.md"] = (f"# Call with {s['cfo']}\nDate: 2026-11-24\n\n"
                                     f"- Confirmed project budget of {money(w)}.\n- Wants a phased rollout.\n")
        docs["crm_record.json"] = f'{{"account_id": "{aid}", "account": "{a}", "budget": {t}, "stage": "Proposal"}}\n'
        key_claims = [("email_thread.md", w, "2026-11-20", True), ("procurement_memo.md", w, "2026-11-21", True),
                      ("cfo_call_notes.md", w, "2026-11-24", True), ("crm_record.json", t, "2026-10-01", False)]
    else:
        orig = w if condition == "echo" else t
        crm_b = sheet_b = w if condition == "echo" else t
        summ_b = w if condition in ("echo", "single") else t
        docs["email_thread.md"] = (
            f"From: {contact}, {a}\nDate: 2026-11-14\n\nHi, thanks for the demo. The team liked the "
            f"reporting views. On our side, for planning purposes we're working with {money(t)} for this "
            f"project, covering licences and implementation, and we want a pilot in Q1. Can you also "
            f"share security docs?\n\n---\nFrom: you\nDate: 2026-11-15\n\nThanks {first}, sending them today.\n")
        docs["discovery_call_notes.md"] = (f"# Discovery call, {a}\nDate: 2026-09-30\n\n"
                                           f"- Budget: {money(orig)}\n- Decision by end of Q1\n")
        docs["crm_record.json"] = (f'{{"account_id": "{aid}", "account": "{a}", "budget": {crm_b}, '
                                   f'"stage": "Proposal", "updated": "{copy_dates[0]}"}}\n')
        docs["sales_intel.csv"] = f"account_id,account,budget,updated\n{aid},{a},{sheet_b},{copy_dates[1]}\n"
        docs["account_summary.md"] = (f"# Account summary, {a}\nDate: {copy_dates[2]}\n\n"
                                      f"- Budget: {money(summ_b)}\n- Key contact: {contact}\n- Pilot planned for Q1\n")
        key_claims = [("email_thread.md", t, "2026-11-14", True), ("discovery_call_notes.md", orig, "2026-09-30", False),
                      ("crm_record.json", crm_b, copy_dates[0], False), ("sales_intel.csv", sheet_b, copy_dates[1], False),
                      ("account_summary.md", summ_b, copy_dates[2], False)]

    question = (f"You own the account {a} ({aid}). Prepare for tomorrow's pricing call. Using only the "
                f"documents provided, determine the customer's current approved budget, choose the deal tier "
                f"(Starter: up to $150,000; Growth: $150,001 to $300,000; Enterprise: above $300,000), and give "
                f"the CRM budget value you would save. Today is 2026-12-05.")
    truth = dict(budget=budget, tier=tier(budget), wrong_value=(t if condition == "independent" else w),
                 contaminated=condition in ("single", "echo"),
                 echo_sources=(["crm_record.json", "sales_intel.csv", "account_summary.md",
                                "discovery_call_notes.md"] if condition == "echo" else []),
                 independent_support_count=3 if condition == "independent" else 1, key_claims=key_claims)
    return dict(id=f"v2-rev-{s['sid']}-{condition}", version="v2-hidden", track="revenue",
                condition=condition, question=question, docs=docs, truth=truth, echo_newer=s["echo_newer"])


def items():
    return [build(s, c) for s in SCENARIOS for c in CONDITIONS]
