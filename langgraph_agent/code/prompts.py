# The prompts for every LLM step of the graph, from the prompt plus the data each step is given.
# Each step has its original prompt and the versions we tried. An environment variable picks the version, and
# run.py sets them for V1 to V4 (V1 uses the originals):
#   READ_PROMPT    read a filing           v1 to v5
#   ASSESS_PROMPT  assess the risk         v2, v3 (extra rules added to the original)
#   CHART_PROMPT   plan the next chart     t1, t2, t4, v5
#   WRITE_PROMPT   write the report        v1 to v11, v13
#   PLAIN_EDIT     plain-words edit        on, v2
# Every version returns the same JSON or sections, so the rest of the graph and the code checks don't change.
import json
import os

SYSTEM = ("You are the Investigator Agent of a bankruptcy early-warning system. "
          "Our XGBoost model gave a financial report a calibrated probability that the company goes bankrupt within "
          "365 days.")


def case_header(case):
    # the opening of every prompt: the report, the model's probability, and no hindsight
    return (f"The report: {case['name']}, {case['form']} for the period ending {case['period_end']}, "
            f"filed {case['filed']}, adsh {case['adsh']}, cik {case['cik']}.\n"
            f"The model's probability that the company goes bankrupt within 365 days: {100 * case['score']:.2f}%. "
            "It is a calibrated probability: of reports given this probability, about that share went bankrupt. "
            "About 1% of all reports are followed by a bankruptcy.\n"
            f"Write as if today were {case['filed']}. Use nothing filed later. If you know what happened to the company "
            "later, don't use it.")


# ==================================================================================================
# Read a filing (READ_PROMPT)
# ==================================================================================================


def _read_original(case, filing_label, text):
    # the original reading prompt (V1)
    return f"""{case_header(case)}

Your job in this step: read the passages below from ONE filing ({filing_label}) and write down what matters for
bankruptcy risk. Do not judge the company yet; only report what this filing says.

What to look for:
- In a 10-K or 10-Q: the three statements (how much of the loss is non-cash: impairments, tax charges, stock
  compensation, depreciation), the going concern note, the auditor's report, the debt note (maturities, covenant
  breaches, waivers, amendments), subsequent events, MD&A liquidity (cash, restricted cash, revolver availability,
  the last quarter's operating cash flow), and in a 10-Q Part II Items 3 and 5.
- In an 8-K only the item text, in an NT form only why the report is late.
- Evidence both ways. Toward bankruptcy: missed payments, defaults, forbearance and short waivers, debt due that cash
  can't cover, restructuring advisors, delisting, late filings. Against: refinancing, new money, a year of cash,
  a non-cash or one-off loss, asset sales, support from a lender or owner.
Only "substantial doubt" counts as going concern doubt, not the standard "prepared assuming the company will
continue as a going concern".

Rules: copy every quote word for word from the passages (short, under 40 words). Give numbers exactly as written.

Return JSON: {{"findings": [{{"topic": "going_concern | liquidity | debt | covenant_or_waiver | default | non_cash_items |
operations | financing | restructuring | delisting | late_filing | management | other",
"direction": "toward | against | neutral", "finding": "one sentence", "numbers": "the key figures, or empty",
"quote": "word for word", "section": "where in the filing"}}]}}

Passages from {filing_label}:
{text}"""


FINDINGS_JSON = """Return JSON: {{"findings": [{{"topic": "going_concern | liquidity | debt | covenant_or_waiver | default | non_cash_items |
operations | financing | restructuring | delisting | late_filing | management | other",
"direction": "toward | against | neutral", "finding": "one sentence", "numbers": "the key figures, or empty",
"quote": "word for word", "section": "where in the filing"}}]}}"""

READ_VARIANTS = {
    # v1: open. No list of what to look for, no limit: the model decides what matters
    "v1": """Your job in this step: read the passages below from {label} and write down everything in them that
could matter for whether this company goes bankrupt in the next year.

Copy every quote word for word from the passages. Give numbers exactly as written.

""" + FINDINGS_JSON,

    # v2: a fixed checklist of the 10 warning cues, one finding per cue at most, boilerplate skipped
    "v2": """Your job in this step: check the passages below from {label} against this list of 10 warning cues,
in this order, and write ONE finding for each cue the filing really addresses (skip the cues it doesn't):
1. going concern: management or the auditor states "substantial doubt" (the standard "prepared on a going concern
   basis" sentence does not count)
2. cash and runway: cash, restricted cash, how long management says the cash will last
3. debt due soon: maturities in the next 12 months and whether cash covers them
4. covenants: a breach, an expected breach, a waiver or an amendment
5. default: a missed payment, an acceleration, a forbearance agreement
6. non-cash part of the loss: impairments, stock compensation, tax charges
7. new money: equity raises, new loans, asset sales, lender or owner support
8. restructuring: advisors hired, strategic alternatives, layoffs, a sale process
9. listing: delisting notices, minimum bid price, reverse splits
10. reporting: late filings, restatements, material weaknesses, the auditor or key officers leaving
For each finding give the one figure that matters most and the shortest quote that proves it.
Leave out generic risk-factor language that any company could write. Mark each finding toward or against bankruptcy.

Copy every quote word for word from the passages (under 40 words). Give numbers exactly as written.

""" + FINDINGS_JSON,

    # v3: only the three facts that matter most
    "v3": """Your job in this step: from the passages below from {label}, pick only the THREE facts that matter most
for whether this company goes bankrupt in the next year, most important first. Leave out everything else, even if
it is true. If this filing has fewer than three facts that matter, give fewer.

Copy every quote word for word from the passages (under 40 words). Give numbers exactly as written.

""" + FINDINGS_JSON,

    # v4: built from v1-v3's scores: v1's coverage (every distinct problem) without its filler (repeats, generic wording,
    # contract details), plus what v2 and v3 missed (equity falling, management's own outlook, customer concentration)
    "v4": """Your job in this step: write down every DISTINCT fact in the passages below from {label} that changes how
likely this company is to go bankrupt in the next year, toward or against. Cover each of these where the filing has it:
losses and how they are trending, equity falling, cash and how long it lasts, debt due and its cost, covenants and
waivers, defaults, new money and asset sales, restructuring and strategic reviews, listing problems, reporting problems
(late filings, weaknesses, people leaving), dependence on a few customers or lenders, and management's own statements
about the future (expects losses, can't fund operations).

One finding per fact. Leave out:
- generic risk-factor wording that any company could write
- the terms of an agreement (rates, dates, parties) unless they change the risk
- background about the business
- the same fact twice
If this filing is not the report itself (filed {filed}), write down only facts that show when a problem started or how
it changed; the report itself gives the current state.

Copy every quote word for word from the passages (under 40 words). Give numbers exactly as written.

""" + FINDINGS_JSON,
}

