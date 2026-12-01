# Investigator agent as a LangGraph graph

This is the same job as the Claude Agent SDK ("harness") agent: explain why our XGBoost model scored a filing the way it did, and decide whether it is a real risk. It follows Pramukh's final prompt, cut into fixed steps. [docs/PROMPT_TO_GRAPH.md](docs/PROMPT_TO_GRAPH.md) shows which part of the prompt each step comes from.

## Folders

```
langgraph_agent/
├── README.md
├── code/       ← all the Python (start with graph.py; paths.py says where everything is)
├── docs/       ← how the prompt became a graph, and which node decides which rubric score
├── inputs/     ← what the agent and the judges are given; a run never changes it
└── outputs/    ← one folder per run, plus the saved LLM answers
```

**inputs/**

| Path | What it is |
|---|---|
| `model_scores.csv` | One row per 10-K and 10-Q (2023 to 2026): the model's probability and the 8 numbers it was given. Reports without a probability are still used for the company's history and its peers. This is the only data file the agent reads. |
| `prompts/` | Pramukh's final prompt (`.rtf` is the original from Teams) and Kunal's version with a source link for every point (`prompt_with_sources.txt`), which the graph follows. |
| `gold_standard/<adsh>/` | The 5 hand-made gold cases: `gold_report.md`, `key_facts.json` (the facts the rubric's Completeness and Relevance are scored against), the case and its sources. `case.json` holds the real outcome for evaluation only; the agent never reads this folder. |
| `evaluation_cases/` | Kunal and Pramukh's 15 checked reports (Nov 5). |
| `rubric/` | The investigator report rubric v2 (`.docx`, and `.txt` for the code). |

**outputs/**

| Path | What it is |
|---|---|
| `runs/<RUN>/cases/<adsh>/` | One run of the graph per case: `report.md`, `charts/`, `filings/` and `state.json` (every step's result). |
| `runs/<RUN>/judge/`, `runs/<RUN>/JUDGE_SUMMARY.md` | The judge's scores for that run. |
| `llm_calls/` | Every prompt and answer, shared by all runs. A prompt that didn't change isn't asked again (not in git). |

**code/**

| File | What it is |
|---|---|
| `graph.py` | The graph: the nodes, the edges between them, and the loops. Start reading here. |
| `steps.py` | The code steps: load the case, compute the numbers (with cash and runway), choose filings, cut out passages, draw charts, check quotes. |
| `prompts.py` | The prompts for the LLM steps (read a filing, decide to read more, assess, plan a chart, write the report), from Pramukh's prompt. |
| `llm.py` | `ask_llm(prompt)`: sends a prompt to Claude (Sonnet 5.5) through the Claude Agent SDK, with no tools, or saves it to a file (files mode). |
| `paths.py` | Where each input is read from and each output is written to. |
| `sec_tools.py` | Lists a company's filings and downloads one from SEC EDGAR. |
| `run.py` | Runs the graph on one or more reports. |
| `judge.py` | LLM as a judge: scores a report with the rubric (Explanation, Confidence, Charts, Clarity) using GPT 6.1 Sol through the Codex SDK. |
| `pending.py` | Files mode helper: which cases are ready to move on, and which prompts still need an answer. |

**docs/**: `PROMPT_TO_GRAPH.md` (which part of Pramukh's prompt each node comes from), `RUBRIC_TO_NODES.md` (which node decides which rubric category), `HOW_TO_ANSWER.md`, `EVIDENCE_MAP.md`, `AGENT_EVALUATION_PLAN.md`.

## Prompt versions (V1 to V4)

Only the prompts change between versions; the graph is the same (V4 also turns on two extra steps: merge findings and the plain-words edit). `run.py` picks the version with `VERSION=V1 ... V4` (default V4, the best). The reports of the 8 test companies for each version:

| Version | What changed | Reports |
|---|---|---|
| V1 | the original prompts | `outputs/runs/agent_start/cases/<adsh>/` |
| V2 | fixed risk topics when reading, rules against trusting a tiny model probability, a chart plan, verdict-format report | `outputs/runs/agent_final/cases/<adsh>/` |
| V3 | V2 + plain words, answer and reason first | `outputs/runs/agent_final_v10/cases/<adsh>/` |
| V4 | V3 + small signs of weakening, one finding per fact, a "how sure" line, a plain-words edit | `outputs/runs/agent_v12/cases/<adsh>/` |

## The graph

```
setup_case → compute_numbers → choose_filings → get_passages → read_filings → make_charts → assess → write_report → check_report
                                                                                                         ↑               │
                                                                                                         └── problems ───┘
```

- **Code nodes** (no model): `setup_case`, `compute_numbers`, `choose_filings`, `get_passages`, `make_charts`, `check_report`.
- **LLM nodes**: `read_filings` (one call per 10-K/10-Q, plus one call for all the 8-Ks), `assess`, `write_report`.
- **The state** is one dict that every node adds to. `state.json` saves it, so you can see exactly what each step produced.

## How to run

Uses an environment with pandas, matplotlib, BeautifulSoup, requests, `langgraph` and `claude-agent-sdk`. Claude Code must be signed in. The SEC asks for a name and email with every request, so set it first:

```bash
export SEC_USER_AGENT="Your Name your.email@school.edu"
cd langgraph_agent
RUN=dev python code/run.py 0001078207-23-000108      # one case (about 4 minutes), saved in outputs/runs/dev/
python code/judge.py outputs/runs/dev/cases/0001078207-23-000108/report.md   # score one report with the rubric
```

**Using Claude in the app instead of the SDK:** run with `LLM_BACKEND=files`. Each LLM step then saves its prompt as `outputs/llm_calls/<adsh>_<step>_<id>.prompt.md` and stops. Claude in the app writes each answer to the matching `.answer.md`, and you run the same command again. Steps that already have answers are not asked again, so each run moves the graph forward: read → assess → write → (rewrite) → done.

```bash
LLM_BACKEND=files RUN=dev python code/run.py <adsh> ...   # run, write the answers, run again
```
