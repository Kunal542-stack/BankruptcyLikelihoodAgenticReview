# LLM as a judge: scores investigator reports with our rubric, through the Codex SDK (GPT 6.1 Sol).
# These are the exact prompts used to score V1 to V4:
#   JUDGE    -> Explanation, Confidence, Charts (the judge also sees the chart images)
#   CLARITY  -> Clarity
# Each prompt is asked 3 times. Explanation, Confidence and Charts keep the middle score of the 3; Clarity averages
# the share of terms explained and turns it into a score with the rubric's bands.
import glob
import json
import os
import sys

from openai_codex import ApprovalMode, Codex, CodexConfig, LocalImageInput, Sandbox, TextInput

import paths

MODEL = "gpt-6.1-sol"
SYSTEM = "You are a strict, fair evaluator of financial analysis reports."

JUDGE = """You are scoring a bankruptcy-risk report with the rubric below. The chart images in the report are attached
in order (chart 1 first). Score only what the report and its charts show. For each category give the level and one
sentence saying why.

- explanation: 1 points do not connect; 2 sections are stated but do not support one another; 3 they support one
  another but read like a list; 4 they add up and match the model's inputs, evidence against is only stated; 5 they add
  up, match the model's inputs, and the evidence against is weighed and answered.
- confidence: 1 not stated; 2 contradicts the evidence; 3 fits the evidence, no explanation; 4 fits the evidence, short
  explanation; 5 fits the evidence, explained against the model's probability, with what could not be checked and what
  would change it.
- charts: 1 no charts; 2 charts unrelated to the report; 3 readable but adds nothing beyond the text; 4 supports one main
  point; 5 each chart supports a main point and its caption says what to see. A chart that is unreadable (garbled
  title, overlapping labels) can't score above 2.

Return JSON: {"explanation": n, "explanation_why": "one sentence", "confidence": n, "confidence_why": "one sentence",
"charts": n, "charts_why": "one sentence", "per_chart": [{"chart": 1, "point": "what it shows", "readable": true,
"supports": "the report point it supports, or none", "caption_says_what_to_see": true}]}"""

CLARITY = """You are checking whether a bankruptcy-risk report is clear to a reader with no finance background.

1. answer_first: do the first two sentences say whether the company is at risk of bankruptcy and why? true or false
2. terms: every financial, accounting, legal or model term the report itself uses that such a reader would not know
   (for example covenant, revolver, going concern, EBITDA, liquidity, annualized, percentile, base rate, impairment,
   DIP financing, 10-K). Write each term exactly as it appears in the report, once, and say whether the report makes
   its meaning clear where it first appears (in brackets, by a plain description, or by an example).
   Not terms, so leave them out:
   - plain everyday words, including plain phrases written in place of a term (for example "bank credit line",
     "money it owes", "cash from running the business", "a broken loan promise")
   - names of the company, its products and its business units
   - anything inside quotation marks (word-for-word quotes from the filings, which the report must keep as they are)

Return JSON: {"answer_first": true, "terms": [{"term": "as written in the report", "explained": true}]}

Answer with JSON only, no other text."""


# a clean Codex folder (only a link to the Codex login), so no plugins or tools from your own Codex setup are loaded
CODEX_HOME = os.path.join(paths.ROOT, "outputs", "codex_home")


def ask(prompt, images=()):
    # one call to Codex with the prompt and the chart images, returning the JSON answer
    folder = os.path.join(CODEX_HOME, "work")
    os.makedirs(folder, exist_ok=True)
    with Codex(CodexConfig(cwd=folder, env={**os.environ, "CODEX_HOME": CODEX_HOME})) as codex:
        thread = codex.thread_start(model=MODEL, base_instructions=SYSTEM, sandbox=Sandbox.read_only,
                                    approval_mode=ApprovalMode.deny_all, ephemeral=True, cwd=folder)
        answer = thread.run([TextInput(prompt)] + [LocalImageInput(os.path.abspath(i)) for i in images]).final_response
    return json.loads(answer[answer.find("{"): answer.rfind("}") + 1])


def band(share):
    # the rubric's bands: under 25% -> 1, 25-49% -> 2, 50-74% -> 3, 75-89% -> 4, 90% or more -> 5
    return 1 + sum(share >= cut for cut in (0.25, 0.5, 0.75, 0.9))


def judge(report_path):
    # the four rubric scores for one report.md (its charts are read from the charts/ folder next to it)
    report = open(report_path).read()
    charts = sorted(glob.glob(os.path.join(os.path.dirname(report_path), "charts", "*.png")))
    scores = {}

    # Explanation, Confidence, Charts: 3 passes, keep the middle score
    passes = [ask(f"{JUDGE}\n\n===== REPORT =====\n{report}" + ("" if k == 0 else f"\n\n(Scoring pass {k + 1}.)"), charts)
              for k in range(3)]
    for category in ["explanation", "confidence", "charts"]:
        scores[category.capitalize()] = sorted(int(p[category]) for p in passes)[1]

    # Clarity: 3 passes, average the share of terms explained, and check whether the first two sentences answer the question
    passes = [ask(f"{CLARITY}\n\n===== REPORT =====\n{report}" + ("" if k == 0 else f"\n\n(Checking pass {k + 1}.)"))
              for k in range(3)]
    shares = [sum(t["explained"] for t in p["terms"]) / max(len(p["terms"]), 1) for p in passes]
    answer_first = sum(p["answer_first"] for p in passes) >= 2
    scores["Clarity"] = min(band(sum(shares) / 3), 5 if answer_first else 3)
    return scores


if __name__ == "__main__":
    for path in sys.argv[1:]:
        scores = judge(path)
        json.dump(scores, open(os.path.join(os.path.dirname(path), "judge.json"), "w"), indent=1)
        print(path, scores)
