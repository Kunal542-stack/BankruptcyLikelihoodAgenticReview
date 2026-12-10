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
k = h[h['form'].astype(str).str.upper().str.startswith('10-K')].drop_duplicates('ddate').sort_values('ddate').tail(6)
if len(k) < 2:
    k = h.sort_values('ddate').tail(6)
years = [d[:4] for d in k['ddate']]
x = np.arange(len(k))
w = 0.38
fig, ax = plt.subplots(figsize=(7, 3.5))
b1 = ax.bar(x - w/2, k['net_income']/1e6, w, label='Net income', color='#4c72b0')
b2 = ax.bar(x + w/2, k['operating_cash_flow']/1e6, w, label='Operating cash flow', color='#55a868')
ax.axhline(0, color='black', lw=0.8)
for bars in (b1, b2):
    for r in bars:
        v = r.get_height()
        ax.annotate(f'{v:.1f}', (r.get_x() + r.get_width()/2, v), ha='center',
                    va='bottom' if v >= 0 else 'top', fontsize=8,
                    xytext=(0, 2 if v >= 0 else -2), textcoords='offset points')
ax.set_xticks(x)
ax.set_xticklabels(years)
ax.set_xlabel('Fiscal year end (10-K filings)')
ax.set_ylabel('US$ millions')
ax.set_title('Zynex still earns and generates cash, but both fell in 2024', fontsize=10)
ax.legend(frameon=False, fontsize=8)
ax.spines[['top', 'right']].set_visible(False)
plt.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