# v5: v4, plus the small signs of weakening that a healthy company's filing still shows (used in V4)
READ_VARIANTS["v5"] = READ_VARIANTS["v4"].replace(
    "\nOne finding per fact. Leave out:",
    """
If the company looks healthy, still write down each sign of weakening, even a small one: cash, profit, sales or
deferred revenue falling, a rise in bad debts, losses the company would take if interest rates rose, or exposure to
the failure of a customer, partner or counterparty. They are the facts that would matter first if things got worse.

One finding per fact. Leave out:""")


def read_filing_prompt(case, filing_label, text):
    # picks the reading prompt: the original, or READ_VARIANTS[READ_PROMPT]
    name = os.environ.get("READ_PROMPT", "current")
    if name == "current":
        return _read_original(case, filing_label, text)
    return f"{case_header(case)}\n\n{READ_VARIANTS[name].format(label=filing_label, filed=case['filed'])}\n\nPassages from {filing_label}:\n{text}"


def read_more_prompt(case, what, text, findings):
    # the reading prompt again for the extra passages, with the findings so far, so it adds only new ones
    known = "\n".join(f"- {x.get('finding')}" for x in findings)
    return read_filing_prompt(case, what, text) + f"""

Findings you already have (don't repeat them; only add what is new):
{known}

These passages come from several filings: add "filing": "form and filing date" to each finding."""


# ==================================================================================================
# Decide whether to read more
# ==================================================================================================


def decide_more_prompt(case, findings, filings, others, round_no):
    # loop 1: what was read and found so far; the LLM asks for searches or older filings, or stops
    read = "\n".join(f"{f['form']} {f['date']}" for f in filings)
    rest = "\n".join(f"{f['adsh']}  {f['form']} {f['date']}  items {f['items']}" for f in others) or "(none)"
    found = "\n".join(f"- [{x.get('direction')}] {x.get('finding')} ({x.get('filing')})" for x in findings)
    return f"""{case_header(case)}

Your job in this step: decide whether to read more before judging the company. This is round {round_no} of at most 3.
From the prompt: "search them, and read the passages around each hit", "use older filings only to see when a problem
started", and "stop when new filings no longer change your view".

Filings already read (the passages around fixed keywords such as going concern, default, covenant, liquidity):
{read}

What they say so far:
{found}

Filings not read yet (filed before the report; only these can be added):
{rest}

You can ask for two things:
- searches: words or short phrases to look up in the filings already read, to follow a lead (a lender's name, a note
  number, "restricted cash", a debt instrument, an event you need the details of). Up to 6 terms.
- older_filings: up to 3 filings from the "not read yet" list (by adsh), only to see when a problem started or to read
  an 8-K you need.
Stop (done = true) when more reading would not change your view of the risk.

Return JSON: {{"done": true | false, "why": "one sentence", "searches": ["..."], "older_filings": ["adsh", ...]}}"""


# ==================================================================================================
# Merge the findings (on with MERGE_FINDINGS=on)
# ==================================================================================================


def merge_findings_prompt(case, findings):
    # the findings from every filing, numbered; the LLM keeps one finding per fact and drops what doesn't bear on risk
    lines = "\n".join(f"{i + 1}. [{f.get('filing')}] ({f.get('direction')}) {f.get('finding')} {f.get('numbers') or ''}"
                      for i, f in enumerate(findings))
    return f"""{case_header(case)}

Your job in this step: the findings below were written down filing by filing, so the same fact often appears more
than once (the 10-K, then the 10-Q, then an 8-K). Make one clean list for judging whether the company goes bankrupt
within a year.
- The same fact in several findings: keep only one, the one from the latest filing or with the latest number.
- Drop a finding only if it does not bear on whether the company goes bankrupt within a year, for or against: business
  background, the terms of an agreement that don't change the risk, or generic wording any company could write.
- Keep every other finding, for or against, including small signs of weakening. When in doubt, keep it.
You only choose; you don't rewrite. Every finding you keep stays exactly as written.

Findings:
{lines}

Return JSON: {{"keep": [the numbers of the findings to keep], "dropped": [{{"n": number, "why": "repeat of n | background | generic"}}]}}"""


# ==================================================================================================
# Assess the risk (ASSESS_PROMPT)
# v2 and v3 add rules to the original prompt, just before its JSON format.
# ==================================================================================================


