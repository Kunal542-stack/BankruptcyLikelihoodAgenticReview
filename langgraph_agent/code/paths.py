# Where everything is read from and written to. Every other file takes its folders from here.
#
# inputs/                 what the agent and the judges are given (nothing in it is changed by a run)
#   model_scores.csv      one row per 10-K / 10-Q: the model's probability and the 8 numbers it was given
#   prompts/              Pramukh's prompt and Kunal's version with source links
#   gold_standard/<adsh>/ the 5 hand-made gold cases: gold_report.md and key_facts.json (for the rubric)
#   harness_reports/<adsh>/ the 15 Claude Agent SDK ("harness") reports the first judge compares against
#   rubric/               the investigator report rubric (v2)
# outputs/
#   runs/<RUN>/cases/<adsh>/  one run of the graph: report.md, charts/, state.json
#   runs/<RUN>/judge/         the judge's scores for that run
#   llm_calls/                every prompt and answer, shared by all runs (a prompt that didn't change is not asked again)
#   filings/<adsh>/           the SEC filings each case read, downloaded once
#   sec_cache/                the SEC's filing lists and XBRL facts, downloaded once
#
# Pick the run's name with the RUN environment variable, for example RUN=read_v2 python code/run.py <adsh>
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the langgraph_agent folder
INPUTS = os.path.join(ROOT, "inputs")
# the new XGBoost model's calibrated probabilities (model_scores.csv has the old team model's scores)
MODEL_SCORES = os.environ.get("MODEL_SCORES", os.path.join(INPUTS, "model_scores_calibrated.csv"))
GOLD_STANDARD = os.path.join(INPUTS, "gold_standard")
HARNESS_REPORTS = os.path.join(INPUTS, "harness_reports")
RUBRIC = os.path.join(INPUTS, "rubric")

RUN = os.environ.get("RUN", "dev")
RUN_FOLDER = os.path.join(ROOT, "outputs", "runs", RUN)
CASES = os.path.join(RUN_FOLDER, "cases")
JUDGE = os.path.join(RUN_FOLDER, "judge")
LLM_CALLS = os.path.join(ROOT, "outputs", "llm_calls")
FILINGS = os.path.join(ROOT, "outputs", "filings")  # downloaded once, shared by every run (not in git)
