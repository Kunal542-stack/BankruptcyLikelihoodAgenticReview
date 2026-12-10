# The investigator agent as a LangGraph graph.
# Each node does one step and returns the values it adds to the shared state.
# Code does what has one right answer (numbers, downloads, searching, drawing, checking).
# The LLM decides wherever the prompt leaves the agent a choice: what to read next, what to chart, what to write.
import json
import os
import re
import shutil
from typing import TypedDict

from langgraph.graph import END, StateGraph

import paths
import prompts
import steps
from llm import ask_llm, ask_llm_for_json, ask_many_for_json

CASES = paths.CASES  # outputs/runs/<RUN>/cases
MAX_READ_ROUNDS = 3   # LLM asking for extra rounds of reading (searches, older filings) before it must stop
MAX_CHART_STEPS = 8   # chart decisions (new, fix, drop) before the report is written anyway
MAX_WRITES = 3        # times LLM can rewrite the report before it must stop


class State(TypedDict, total=False):
    adsh: str            # the report to investigate (the only input)
    folder: str          # where this case's files go
    case: dict           # company, form, dates, score, band, base rate
    numbers: dict        # the inputs we put vs the year before and peers, ratios, cash and runway, history, peers
    filings: list        # the filings read: chosen by the rule, plus any older ones the LLM asked for
    other_filings: list  # the filings the rule left out (the LLM may ask for some)
    texts: dict          # adsh -> {"label", "passages"}; the full text of each filing is saved to disk
    findings: list       # what each filing says, with quotes
    findings_before_merge: list  # the findings before merge_findings (when it runs)
    merge_dropped: list  # what merge_findings dropped, and why
    read_rounds: int     # how many times decide_more ran
    more: dict           # the LLM's last decision: done, or what to search and which filings to add
    new_text: str        # the passages search_more found for read_more
    assessment: dict     # verdict, own risk, reasons, evidence against, timeline ...
    chart_plan: dict     # the LLM's last chart decision: new, fix, drop or done, with its code
    chart_steps: int     # how many chart decisions so far
    chart_log: list      # every chart tried: its point, caption, code, status (ok, failed, dropped)
    chart_last: dict     # what the last drawing gave: the chart number and any error
    charts: list         # (path, caption) of the charts kept for the report
    report: str          # the markdown report
    problems: list       # what check_report found wrong
    attempts: int        # how many times write_report ran


def filings_folder(state):
    # the downloaded filings are shared by every run (outputs/filings/<adsh>/), so a new run doesn't download them again
    return os.path.join(paths.FILINGS, state["adsh"])


def filing_lines(state, f):
    # the filing as text lines: downloaded and converted once, then read from disk
    path = steps.download(state["case"]["cik"], f["adsh"], filings_folder(state))
    txt = path.rsplit(".", 1)[0] + ".txt"
    if not os.path.exists(txt):
        # the full text is kept on disk for searching and for the quote check.
        open(txt, "w").write("\n".join(steps.html_to_lines(path)))
    return open(txt).read().split("\n")


# ---------- the facts: code ----------
def setup_case(state):
    folder = os.path.join(CASES, state["adsh"])
    shutil.rmtree(os.path.join(folder, "charts"), ignore_errors=True)  # the charts are made fresh every run
    os.makedirs(folder, exist_ok=True)
    return {"folder": folder, "case": steps.load_case(state["adsh"]), "attempts": 0, "read_rounds": 0, "chart_steps": 0}


def compute_numbers(state):
    # the numbers vs the year before and peers, plus cash and runway (all code, see steps.py)
    return {"numbers": steps.compute_numbers(state["case"])}


def choose_filings(state):
    # the filings a fixed rule picks to read, and the rest, which the LLM may ask for later
    chosen = steps.choose_filings(state["case"])
    return {"filings": chosen, "other_filings": steps.other_filings(state["case"], chosen)}


def with_url(state, f):
    # the filing's SEC link, which the report must give for every reason it cites
    path = steps.download(state["case"]["cik"], f["adsh"], filings_folder(state))
    return {**f, "url": steps.filing_url(state["case"]["cik"], path)}