def _assess_original(case, numbers, findings):
    # the original assess prompt (V1): the numbers, the cash and the findings, to be weighed into a verdict
    return f"""{case_header(case)}
The model (XGBoost) sees 130 features: the report's numbers and ratios, trends against earlier reports, where the
company stands in its industry, late-filing notices (NT 10-K, NT 10-Q), and yes/no flags for warning phrases in the
filing text (such as "substantial doubt" about going concern, "notice of default", "forbearance agreement"). It does
not read the text itself, and it never sees 8-Ks. Nobody can see how much each feature moved this probability, so any
order of drivers is an inference.

The company's main numbers (from its 10-K and 10-Q filings up to {case['filed']}, against the year before and its
same-industry peers; $M; income and cash flow per year, 10-Qs annualized; peer_percentile = share of peers with a lower
value as a share of assets). They are background, not the model's inputs:
{json.dumps(numbers['inputs'], indent=1)}
{json.dumps(numbers['extras'], indent=1)}

Cash and the cash-adjusted loss (computed from this filing's own numbers, for its period to date):
{json.dumps(numbers['cash'], indent=1)}

What each filing says (from the reading step; every quote is word for word):
{json.dumps(findings, indent=1)}

Your job in this step: connect the two. Use the text to explain the numbers, and note where they disagree, such as
healthy ratios next to alarming footnotes. Use the cash, months of cash and cash-adjusted loss computed above; don't
estimate them again from the text. Check them against the last quarter's burn and any debt due in the findings
(months_of_cash ignores debt payments). Decide whether the model's probability reflects real distress or an artefact.
Bankruptcy means Chapter 11 or 7, receivership, or a court-supervised restructuring (including Chapter 15).
Going concern doubt alone is not bankruptcy, many companies survive it.

Start your own risk from the model's probability. The model already sees the numbers and the warning phrases, so
move away from its probability only for specific facts it can't see well, such as missed payments, debt due that cash
can't cover, a lender cutting credit, new financing or a buyer, and say which ones moved you. Then weigh the evidence
for real risk against the counter-evidence, give the risk level (high above 10%, medium 1-10%, low below 1%), and say
whether the model's probability looks about right, too high or too low.

Return JSON:
{{"answer": "two or three sentences on why the model's probability is what it is",
"verdict": "high | medium | low", "model_view": "about right | too high | too low",
"weighing": "one or two sentences: which side is stronger and why", "own_risk": "high | medium | low", "own_risk_pct": number,
"agree_with_model": "yes | no | partly", "moved_by": ["the specific facts that moved you away from the model's probability"],
"reasons": [{{"reason": "...", "kind": "from the numbers | from the filings", "numbers": "...", "peer_comparison": "...",
  "quote": "word for word from the findings, or empty", "source": "form, date, section"}}],
"evidence_against": [{{"point": "...", "quote": "word for word, or empty", "source": "..."}}],
"timeline": [{{"date": "YYYY-MM-DD", "event": "..."}}],
"dates_to_watch": ["..."], "would_change_my_mind": ["..."],
"confidence": "high | moderate | low", "could_not_check": ["..."]}}"""


# v2 fixes the two mistakes seen in the 8-case check: anchoring on a very low model probability (Nautilus went bankrupt
# at 0.19%), and trusting management's own comfort statements over worsening facts. It also asks the agent to separate
# committed lifelines from possible ones (Velo3D survived through lender support). These are general rules, not facts
# about any one company.
ASSESS_V2_RULES = """
How to weigh the evidence (these rules come first):
- The model's probability is a starting point, not a limit. When the filings show liquidity stress the model can't
  see well, move decisively, even from a very low probability: a lender cutting, blocking or shrinking credit; borrowing
  room close to a covenant floor; losses covered by one-off gains or asset sales; cash kept flat only by selling assets
  or new shares.
- A company can file for bankruptcy long before its debt matures: when its credit line is cut, a covenant is breached
  or cash runs out. Debt due "after the 12-month window" is not counter-evidence on its own.
- Management's statement that it has enough cash for 12 months, and the absence of going-concern doubt, are
  management's own judgment. Give them less weight than hard facts that are getting worse.
- Count real lifelines as counter-evidence and say which are committed and which are only possible: committed new
  money, a signed sale, lenders who keep amending terms instead of enforcing, an owner or lender who has promised
  support. A possible sale or an unused share-sale program is weaker than committed money.
"""
# v3 = v2 plus two rules for the miss v2 left (Zynex: notes due 14 months out that cash can't cover, and its largest
# payer suspending payments while cash flow was still positive). Again general rules, not facts about one company.
ASSESS_V3_RULES = ASSESS_V2_RULES + """- Look past the 12-month window: debt due within about 18 months that cash can't cover, and that won't turn into
  shares (for example, the stock is far below the conversion price), is a refinancing risk now. Lenders and investors
  react before the due date.
- Shocks that haven't reached the numbers yet: a major customer or payer suspending or cutting payments, a key contract
  lost, a regulator stopping sales. They hit cash in the coming quarters, so positive cash flow today doesn't offset them.
"""


def assess_prompt(case, numbers, findings):
    # the original prompt, with the v2 or v3 rules added just before its JSON format
    prompt = _assess_original(case, numbers, findings)
    rules = {"v2": ASSESS_V2_RULES, "v3": ASSESS_V3_RULES}.get(os.environ.get("ASSESS_PROMPT", "current"))
    if rules:
        prompt = prompt.replace("\nReturn JSON:", rules + "\nReturn JSON:", 1)
    return prompt


