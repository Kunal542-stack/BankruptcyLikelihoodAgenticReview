import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
history = pd.read_csv("data/history.csv")  # the company's reports up to this one: the 8 inputs (per year, 10-Qs annualized)
peers = pd.read_csv("data/peers.csv")      # same-industry peers at about the same date: the same 8 inputs
facts = json.load(open("data/facts.json"))  # case, numbers, cash, assessment (verdict, reasons, timeline)

h = history.copy()
h['ddate'] = h['ddate'].astype(str)
h = h.sort_values('ddate').drop_duplicates(subset=['ddate','form']).tail(8)
labels = [pd.to_datetime(d, format='%Y%m%d').strftime('%b %Y') + '\n' + str(f) for d, f in zip(h['ddate'], h['form'])]
ocf = h['operating_cash_flow'].astype(float) / 1e6
ni = h['net_income'].astype(float) / 1e6
x = np.arange(len(h))
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(x, ocf, marker='o', color='tab:blue', linewidth=2, label='Operating cash flow (annualized)')
ax.plot(x, ni, marker='s', color='tab:gray', linewidth=1.5, linestyle='--', label='Net income (annualized)')
ax.axhline(0, color='red', linewidth=2, label='Danger line: zero cash flow')
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=8)
ax.set_ylabel('USD millions')
if ocf.min() < 0:
    title = 'Operating cash flow dipped below zero in one report'
else:
    title = 'Operating cash flow stays well above zero'
ax.set_title(title, fontsize=11)
lo = min(ocf.min(), ni.min(), 0)
hi = max(ocf.max(), ni.max(), 0)
pad = (hi - lo) * 0.15
ax.set_ylim(lo - pad, hi + pad * 3)
ax.legend(loc='upper left', fontsize=7, ncol=1, frameon=False)
ax.grid(axis='y', alpha=0.3)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