def get_passages(state):
    # only the passages around warning words go to the LLM, not the whole filing; each filing also gets its SEC link
    texts = {}
    for f in state["filings"]:
        texts[f["adsh"]] = {"label": f"{f['form']} filed {f['date']}",
                            "passages": steps.passages(filing_lines(state, f), f["form"])}
    return {"texts": texts, "filings": [with_url(state, f) for f in state["filings"]]}


# ---------- reading: LLM, with a loop it controls ----------
def read_filings(state):
    # one call for each 10-K / 10-Q, and one call for all the 8-Ks and NT forms together
    case, labels, asks, short = state["case"], [], [], []
    for f in state["filings"]:
        t = state["texts"][f["adsh"]]
        if f["form"].startswith(("10-K", "10-Q")):
            labels.append(t["label"])
            asks.append(prompts.read_filing_prompt(case, t["label"], t["passages"]))
        else:
            short.append(f"===== {t['label']} =====\n{t['passages']}")
    if short:
        labels.append("8-K / NT")
        asks.append(prompts.read_filing_prompt(case, "the 8-Ks and late-filing notices", "\n\n".join(short)))
    answers = ask_many_for_json(asks, prompts.SYSTEM, name=f"{case['adsh']}_read")
    # tag each finding with the filing it came from
    findings = []
    for label, answer in zip(labels, answers):
        for item in answer.get("findings", []):
            findings.append({"filing": label, **item})
    return {"findings": findings}


def decide_more(state):
    # the LLM decides: read more (search for words, add older filings), or stop
    rounds = state["read_rounds"] + 1
    prompt = prompts.decide_more_prompt(state["case"], state["findings"], state["filings"], state["other_filings"], rounds)
    return {"more": ask_llm_for_json(prompt, prompts.SYSTEM, name=f"{state['adsh']}_decide{rounds}"), "read_rounds": rounds}


def after_decide(state):
    # loop 1's exit: read more only if the LLM asked for something and the round limit isn't reached
    more = state["more"]
    wants = more.get("searches") or more.get("older_filings")
    if not more.get("done") and wants and state["read_rounds"] <= MAX_READ_ROUNDS:
        return "read more"
    return "enough"


def search_more(state):
    # code: get the older filings the LLM asked for, and search every filing for its words
    more, others = state["more"], {f["adsh"]: f for f in state["other_filings"]}
    added = [with_url(state, {**others[a], "why": "asked for by the LLM"})
             for a in more.get("older_filings", [])[:3] if a in others]
    parts = [f"===== {f['form']} filed {f['date']} (older filing) =====\n"
             + steps.passages(filing_lines(state, f), f["form"], 30000) for f in added]
    terms = more.get("searches", [])[:6]
    if terms:
        for f in state["filings"] + added:
            hits = steps.search(filing_lines(state, f), terms, limit=8000)
            if hits.strip():
                parts.append(f"===== {f['form']} filed {f['date']}: lines around {', '.join(terms)} =====\n{hits}")
    return {"filings": state["filings"] + added,
            "other_filings": [f for f in state["other_filings"] if f["adsh"] not in {a["adsh"] for a in added}],
            "new_text": "\n\n".join(parts)[:60000]}


def read_more(state):
    # the LLM reads what search_more found and adds only the findings that are new
    if not state["new_text"].strip():
        return {}
    what = f"new passages (round {state['read_rounds']})"
    prompt = prompts.read_more_prompt(state["case"], what, state["new_text"], state["findings"])
    answer = ask_llm_for_json(prompt, prompts.SYSTEM, name=f"{state['adsh']}_readmore{state['read_rounds']}")
    new = [{"filing": f"extra reading, round {state['read_rounds']}", **item} for item in answer.get("findings", [])]
    return {"findings": state["findings"] + new}