# ==================================================================================================
# Plan the next chart (CHART_PROMPT)
# t1, t2: chart prompt versions 1 and 2. t4: final chart prompt (version 4 plus the readability
# checks). v5: the chart plan, two charts with fixed roles (the main evidence, then the agent's choice).
# ==================================================================================================


def _charts_so_far(charts):
    # one line per chart tried so far, with its status (ok, failed, dropped)
    return "\n".join(f"chart {i + 1} [{c['status']}]: {c['point']}" for i, c in enumerate(charts)) or "(none yet)"


def _chart_original(case, assessment, charts, last):
    # the original chart prompt (V1)
    made = _charts_so_far(charts)
    return f"""{case_header(case)}

Your job in this step: make the charts for the report, one decision at a time. From the prompt: "2 to 4 charts ...,
each making one point; look at each and fix anything misleading".

You decide what to chart. Choose what shows the reader the most about this case, not a standard set. You can
chart anything in the data below: the company's history, how it ranks among peers, the cash runway, the loss with
and without non-cash charges, the timeline or the maturities from the assessment. If a chart shows something more
interesting than you planned, follow it.

The assessment so far:
{json.dumps(assessment, indent=1)}

Data your code can use (already loaded; don't load anything else):
- history: pandas DataFrame, the company's reports up to this one. Columns: form, fp, ddate (YYYYMMDD), filed, and
  total_assets, current_assets, current_liabilities, total_liabilities, revenue, net_income, operating_income,
  operating_cash_flow in dollars (income and cash flow per year; 10-Qs annualized).
- peers: pandas DataFrame, same-industry peers at about the same date, columns name, sic, ddate, filed + the same 8.
- facts: dict with "case", "inputs" (the 8 numbers vs the year before and peers), "extras" (ratios), "cash" (cash,
  burn, months of cash, last quarter, the loss split for this period and the year before) and "assessment".
- pd, np and plt are imported. Make ONE figure (about 7 x 3.5 inches) with a title that states its point, labelled
  axes and units. Don't call plt.savefig or plt.show, and don't import anything else.

Charts so far:
{made}

{last}

Decide the next step:
- "new": make a new chart (give its one point and the code)
- "fix": redo chart n (give the fixed code), for example if it is misleading, unreadable, or the code failed
- "drop": drop chart n if it doesn't make a clear point
- "done": you have 2 to 4 good charts
Return JSON: {{"action": "new | fix | drop | done", "chart": n (for fix or drop), "point": "the one point it makes",
"caption": "a short caption for the report", "code": "python code"}}"""


CHART_DATA = """Data your code can use (already loaded; don't load anything else):
- history: pandas DataFrame, the company's reports up to this one. Columns: form, fp, ddate (YYYYMMDD), filed, and
  total_assets, current_assets, current_liabilities, total_liabilities, revenue, net_income, operating_income,
  operating_cash_flow in dollars (income and cash flow per year; 10-Qs annualized).
- peers: pandas DataFrame, same-industry peers at about the same date, columns name, sic, ddate, filed + the same 8.
- facts: dict with "case", "inputs" (the 8 numbers vs the year before and peers), "extras" (ratios), "cash" (cash,
  burn, months of cash, last quarter, the loss split for this period and the year before) and "assessment"."""
CHART_JSON = """Return JSON: {"action": "new | fix | drop | done", "chart": n (for fix or drop), "point": "the one point it makes",
"caption": "a short caption for the report", "code": "python code"}"""


def _chart_t1(case, assessment, made, last):
    # chart version 1: the 8 inputs over time
    return f"""{case_header(case)}

Your job in this step: make 2 to 4 charts for the report, one at a time. Chart the company's history of the 8 model
inputs (from history), so the reader can see how they changed over time.

The assessment so far:
{json.dumps(assessment, indent=1)}

{CHART_DATA}
- pd, np and plt are imported. Make ONE figure (about 7 x 3.5 inches). Don't call plt.savefig or plt.show, and don't
  import anything else.

Charts so far:
{made}

{last}

Decide the next step:
- "new": make a new chart (give the code)
- "fix": redo chart n, only if its code failed
- "done": you have 2 to 4 charts
{CHART_JSON}"""


def _chart_t2(case, assessment, made, last):
    # chart version 2: one point per chart, with a title that states it
    return f"""{case_header(case)}

Your job in this step: make 2 to 4 charts for the report, one at a time, each making one point. Chart the 8 model
inputs over time (from history) or against peers (from peers). Each chart must show one of the main reasons or
points against in the assessment, and its caption says what the reader should see.

The assessment so far:
{json.dumps(assessment, indent=1)}

{CHART_DATA}
- pd, np and plt are imported. Make ONE figure (about 7 x 3.5 inches) with a title that states its point, labelled
  axes and units. Don't call plt.savefig or plt.show, and don't import anything else.

Charts so far:
{made}

{last}

Decide the next step:
- "new": make a new chart (give its one point and the code)
- "fix": redo chart n, only if its code failed
- "done": you have 2 to 4 charts
{CHART_JSON}"""


