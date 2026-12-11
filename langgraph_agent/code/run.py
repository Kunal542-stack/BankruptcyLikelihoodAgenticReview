# Run the graph agent on one or more reports:  python code/run.py <adsh> [<adsh> ...]
# Each case is saved in outputs/runs/<RUN>/cases/<adsh>/: report.md, charts/, filings/ and state.json (every step's result).
# Pick the prompt version with VERSION=V1 ... V4 (default V4, the best one) and name the run with RUN=<name> (default "dev").
import os
import sys
import time

# The four prompt versions we compared. Each one says which prompt every LLM step uses; the prompts are in prompts.py.
#   V1: the original prompts
#   V2: a fixed list of risk topics when reading, rules against trusting a tiny model probability, a chart plan, verdict-format report
#   V3: V2 + plain words, with the answer and its reason in the first two sentences
#   V4: V3 + small signs of weakening when reading, one finding per fact (merge), a "how sure" line, a plain-words edit
VERSIONS = {
    "V1": {"READ_PROMPT": "current", "ASSESS_PROMPT": "current", "CHART_PROMPT": "current", "WRITE_PROMPT": "current"},
    "V2": {"READ_PROMPT": "v4", "ASSESS_PROMPT": "v3", "CHART_PROMPT": "v5", "WRITE_PROMPT": "v8"},
    "V3": {"READ_PROMPT": "v4", "ASSESS_PROMPT": "v3", "CHART_PROMPT": "v5", "WRITE_PROMPT": "v10"},
    "V4": {"READ_PROMPT": "v5", "ASSESS_PROMPT": "v3", "CHART_PROMPT": "v5", "WRITE_PROMPT": "v11",
           "MERGE_FINDINGS": "on", "PLAIN_EDIT": "on"},
}
for setting, value in VERSIONS[os.environ.get("VERSION", "V4")].items():
    os.environ.setdefault(setting, value)  # a setting given directly still wins

# imported only now, after the version's settings are in place
from graph import run_case  # noqa: E402
from llm import NeedAnswers  # noqa: E402

for adsh in sys.argv[1:]:
    start = time.time()
    try:
        final = run_case(adsh)
        status = "ok" if not final["problems"] else f"{len(final['problems'])} problems left"
        print(f"{adsh}: {final['case']['name']}  {len(final['filings'])} filings, {len(final['findings'])} findings, "
              f"verdict {final['assessment'].get('verdict')}, {status}, {time.time() - start:.0f}s", flush=True)
    except NeedAnswers as e:
        # "files" mode: the prompts are saved, run again after the answers are written
        print(f"{adsh}: WAITING {e}", flush=True)
    except Exception as e:
        print(f"{adsh}: FAILED {type(e).__name__}: {e}", flush=True)