# ---------- merging the findings (on with MERGE_FINDINGS=on) ----------
def merge_findings(state):
    # the LLM keeps one finding per fact and drops the ones that don't bear on the risk; it only picks numbers,
    # so every kept finding (its quote and filing) is exactly what the reading step wrote
    if os.environ.get("MERGE_FINDINGS") != "on" or not state["findings"]:
        return {}
    answer = ask_llm_for_json(prompts.merge_findings_prompt(state["case"], state["findings"]), prompts.SYSTEM,
                              name=f"{state['adsh']}_merge")
    keep = sorted({int(n) for n in answer.get("keep", []) if 1 <= int(n) <= len(state["findings"])})
    if not keep:
        return {}
    return {"findings": [state["findings"][n - 1] for n in keep], "findings_before_merge": state["findings"],
            "merge_dropped": answer.get("dropped", [])}


# ---------- judging: LLM ----------
def assess(state):
    # the LLM weighs the numbers and the findings: verdict, own risk, reasons, evidence against, timeline
    prompt = prompts.assess_prompt(state["case"], state["numbers"], state["findings"])
    return {"assessment": ask_llm_for_json(prompt, prompts.SYSTEM, name=f"{state['adsh']}_assess")}


# ---------- charts: the LLM decides and looks, code draws ----------
def plan_chart(state):
    # the LLM decides the next chart step; after a drawing it is shown that chart's image (or its error)
    log, last, images, note = state.get("chart_log", []), state.get("chart_last"), [], ""
    if last and last["error"]:
        note = f"Your code for chart {last['chart']} failed:\n{last['error']}"
    elif last:
        images = [os.path.join(state["folder"], "charts", log[last["chart"] - 1]["file"])]
        note = (f"The image is chart {last['chart']} as you drew it. Look at it: does it make its point clearly, "
                "and is anything misleading (axes, units, scale, labels)?")
    step = state["chart_steps"] + 1
    prompt = prompts.plan_chart_prompt(state["case"], state["assessment"], log, note)
    plan = ask_llm_for_json(prompt, prompts.SYSTEM, name=f"{state['adsh']}_chart{step}", images=images)
    return {"chart_plan": plan, "chart_steps": step}


def after_plan(state):
    # loop 2's exit: keep drawing while the LLM asks for new, fix or drop and the step limit isn't reached
    if state["chart_plan"].get("action") in ("new", "fix", "drop") and state["chart_steps"] < MAX_CHART_STEPS:
        return "draw"
    return "write"


def draw_chart(state):
    # code carries out the LLM's plan: drop marks a chart dropped, new adds one, fix redraws chart n
    folder = os.path.join(state["folder"], "charts")
    steps.save_chart_data(state, folder)
    plan, log = state["chart_plan"], list(state.get("chart_log", []))
    n = int(plan.get("chart") or 0)
    if plan["action"] == "drop":
        if 1 <= n <= len(log):
            log[n - 1] = {**log[n - 1], "status": "dropped"}
        return {"chart_log": log, "chart_last": None, "charts": kept(log)}
    # a new chart (or a fix of a chart that doesn't exist) gets the next number
    if not (plan["action"] == "fix" and 1 <= n <= len(log)):
        log.append({})
        n = len(log)
    name = f"chart_{n}"
    error = steps.draw_chart(plan.get("code", ""), name, folder)
    log[n - 1] = {"point": plan.get("point") or log[n - 1].get("point", ""),
                  "caption": plan.get("caption") or log[n - 1].get("caption", ""),
                  "code": plan.get("code", ""), "file": name + ".png", "status": "failed" if error else "ok", "error": error}
    return {"chart_log": log, "chart_last": {"chart": n, "error": error}, "charts": kept(log)}


def kept(log):
    # the (path, caption) of every chart that drew without an error and wasn't dropped
    return [(f"charts/{c['file']}", c["caption"]) for c in log if c["status"] == "ok"]


# ---------- the report: LLM writes, code checks ----------
def strip_fence(text):
    # the model sometimes wraps the markdown in ```markdown ... ```
    text = text.strip()
    return text.strip("`").removeprefix("markdown").strip() if text.startswith("```") else text