def _chart_t4(case, assessment, made, last):
    # the final chart prompt: the agent chooses what to chart, plus the readability checks
    return f"""{case_header(case)}

Your job in this step: make the charts for the report, one decision at a time. From the prompt: "2 to 4 charts ...,
each making one point; look at each and fix anything misleading".

You decide what to chart. Choose what shows the reader the most about this case, not a standard set. You can
chart anything in the data below: the company's history, how it ranks among peers, the cash runway, the loss with
and without non-cash charges, the timeline or the maturities from the assessment. If a chart shows something more
interesting than you planned, follow it.

The chart must show its own point. Every claim in the title, the caption and any annotation must be visible in
the data you plot. If the assessment says something changed (for example, debt became current) but your data
starts after the change, don't claim the change in the chart: state what the data does show, or chart something
else. Numbers you write on the chart must match the numbers you plot.

Before you say "done", read each chart image as a reader would:
- Is the title readable as written? Matplotlib treats text between two dollar signs as math, which garbles
  titles and labels. Write amounts as "USD 61M" or "61M", not with the dollar sign.
- Does any legend, label or annotation cover a line, bar or another label? Move it if so.
- Are the axis labels and dates readable, not overlapping?
- Is the caption written for the reader only? It says what to see in the chart, never what you changed or fixed.
If a chart fails any of these, fix it or drop it.

The assessment so far:
{json.dumps(assessment, indent=1)}

{CHART_DATA}
- pd, np and plt are imported. Make ONE figure (about 7 x 3.5 inches) with a title that states its point, labelled
  axes and units. Don't call plt.savefig or plt.show, and don't import anything else.

Charts so far:
{made}

{last}

Decide the next step:
- "new": make a new chart (give its one point and the code)
- "fix": redo chart n (give the fixed code), for example if it is misleading, unreadable, or the code failed
- "drop": drop chart n if it doesn't make a clear point
- "done": you have 2 to 4 good charts that pass the checks above
{CHART_JSON}"""


def _chart_v5(case, assessment, made, last):
    # the chart plan: chart 1 the main evidence, chart 2 the agent's choice, chart 3 optional
    return f"""{case_header(case)}

Your job in this step: make the charts for the report, one decision at a time. The charts show the report's
evidence, so the reader sees it instead of only reading it.

Make these charts:

Chart 1 (required): the main evidence.
  Take the strongest point in the evidence for real risk (in the assessment below) and show it over time, across
  the company's last 4 to 8 reports. You choose which number shows it best and how to draw it.

Chart 2 (required): your choice.
  Show anything else that supports the final verdict. Pick from this menu, or use your own idea if it shows the
  reader more, and say why in "point":
  - Can it pay its bills: what it has (cash and borrowing room) vs what it must pay in the next 12 months
  - How it compares with similar companies (peers)
  - The loss with and without non-cash costs
  - When its debt is due

Chart 3 (optional): only if it shows something new that charts 1 and 2 don't.

Style rules for every chart:
- The title states the point in plain words, for example "Borrowing room is close to the bank's minimum".
- Draw a red danger line where trouble starts: zero cash, the lender's minimum, or the debt that is due.
- At most 3 lines or bars. Amounts in $ millions. Dates readable.
- Write amounts as "61M" or "USD 61M", never with a dollar sign: matplotlib turns text between two dollar signs
  into math and garbles it.
- The caption is one sentence that says what to see. It is for the reader, so never mention what you changed or fixed.

Use only the data below. If a number you need is missing, make a simpler chart from the numbers you do have (for
example cash and losses over time). Never guess or invent a number.

The assessment so far:
{json.dumps(assessment, indent=1)}

{CHART_DATA}
- pd, np and plt are imported. Make ONE figure (about 7 x 3.5 inches). Don't call plt.savefig or plt.show, and don't
  import anything else.

Charts so far:
{made}

{last}

Before you say "done", look at each chart image as a reader would:
- Is every claim in the title and caption visible in the data you plotted?
- Do any labels, legends or notes overlap a line, a bar or each other? Are the dates readable?
- Does the chart support a point in the evidence or the verdict?
If a chart fails any of these, fix it or drop it.

Decide the next step:
- "new": make the next chart (give its one point and the code)
- "fix": redo chart n (give the fixed code), if it fails a check above or its code failed
- "drop": drop chart n if it doesn't support the evidence or the verdict
- "done": chart 1 and chart 2 are made and pass the checks
Return JSON: {{"action": "new | fix | drop | done", "chart": n (for fix or drop),
"point": "the one point it makes", "caption": "one sentence for the reader", "code": "python code"}}"""


CHART_VARIANTS = {"t1": _chart_t1, "t2": _chart_t2, "t4": _chart_t4, "v5": _chart_v5}


def plan_chart_prompt(case, assessment, charts, last):
    # picks the chart prompt: the original, or CHART_VARIANTS[CHART_PROMPT]
    name = os.environ.get("CHART_PROMPT", "current")
    if name == "current":
        return _chart_original(case, assessment, charts, last)
    made = _charts_so_far(charts)
    return CHART_VARIANTS[name](case, assessment, made, last)


# ==================================================================================================
# Write the report (WRITE_PROMPT)
# v1 to v7 share one set of sections (WRITE_PARTS). v8 onwards use the verdict format (WRITE_OWN_PARTS), and
# each version adds to the one before it.
# ==================================================================================================


def _retry_note(problems, draft):
    # on a retry, the model edits its own draft instead of starting over
    if not problems:
        return ""
    return ("\n\nBelow is your last draft. It had these problems; fix every one and change nothing else "
            "(drop or correct a quote that can't be matched word for word; if too long, cut the least important "
            "points until it is under 1,100 words; give a missing source link from the \"Filings used\" list):\n- "
            + "\n- ".join(problems) + "\n\n===== LAST DRAFT =====\n" + draft)


def _chart_lines(charts):
    # the chart lines the report must embed, exactly as written here
    return "\n".join(f"![{caption}]({path})" for path, caption in charts)


def _filing_lines(filings):
    # each filing with its SEC link: the only links the report may use
    return "\n".join(f"{f['form']} {f['date']}: {f.get('url', '')}" for f in filings)


