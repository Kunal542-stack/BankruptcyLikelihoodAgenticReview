# Bankruptcy Likelihood and Explanation

DS5500 Capstone project by Kunal Deb, Pavanchytanya Dharmapuri and Pramukh Venkatesh Koushik.

A lot of companies keep running while their financial problems pile up, and when they do file for bankruptcy, it is the employees, lenders, suppliers and investors who get hurt. We wanted to see if public SEC data can flag companies with a high likelihood of bankruptcy, and explain why in a report that someone without a finance background can follow.

The project has two parts. First, an XGBoost model gives every 10-K (annual financial report) and 10-Q (quarterly financial report) a probability that the company files for bankruptcy within the next 365 days. Then, for the reports the model flags, an agent reads the company's filings and writes a short report on why the risk is high or low, with a link to the filing behind each point.

## What Is In The Repo

- `sota_model/`: everything for the model, from downloading the data to the final test. More detail is in `sota_model/README.md`.
- `langgraph_agent/`: the investigator agent, its prompts, the rubric, and the reports it wrote. More detail is in `langgraph_agent/README.md`.
- The `archive` branch has our first version (8 variables, 2023 to 2026) and the older code, if you want to look back at it.

## The Data

We use the SEC Financial Statement Data Sets from 2009 Q1 to 2026 Q3, which have the numbers from every 10-K and 10-Q, along with the SEC full text search. A report gets a label of 1 if the company files an 8-K with Item 1.03 (the bankruptcy filing) within 365 days after it, and 0 otherwise.

After cleaning, we have 364,407 reports with a known answer, and only 2,698 of them are followed by a bankruptcy, so the data is very imbalanced. For each report we build 130 variables, like the base financial numbers, ratios, trends over time, industry ranks, late filing notices and warning phrases such as "going concern".

## The Model

We train on 2009 to 2021 and test on 2023 to 2025 (63,767 reports, 600 of them followed by a bankruptcy), leaving 2022 out as a gap so every training answer is known. We handle the imbalance with class weights, cut the features down from 129 to 78 with feature reduction, and use Platt scaling to turn the model's scores into probabilities.

Results on the 2023 to 2025 test set:

| Model | ROC-AUC | PR-AUC |
|---|---|---|
| Altman Z'' score alone | 0.774 | 0.021 |
| Logistic regression, 129 features | 0.905 | 0.123 |
| XGBoost, 129 features | 0.914 | 0.151 |
| XGBoost, 78 features (final) | 0.915 | 0.153 |

A random model would get a PR-AUC of about 0.009, so ours is about 16 times better. If we flag the riskiest 1% of reports, about 1 in 5 of them (21%) went bankrupt within a year, and those flags catch 23% of all the bankruptcies.

Since bankruptcies are so rare, we also tested the model on a balanced set with as many healthy reports as bankrupt ones. There it gets a precision of 0.856, a recall of 0.823 and an F1 of 0.839, which tells us the low PR-AUC mostly comes from how rare bankruptcies are, and not from a weak model.

## The Agent

The agent does not explain how the model works; the SHAP results in `final_model_test.ipynb` do that. What the agent does is take a report and the model's probability, download the company's filings from SEC EDGAR, and check whether the text in those filings backs up the probability or not. It is built with LangGraph and uses Claude Sonnet 5.5 for every LLM step. It reads the filings, decides if it needs to read more, weighs the evidence for and against, draws charts, and writes the report. Before the report is done, code checks that every quote, link and number is really in the filings.

We went through four prompt versions (V1 to V4) and scored the reports for 8 companies with our own rubric, which covers clarity, evidence, explanation, charts, confidence, completeness and relevance, each from 1 to 5. As a second rater, an LLM judge from a different model family (GPT 6.1 Sol) scored the same reports with the same rubric.

| Version | Reports in `langgraph_agent/outputs/runs/` | Our average score | Right risk call |
|---|---|---|---|
| V1 | `agent_start` | 3.80 | 6 of 8 |
| V2 | `agent_final` | 3.84 | 7 of 8 |
| V3 | `agent_final_v10` | 3.91 | 7 of 8 |
| V4 | `agent_v12` | 4.61 | 7 of 8 |

V4 scored the best with both raters (4.61 from us and 4.54 from the LLM judge, against 3.73 to 3.95 for V1 to V3), so it is our final agent and the default.

## How To Run

The SEC asks for a name and email with every request, so set this first:

```bash
export SEC_USER_AGENT="Your Name your.email@school.edu"
```

For the model, run the notebooks in `sota_model/` in order. The SEC zip files (about 7 GB) and the dataframe are not in the repo, so `collect_data.ipynb` downloads the zips and `build_dataframe.ipynb` builds the dataframe. At the end, `final_model_test.ipynb` saves the final model's probabilities in `langgraph_agent/inputs/model_scores_calibrated.csv`, the file the agent reads.

For the agent, you need `langgraph`, `claude-agent-sdk` and a Claude Code login (the judge also needs `openai-codex` and a Codex login):

```bash
cd langgraph_agent
VERSION=V4 python code/run.py 0001078207-23-000108                          # one report, about 4 minutes
python code/judge.py outputs/runs/dev/cases/0001078207-23-000108/report.md   # score it with the rubric
```
