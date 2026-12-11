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
k = h[h['form'].astype(str).str.upper().str.startswith('10-K')].copy()
k = k.sort_values('ddate').drop_duplicates('ddate', keep='last')
if len(k) < 2:
    k = h.sort_values('ddate').drop_duplicates('ddate', keep='last').tail(6)
k['yr'] = k['ddate'].str[:4]
x = np.arange(len(k))
w = 0.38
fig, ax = plt.subplots(figsize=(7, 3.5))
ni = k['net_income'].astype(float) / 1e6
ocf = k['operating_cash_flow'].astype(float) / 1e6
b1 = ax.bar(x - w/2, ni, w, label='Net income', color='#4c72b0')
b2 = ax.bar(x + w/2, ocf, w, label='Operating cash flow', color='#55a868')
ax.axhline(0, color='black', linewidth=0.8)
ax.set_xticks(x)
ax.set_xticklabels(k['yr'])
ax.set_xlabel('Fiscal year (10-K period end)')
ax.set_ylabel('US$ millions')
ax.set_title('Cash flow stays strongly positive every year, even when net income dips', fontsize=10)
for bars in (b1, b2):
    for r in bars:
        v = r.get_height()
        ax.annotate(f'{v:,.0f}', (r.get_x() + r.get_width()/2, v), ha='center', va='bottom' if v >= 0 else 'top', fontsize=7, xytext=(0, 2 if v >= 0 else -2), textcoords='offset points')
ax.legend(frameon=False, fontsize=8)
ax.spines[['top', 'right']].set_visible(False)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