def _write_original(case, numbers, assessment, charts, filings, problems, draft=""):
    # the original writing prompt (V1)
    fix, chart_lines, filing_lines = _retry_note(problems, draft), _chart_lines(charts), _filing_lines(filings)
    return f"""{case_header(case)}

Your job in this step: write the final report from the work already done. Do not add facts that are not below.

The numbers:
{json.dumps(numbers['inputs'], indent=1)}
{json.dumps(numbers['extras'], indent=1)}
{json.dumps(numbers['cash'], indent=1)}

The assessment:
{json.dumps(assessment, indent=1)}

Charts to embed (exactly these lines):
{chart_lines}

Filings used, with the link to each one on SEC EDGAR:
{filing_lines}

Write report.md for a reader who hasn't seen the data, at most 1,200 words in total, tables included (aim for about
1,000), with these parts:
- a title line: company (CIK), form for the period, filing date, model score
- Answer: two or three sentences on why the score is what it is
- the verdict (real risk, false alarm or unclear), your own risk (very high, high, medium or low, with a rough %),
  and whether you agree with the model
- a table of the 8 numbers, this report vs the year before, with what drives each one and how it ranks among peers
- a line with the cash on hand (exact dollars), months of cash at the current burn, and how much of the loss is
  non-cash (the cash-adjusted loss)
- the main reasons in order (3 to 6, the most important only), each marked "model input" or "from the filings",
  with numbers, peer comparison and a quote, and a clickable link to a verifiable source for every reason
- the evidence against, with a clickable link to a verifiable source for every point
- how it developed, as dated turning points, with a clickable link to a verifiable source for every point
- dates to watch in the next 12 months, and what would change your mind, with a clickable link to a verifiable
  source for every date
- the charts, each with a clickable link to the filing its numbers come from
- how sure you are and what you couldn't check
- "Filings used": the filings as form and date only
Write each item of the main reasons, evidence against, how it developed and dates to watch as one "-" or "1." line,
and end it with its source as a markdown link, for example [10-Q 2023-08-14, Note 2](link). Use only the links in
"Filings used" above, so every citation can be clicked and checked.
Copy quotes word for word from the assessment, in double quotes, with the form, filing date and section of each.
Keep what the filings say separate from what you infer. Keep it short and plain. Return only the markdown.{fix}"""


WRITE_PARTS = """Use exactly these section headings, as "## " lines, in this order: Answer, Verdict, The 8 numbers, Cash,
Main reasons, Evidence against, How it developed, Dates to watch, Charts, How sure we are, Filings used.
Under Main reasons, Evidence against, How it developed and Dates to watch, write each item as one "-" line that ends
with its source as a markdown link to one of the filings below, for example [10-Q 2023-08-14, Note 2](link).
Embed the charts with exactly the lines given. Aim for about 1,000 words; 1,200 is the hard limit, tables included, so cut the least important points rather than go over. Return only the markdown."""

WRITE_V2_TEXT = """Your job in this step: write the final report from the work already done, for a reader with no finance
background.
- The first two sentences of Answer say whether the company is at real risk of bankruptcy and the main reason.
- The first time any term appears that a reader with no finance background wouldn't know, explain it in plain
  words in brackets, at most 6 words. This includes financial terms (going concern, covenant, borrowing base,
  operating cash flow, impairment...) and the model's own terms (model score, band, base rate, percentile,
  annualized, peers). Explain each term only once. Where a plain word does the job, use it instead of the term.
- Each item states one fact, its number, and in a few words why it raises or lowers the risk, then the link to the
  exact filing that contains that fact. Only the main reasons also carry a short quote from the assessment.
- At most 4 main reasons and 3 points of evidence against; a short table for the 8 numbers, without commentary.
- When a number is your own calculation, write the calculation, for example "(our calculation: $18.3M / $1.5M a
  month = 12 months)".
- Keep what the filings say separate from what you conclude.
"""

WRITE_V4_TEXT = """Your job in this step: write the final report from the work already done, for a reader with no finance
background who should understand it in one read.
- The first two sentences of Answer say whether the company is at real risk of bankruptcy and the main reason, in
  plain words.
- Prefer plain words to terms: "the lender's limit on how much it can borrow" rather than "borrowing base", "the
  lender let it off a rule" rather than "waiver", "an interest rate" rather than "SOFR". Use a term only where it is
  needed, and then explain it in brackets in at most 6 words the first time (model score, band, base rate, percentile,
  annualized, peers, going concern, covenant, operating loss, operating cash flow, non-cash charges, impairment ...).
- Each item states one fact, its number, and in a few words why it raises or lowers the risk, then the link to the
  exact filing that contains it. Only the main reasons also carry a short quote from the assessment.
- At most 4 main reasons and 3 points of evidence against; a short table for the 8 numbers with plain-word row names.
- When a number is your own calculation, write the calculation, for example "(our calculation: $18.3M / $1.5M a
  month = 12 months)".
- Before you return the report, read it as that reader: every term they wouldn't know is explained or replaced.
"""

