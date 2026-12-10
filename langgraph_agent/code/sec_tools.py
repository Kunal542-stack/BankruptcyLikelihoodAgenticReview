# The team's SEC helper (agent/sec_tools.py), kept here so the graph doesn't depend on a folder outside langgraph_agent.
# The SEC asks for a name and email with every request: set it once before running,
#   export SEC_USER_AGENT="Your Name your.email@school.edu"
import json
import os
import time

import pandas as pd
import requests


def headers():
    # read when a request is made, so importing this file works without the variable
    if not os.environ.get("SEC_USER_AGENT"):
        raise RuntimeError("set SEC_USER_AGENT to your name and email first (the SEC asks for it)")
    return {"User-Agent": os.environ["SEC_USER_AGENT"]}


CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "outputs", "sec_cache")


def get_json(url, name):
    # SEC JSON (a company's filing list or its XBRL facts), saved once in outputs/sec_cache/ so later runs reuse it
    path = os.path.join(CACHE, name + ".json")
    if os.path.exists(path):
        return json.load(open(path))
    time.sleep(0.15)  # SEC allows at most 10 requests a second
    data = requests.get(url, headers=headers(), timeout=60).json()
    os.makedirs(CACHE, exist_ok=True)
    json.dump(data, open(path, "w"))
    return data


def company_filings(cik):
    # the SEC keeps a list of every filing a company made, with the name of each filing's main document
    recent = get_json(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json", f"submissions_{int(cik)}")
    recent = recent["filings"]["recent"]
    return pd.DataFrame({"date": recent["filingDate"], "form": recent["form"], "adsh": recent["accessionNumber"],
                         "items": recent["items"], "document": recent["primaryDocument"]})


def download(cik, adsh, folder):
    # save the filing's main document (the 10-K, 10-Q or 8-K itself) in the folder
    table = company_filings(cik)
    document = table.loc[table["adsh"] == adsh, "document"].iloc[0]
    time.sleep(0.15)
    url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{adsh.replace('-', '')}/{document}"
    os.makedirs(folder, exist_ok=True)
    path = f"{folder}/{adsh}_{document}"
    with open(path, "wb") as f:
        f.write(requests.get(url, headers=headers(), timeout=60).content)
    print("saved", path)
