# Bankruptcy Likelihood and Explanation

DS5500 capstone project by Kunal Deb, Pavanchytanya Dharmapuri and Pramukh Venkatesh Koushik.

We predict whether a US public company will file for bankruptcy within a year of one of its 10-K or 10-Q reports, using only free SEC data. Then an agent reads the company's filings and writes a short report on why the risk is high or low.

## What's in the repo

| Folder or file | What it is |
|---|---|
| `sota_model/` | The model: collecting the data, building the dataframe, XGBoost, feature reduction and the test results |
| `langgraph_agent/` | The investigator agent and the reports it wrote |
| `sota_model/agent/shared/risk_scores_calibrated.csv` | The final model's probabilities for the agent, saved by `final_model_test.ipynb` (made when you run it, not stored in the repo) |
| The `archive` branch | Our first version (8 variables, 2023 to 2026) and the older code, kept for reference |

## The model (`sota_model/`)

**The label:** 1 if the company filed a bankruptcy 8-K (Item 1.03) in the 365 days after the report, otherwise 0.

**The data:** the SEC Financial Statement Data Sets from 2009 to 2026 and the SEC full text search (bankruptcy 8-Ks, late filing notices, warning phrases like "going concern"). That gives 364,407 reports with a known answer, 2,698 of them followed by a bankruptcy.

The notebooks, in the order they run:

1. `collect_data.ipynb`: downloads the SEC data
2. `build_dataframe.ipynb`: one row per report, the label and 130 features
3. `xgboost_model.ipynb`: XGBoost and the calibrated probabilities for the agent
4. `feature_reduction.ipynb`: 129 features down to 78, chosen on 2019 to 2021
5. `final_model_test.ipynb`: the final model, trained on 2009 to 2021 and tested on 2023 to 2025
6. `test_analysis.ipynb`: precision and recall, the top 1%, a balanced test and the Altman Z'' baseline

**Results on 2023 to 2025** (63,767 reports, 600 followed by a bankruptcy):

| Model | ROC-AUC | PR-AUC |
|---|---|---|
| Altman Z'' score alone | 0.774 | 0.021 |
| Logistic regression, 129 features | 0.905 | 0.123 |
| XGBoost, 129 features | 0.914 | 0.151 |
| XGBoost, 78 features (final) | 0.915 | 0.153 |

A random model gets a PR-AUC of 0.009. If we flag the riskiest 1% of reports, 21% of them went bankrupt and they cover 23% of all bankruptcies.

## The agent (`langgraph_agent/`)

The agent takes one report and the model's probability, downloads the company's filings from SEC EDGAR and reads them with Claude Sonnet 5.5. It weighs the evidence for and against, draws charts and writes a report where every point links to the filing it came from. Before the report is done, code checks that every quote and number is really in the filings.

We tried four prompt versions (V1 to V4). Only the prompts change between them; V4 is the best and the default. The reports for our 8 test companies are in `langgraph_agent/outputs/runs/`:

| Version | Folder | Average rubric score (1 to 5) | Right risk call |
|---|---|---|---|
| V1 | `agent_start` | 3.80 | 6 of 8 |
| V2 | `agent_final` | 3.84 | 7 of 8 |
| V3 | `agent_final_v10` | 3.91 | 7 of 8 |
| V4 | `agent_v12` | 4.61 | 7 of 8 |

The rubric (`langgraph_agent/inputs/rubric/`) scores clarity, evidence, explanation, charts, confidence, completeness and relevance. `langgraph_agent/code/judge.py` is our LLM as a judge: it scores a report with the rubric using GPT 6.1 Sol through the Codex SDK.

## How to run

The SEC asks for a name and email with every request, so set this first:

```bash
export SEC_USER_AGENT="Your Name your.email@school.edu"
```

**The model:** run the notebooks in `sota_model/` in order. The SEC zip files (about 7 GB) and the dataframe are not in the repo; step 1 downloads the zips and step 2 builds the dataframe.

**The agent** (needs `langgraph`, `claude-agent-sdk` and a Claude Code login; the judge needs `openai-codex` and a Codex login):

```bash
cd langgraph_agent
VERSION=V4 python code/run.py 0001078207-23-000108                  # one report, about 4 minutes
python code/judge.py outputs/runs/dev/cases/0001078207-23-000108/report.md   # score it with the rubric
```

More detail is in `sota_model/README.md` and `langgraph_agent/README.md`.