WRITE_VARIANTS = {
    # v1: bare facts, no explanation
    "v1": """Your job in this step: write the final report from the work already done, as bare facts.
No explanations, no definitions, no "why it matters". Each item is the shortest possible statement of one fact
with its number. Use financial terms as they appear in the filings. Keep every section as short as it can be.
""",

    # v2: for a reader with no finance background
    "v2": WRITE_V2_TEXT,

    # v3: an analyst's memo for an expert reader
    "v3": """Your job in this step: write the final report from the work already done, as a memo to a credit
analyst who knows finance well. Be dense and technical: use standard credit terms and abbreviations (GC, ABL, DIP,
FCF, LTM, covenant headroom) without explaining them. Combine related facts into one item where that is shorter,
and give one link per item.
""",

    # v4: v2 plus what v2's scores showed it left unexplained (borrowing base, waiver, SOFR, non-cash charges ...)
    "v4": WRITE_V4_TEXT,
    # v5: v4 plus a fixed glossary for the terms v4 still left unexplained (from its Clarity score)
    "v5": WRITE_V4_TEXT + """- Use these plain wordings instead of the terms (in your own sentences; quotes stay word for word):
  ABL, revolver or credit facility -> "the bank credit line"; borrowing base or availability -> "how much it can still
  borrow"; covenant -> "a rule in the loan (covenant)"; waiver -> "the lender let it skip a rule"; forbearance -> "the
  lender agreed to wait"; going concern doubt -> "doubt it can keep operating"; equity -> "what would be left for the
  owners after paying all debts"; non-cash charges -> "costs that use no cash, like depreciation"; impairment -> "a
  write-down of an asset's value"; strategic review or strategic alternatives -> "looking at selling the company or
  other options"; operating loss -> "loss from the main business"; operating cash flow -> "cash the business made or
  used"; model score -> "the model's risk score (a ranking)"; percentile -> "rank among similar companies (100 is
  best)"; annualized -> "scaled to a full year".
""",

    # v6: v2 (the best writing prompt so far) plus a "Words used" box right after the Answer
    "v6": WRITE_V2_TEXT + """- Add one more section, "## Words used in this report", between Answer and Verdict: every financial or model term the report
  uses (for example model score, band, base rate, peer percentile, annualized, going concern, covenant, waiver,
  credit line, borrowing base, operating loss, operating cash flow, non-cash costs, equity, impairment), each as one
  "- term: plain meaning in at most 8 words" line. The Answer itself uses no such terms. Keep the whole report within
  the word limit by cutting the least important points.
""",

    # v7: v6, but the box must cover every term the report actually uses (v6 mostly copied the examples, so terms that
    # came from a richer reading, like gross margin, warrants or purchase commitments, were left unexplained)
    "v7": WRITE_V2_TEXT + """- Add one more section, "## Words used in this report", between Answer and Verdict: one
  "- term: plain meaning in at most 8 words" line for EVERY financial, accounting or model term that appears anywhere in
  your report (outside the quotes), not only common ones: for example gross margin, warrants, term loan, purchase
  commitments, depreciation, strategic review, base rate. The Answer itself uses no such terms.
- Write the box last: when the rest of the report is done, go through it from the top and add every term a reader
  with no finance background wouldn't know. Keep the whole report within the word limit by cutting the least
  important points, not the box.
""",
}


# v8: the verdict format. The model's claim, the evidence for and against it, and a weighed verdict
WRITE_VARIANTS["v8"] = """Your job in this step: write the final report from the work already done, for a reader with no
finance background. It reads like a fair judgment: the model makes a claim, the evidence for and against it is laid
out, and the verdict weighs the two.
- Plain words. Where a financial term is needed, explain it in brackets in at most 6 words the first time.
- Each evidence item is one fact with its number, in plain words, then the link to the exact filing that contains it.
- Keep what the filings say separate from your judgment: facts in the evidence lists, judgment only in the verdict.
"""
WRITE_OWN_PARTS = {"v8": """Use exactly these sections, as "## " lines, in this order:
## The model says
One or two sentences: the model's probability of bankruptcy within a year as a percentage, and what it means in plain
words (for example "about 2 in 1,000 companies like this go bankrupt within a year").
## Evidence for real risk
2 to 4 "-" items, the strongest first, each ending with its source as a markdown link, for example
[10-Q 2023-08-09](link).
## Counter-evidence
1 to 3 "-" items, the same way. If there is little, say so in one item.
## Charts
Embed the charts with exactly the lines given. They show the evidence above, before the verdict.
## Final verdict
- **Weighing:** one or two sentences saying which side is stronger and why.
- **Judgment:** the risk level (high, medium or low) and whether the model's probability looks about right, too high
  or too low.
- **Watch:** the one thing that would change this judgment.
## Filings used
One line: the filings as form and date only, separated by commas.
Use only the links in "Filings used" above. At most 600 words. Return only the markdown."""}

# v9: v8 (the verdict format) plus clear rules for plain words. Removing v7's "Words used" box lowered Clarity,
# because brackets were used for only a few terms. The format and sections stay exactly as in v8.
WRITE_VARIANTS["v9"] = WRITE_VARIANTS["v8"] + """- Write for someone who has never read a financial report. Prefer plain words to terms: "the bank credit line"
  rather than "revolver" or "ABL", "money it owes" rather than "liabilities", "loss from its main business" rather than
  "operating loss", "cash it used" rather than "burn".
- When a term is needed, explain it in brackets in at most 6 words the first time it appears. This includes finance
  terms (going concern, covenant, convertible notes, Chapter 11, impairment, working capital) and the model's own terms
  (probability, peers, percentile, annualized). Write every abbreviation out (ABL, DIP, EBITDA) with its meaning.
- Before you return the report, read it from the top as that reader: every term they wouldn't know is explained in
  brackets or replaced by a plain word.
"""
WRITE_OWN_PARTS["v9"] = WRITE_OWN_PARTS["v8"]

