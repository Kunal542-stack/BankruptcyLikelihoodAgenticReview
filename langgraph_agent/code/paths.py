# Where everything is read from and written to. Every other file takes its folders from here.
#
# inputs/                       what the agent and the judges are given (nothing in it is changed by a run)
#   model_scores_calibrated.csv  one row per 10-K / 10-Q: the XGBoost model's calibrated probability and the numbers
#   prompts/                    Prompts for the LLM steps, source links for the SEC filings
#   evaluation_cases/           the 15 checked reports
#   rubric/                     the investigator report rubric
# outputs/
#   runs/<RUN>/cases/<adsh>/    one run of the graph: report.md, charts/, state.json
#   runs/<RUN>/judge/           the judge's scores for that run
#   llm_calls/                  every prompt and answer, shared by all runs (an unchanged prompt is not asked again)
#   filings/<adsh>/             the SEC filings each case read, downloaded once
#   sec_cache/                  the SEC's filing lists and XBRL facts, downloaded once
#
# Pick the run's name with the RUN environment variable, for example RUN=read_v2 python code/run.py <adsh>
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # the langgraph_agent folder
INPUTS = os.path.join(ROOT, "inputs")
# the XGBoost model's calibrated probabilities; set MODEL_SCORES to use another file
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
