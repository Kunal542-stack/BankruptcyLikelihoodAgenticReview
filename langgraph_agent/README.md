
# Investigator agent as a LangGraph graph

This is the same job as the Claude Agent SDK ("harness") agent: explain why our XGBoost model scored a filing the way it did, and decide whether it is a real risk. It follows Pramukh's final prompt, cut into fixed steps. [docs/PROMPT_TO_GRAPH.md](docs/PROMPT_TO_GRAPH.md) shows which part of the prompt each step comes from.

## Folders

```
langgraph_agent/
├── README.md
├── code/       ← all the Python (start with graph.py; paths.py says where everything is)
├── docs/       ← how the prompt became a graph, and how the agent is evaluated
├── inputs/     ← what the agent and the judges are given; a run never changes it
└── outputs/    ← one folder per run, plus the saved LLM answers and downloads
```

**inputs/**

| Path | What it is |
|---|---|
| `model_scores_calibrated.csv` | One row per 10-K and 10-Q (2023 to 2026): the XGBoost model's calibrated probability and the 8 numbers it was given. Reports without a probability are still used for the company's history and its peers. This is the only data file the agent reads. |
| `prompts/` | Pramukh's final prompt (`.rtf` is the original from Teams) and Kunal's version with a source link for every point (`prompt_with_sources.txt`), which the graph follows. |
| `evaluation_cases/` |15 checked reports (Nov 5). |
| `rubric/` | The investigator report rubric  (`.docx`, and `.txt` for the code). |


**outputs/**

| Path | What it is |
|---|---|
| `runs/<RUN>/cases/<adsh>/` | One run of the graph per case: `report.md`, `charts/` and `state.json` (every step's result). |
| `runs/<RUN>/judge/` | The judge's scores for that run (`judge.py` also saves a `judge.json` next to each report). |
| `llm_calls/` | Every prompt and answer, shared by all runs. A prompt that didn't change isn't asked again (not in git). |
| `filings/<adsh>/`, `sec_cache/` | The SEC filings and SEC data, downloaded once and shared by every run (not in git). |

**code/**

| File | What it is |
|---|---|
| `graph.py` | The graph: the nodes, the edges between them, and the loops. Start reading here. |
| `steps.py` | The code steps: load the case, compute the numbers (with cash and runway), choose filings, cut out passages, draw charts, check the report. |
| `prompts.py` | The prompt for every LLM step, from Pramukh's prompt, with each version we tried. |
| `llm.py` | `ask_llm(prompt)`: sends a prompt to the model (Claude Sonnet 5.5 by default) and saves the prompt and answer. |
| `paths.py` | Where each input is read from and each output is written to. |
| `sec_tools.py` | Lists a company's filings and downloads one from SEC EDGAR. |
| `run.py` | Runs the graph on one or more reports, with the prompt version you pick. |
| `judge.py` | LLM as a judge: scores a report with the rubric (Explanation, Confidence, Charts, Clarity) using GPT 6.1 Sol through the Codex SDK. |
| `pending.py` | Files mode helper: which cases are ready to move on, and which prompts still need an answer. |

**docs/**: `PROMPT_TO_GRAPH.md` (which part of the prompt each node comes from), `EVIDENCE_MAP.md` (what the agent should look for in the filings, and where), `AGENT_EVALUATION_PLAN.md` (how the agent is evaluated), `HOW_TO_ANSWER.md` (instructions for answering prompt files in files mode) and `walkthrough.html` (from the prompt to the running graph).

## The graph

```
setup_case → compute_numbers → choose_filings → get_passages → read_filings → decide_more ──enough──→ merge_findings → assess
                                                                                  ↑      │
                                                                                  │  read more
                                                                                  │      ↓
                                                                     read_more ← search_more

assess → plan_chart ──write──→ write_report → check_report ──done──→ END
            ↑     │                 ↑               │
            │   draw                └── rewrite ────┘
            │     ↓
         draw_chart
```

- **Loop 1, reading:** the LLM decides whether to search for more words or read older filings (at most 3 extra rounds).
- **Loop 2, charts:** the LLM plans a chart, code draws it, and the LLM looks at the picture and adds, fixes or drops charts (at most 8 decisions).
- **Loop 3, the report:** code checks every quote, link and dollar amount, and the LLM rewrites until the check passes (at most 3 writes).
- **Code nodes** (no model): `setup_case`, `compute_numbers`, `choose_filings`, `get_passages`, `search_more`, `draw_chart`, `check_report`.
- **LLM nodes**: `read_filings` (one call per 10-K/10-Q, plus one call for all the 8-Ks), `decide_more`, `read_more`, `merge_findings` (V4 only), `assess`, `plan_chart`, `write_report` (in V4 followed by a plain-words edit).
- **The state** is one dict that every node adds to. `state.json` saves it, so you can see exactly what each step produced.

## Prompt versions (V1 to V4)

Only the prompts change between versions; the graph is the same (V4 also turns on two extra steps: merge findings and the plain-words edit). `run.py` picks the version with `VERSION=V1 ... V4` (default V4, the best). The reports of the 8 test companies for each version:

| Version | What changed | Reports |
|---|---|---|
| V1 | the original prompts | `outputs/runs/agent_start/cases/<adsh>/` |
| V2 | fixed risk topics when reading, rules against trusting a tiny model probability, a chart plan, verdict-format report | `outputs/runs/agent_final/cases/<adsh>/` |
| V3 | V2 + plain words, answer and reason first | `outputs/runs/agent_final_v10/cases/<adsh>/` |
| V4 | V3 + small signs of weakening, one finding per fact, a "how sure" line, a plain-words edit | `outputs/runs/agent_v12/cases/<adsh>/` |

Which prompt each version uses for each step is in `VERSIONS` at the top of `run.py`; the prompts themselves are in `prompts.py`.

## How to run

You need Python with `pandas`, `matplotlib`, `beautifulsoup4`, `requests`, `langgraph` and `claude-agent-sdk`, and Claude Code signed in. The judge also needs the Codex Python SDK (`openai_codex`) and a Codex login. The SEC asks for a name and email with every request, so set it first:

```bash
export SEC_USER_AGENT="Your Name your.email@school.edu"
cd langgraph_agent
RUN=dev python code/run.py 0001078207-23-000108      # one case with V4 (about 4 minutes), saved in outputs/runs/dev/
VERSION=V1 RUN=v1_test python code/run.py 0001078207-23-000108   # the same case with the V1 prompts
python code/judge.py outputs/runs/dev/cases/0001078207-23-000108/report.md   # score one report with the rubric
```

Other settings: `LLM_MODEL` picks the model (default `claude-sonnet-5-5`), and a single prompt can be swapped without changing the rest, for example `CHART_PROMPT=t4`.

**Using Claude in the app instead of the SDK:** run with `LLM_BACKEND=files`. Each LLM step then saves its prompt as `outputs/llm_calls/<adsh>_<step>_<id>.prompt.md` and stops. Claude in the app writes each answer to the matching `.answer.md`, and you run the same command again. Steps that already have answers are not asked again, so each run moves the graph forward: read → assess → write → (rewrite) → done.

```bash
LLM_BACKEND=files RUN=dev python code/run.py <adsh> ...   # run, write the answers, run again
python code/pending.py                                   # which cases are ready, which prompts need an answer
```