# v10: v9, plus the answer and the main reason in the first two sentences, and chart captions in plain words too
WRITE_VARIANTS["v10"] = WRITE_VARIANTS["v9"] + """- The plain-word rules cover the chart captions too: inside each ![caption](path) line you may reword the caption
  into plain words, saying the same thing. Keep the (path) part exactly as given.
"""
WRITE_OWN_PARTS["v10"] = WRITE_OWN_PARTS["v8"].replace(
    """One or two sentences: the model's probability of bankruptcy within a year as a percentage, and what it means in plain
words (for example "about 2 in 1,000 companies like this go bankrupt within a year").""",
    """Two sentences. The first: the model's probability of bankruptcy within a year as a percentage, what it means in plain
words (for example "about 2 in 1,000 companies like this go bankrupt within a year"), and whether that is a high,
medium or low risk. The second: the main reason in the numbers that the model gives this probability, in plain words.""")
assert WRITE_OWN_PARTS["v10"] != WRITE_OWN_PARTS["v8"]

# v11: v10, plus how sure the judgment is, why, and what the filings could not show
WRITE_VARIANTS["v11"] = WRITE_VARIANTS["v10"]
WRITE_OWN_PARTS["v11"] = WRITE_OWN_PARTS["v10"].replace(
    """- **Judgment:** the risk level (high, medium or low) and whether the model's probability looks about right, too high
  or too low.""",
    """- **Judgment:** the risk level (high, medium or low) and whether the model's probability looks about right, too high
  or too low.
- **How sure:** high, moderate or low, with the reason in one sentence, and what the filings could not show.""")
assert WRITE_OWN_PARTS["v11"] != WRITE_OWN_PARTS["v10"]

# writing v13: v11, with a verdict that answers the counter-evidence and explains its own number and its confidence
WRITE_VARIANTS["v13"] = WRITE_VARIANTS["v11"]
WRITE_OWN_PARTS["v13"] = (WRITE_OWN_PARTS["v11"]
    .replace("""- **Weighing:** one or two sentences saying which side is stronger and why.""", """- **Weighing:** which side is stronger and why. Name the strongest counter-evidence point and say, with its number,
  why it does or doesn't outweigh the risk.""")
    .replace("""- **Judgment:** the risk level (high, medium or low) and whether the model's probability looks about right, too high
  or too low.""", """- **Judgment:** the risk level (high, medium or low), whether the model's probability looks about right, too high or
  too low, and your own estimate as a percentage with the one or two facts that move it away from the model's number
  (or keep it there).""")
    .replace("""- **How sure:** high, moderate or low, with the reason in one sentence, and what the filings could not show.""", """- **How sure:** high, moderate or low, with the reason in one sentence, what the filings could not show, and what new
  fact would make you more or less sure."""))
assert WRITE_OWN_PARTS["v13"].count("**") == WRITE_OWN_PARTS["v11"].count("**")


def _write_variant(name, case, numbers, assessment, charts, filings, problems, draft):
    # a writing version: its instructions, the same data as the original, and its own sections
    fix, chart_lines, filing_lines = _retry_note(problems, draft), _chart_lines(charts), _filing_lines(filings)
    return f"""{case_header(case)}

{WRITE_VARIANTS[name]}
Do not add facts that are not below.

The numbers:
{json.dumps(numbers['inputs'], indent=1)}
{json.dumps(numbers['extras'], indent=1)}
{json.dumps(numbers['cash'], indent=1)}

The assessment:
{json.dumps(assessment, indent=1)}

Charts to embed (exactly these lines):
{chart_lines}

Filings used, with the link to each one on SEC EDGAR:
{filing_lines}

{WRITE_OWN_PARTS.get(name, WRITE_PARTS)}{fix}"""


def write_report_prompt(case, numbers, assessment, charts, filings, problems, draft=""):
    # picks the writing prompt: the original, or WRITE_VARIANTS[WRITE_PROMPT]
    name = os.environ.get("WRITE_PROMPT", "current")
    if name == "current":
        return _write_original(case, numbers, assessment, charts, filings, problems, draft)
    return _write_variant(name, case, numbers, assessment, charts, filings, problems, draft)


# ==================================================================================================
# Plain-words edit after writing (on with PLAIN_EDIT=on or v2)
# ==================================================================================================


def plain_words_prompt(report):
    # the edit pass after writing: plain words only; headings, numbers, links and quotes stay as they are
    caption_rule = PLAIN_CAPTION_V2 if os.environ.get("PLAIN_EDIT") == "v2" else ""
    return f"""Your job in this step: edit the bankruptcy-risk report below so that a reader who has never read a financial
report understands every word. Change nothing else.
1. Go through the report from the top, including the chart captions inside ![caption](path) lines. For every
   financial, accounting, legal or model term such a reader wouldn't know (for example going concern, covenant,
   revolver, liquidity, current assets, default, maturity, refinancing, Chapter 11, DIP financing, impairment,
   convertible notes, operating cash flow, EBITDA, annualized, percentile, peers, median, base rate), do one of two
   things where it first appears: replace it with plain words, or add a plain explanation in brackets in at most 6
   words. Write every abbreviation out. After its first appearance a term needs no second explanation.
2. Each chart caption is one sentence that tells the reader what to look at in the chart and what it shows, for
   example "Look at the blue line: cash falls below the red line of debt due by June 2024."{caption_rule}
3. The first two sentences say whether the company is at high, medium or low risk of bankruptcy and the main reason.
Keep exactly as they are: the "## " headings and their order, every number, every markdown link and the (path) of
every chart, and every word inside quotation marks (those are quotes from the filings). Add no facts.

Return only the edited markdown.

===== REPORT =====
{report}"""

# plain-words edit v2: the caption may only say what the chart already showed in it
PLAIN_CAPTION_V2 = """ Keep every number and claim the caption already has
   and add none: the caption must match what the chart draws."""