def write_report(state):
    # the LLM writes report.md; on a rewrite it also gets its last draft and the problems check_report found
    attempt = state["attempts"] + 1
    prompt = prompts.write_report_prompt(state["case"], state["numbers"], state["assessment"], state.get("charts", []),
                                         state["filings"], state.get("problems", []), state.get("report", ""))
    report = strip_fence(ask_llm(prompt, prompts.SYSTEM, name=f"{state['adsh']}_write{attempt}"))
    if os.environ.get("PLAIN_EDIT") in ("on", "v2"):
        # a second pass that only puts the remaining terms into plain words and makes each caption say what to see
        edited = strip_fence(ask_llm(prompts.plain_words_prompt(report), prompts.SYSTEM,
                                     name=f"{state['adsh']}_plain{attempt}"))
        links = re.findall(r"\]\(([^)]+)\)", report)
        if edited.count("## ") >= report.count("## ") and all(link in edited for link in links):
            report = edited  # kept only if every heading, link and chart path is still there
    open(os.path.join(state["folder"], "report.md"), "w").write(report)
    return {"report": report, "attempts": attempt}


def check_report(state):
    # code checks the report against the saved text of every filing and every number the agent computed or found
    folder = filings_folder(state)
    all_text = " ".join(open(os.path.join(folder, n)).read() for n in os.listdir(folder) if n.endswith(".txt"))
    known = json.dumps([state["numbers"], state["findings"]], default=str)
    urls = {f["url"] for f in state["filings"] if f.get("url")}
    return {"problems": steps.check_report(state["report"], all_text, known, state["case"]["filed"], urls)}


def after_check(state):
    # rewrite if the check found problems, otherwise stop
    if state["problems"] and state["attempts"] < MAX_WRITES:
        return "rewrite"
    return "done"


NODES = [setup_case, compute_numbers, choose_filings, get_passages,  # code: the facts
         read_filings, decide_more, search_more, read_more,          # reading (loop 1)
         merge_findings, assess,                                     # judging
         plan_chart, draw_chart,                                     # charts (loop 2)
         write_report, check_report]                                 # the report (loop 3)


def build_graph():
    # the nodes in order, with three loops: reading (1), charts (2) and rewriting (3)
    g = StateGraph(State)
    for fn in NODES:
        g.add_node(fn.__name__, fn)
    g.set_entry_point("setup_case")
    g.add_edge("setup_case", "compute_numbers")
    g.add_edge("compute_numbers", "choose_filings")
    g.add_edge("choose_filings", "get_passages")
    g.add_edge("get_passages", "read_filings")
    g.add_edge("read_filings", "decide_more")
    # loop 1: the LLM keeps reading until more reading would not change its view
    g.add_conditional_edges("decide_more", after_decide, {"read more": "search_more", "enough": "merge_findings"})
    g.add_edge("search_more", "read_more")
    g.add_edge("read_more", "decide_more")
    g.add_edge("merge_findings", "assess")
    g.add_edge("assess", "plan_chart")
    # loop 2: the LLM makes a chart, looks at it, and fixes, drops or adds charts until it is done
    g.add_conditional_edges("plan_chart", after_plan, {"draw": "draw_chart", "write": "write_report"})
    g.add_edge("draw_chart", "plan_chart")
    g.add_edge("write_report", "check_report")
    # loop 3: rewrite until the check passes (at most MAX_WRITES writes)
    g.add_conditional_edges("check_report", after_check, {"rewrite": "write_report", "done": END})
    return g.compile()


def run_case(adsh):
    # runs the whole graph on one report and returns the final state
    # recursion_limit is LangGraph's cap on steps; the loops' own limits stop well before it
    final = build_graph().invoke({"adsh": adsh}, {"recursion_limit": 100})
    # save every intermediate result (except the long texts) so each step can be checked
    keep = {k: v for k, v in final.items() if k not in ("texts", "report", "new_text")}
    json.dump(keep, open(os.path.join(final["folder"], "state.json"), "w"), indent=1, default=str)
    return final
