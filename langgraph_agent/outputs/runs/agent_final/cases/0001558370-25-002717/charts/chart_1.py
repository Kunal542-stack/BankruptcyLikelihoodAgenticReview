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
k = h[h['form'].astype(str).str.upper().str.startswith('10-K')]
d = k if len(k) >= 4 else h
d = d.sort_values('ddate').drop_duplicates('ddate').tail(8)
x = pd.to_datetime(d['ddate'], format='%Y%m%d')
labels = [t.strftime('%b %Y') for t in x]
ni = d['net_income'].astype(float) / 1e6
ocf = d['operating_cash_flow'].astype(float) / 1e6
fig, ax = plt.subplots(figsize=(7, 3.5))
pos = np.arange(len(d))
ax.plot(pos, ocf.values, marker='o', color='tab:blue', label='Operating cash flow')
ax.plot(pos, ni.values, marker='s', color='tab:gray', label='Net income')
ax.axhline(0, color='red', linewidth=2, label='Danger line: zero')
for i, (a, b) in enumerate(zip(ocf.values, ni.values)):
    if i == len(pos) - 1 or i == max(len(pos) - 2, 0):
        ax.annotate(f'{a:.1f}M', (pos[i], a), textcoords='offset points', xytext=(0, 7), ha='center', fontsize=8, color='tab:blue')
        ax.annotate(f'{b:.1f}M', (pos[i], b), textcoords='offset points', xytext=(0, -13), ha='center', fontsize=8, color='dimgray')
ax.set_xticks(pos)
ax.set_xticklabels(labels, rotation=0, fontsize=8)
ax.set_ylabel('USD millions')
lo = min(ocf.min(), ni.min(), 0)
hi = max(ocf.max(), ni.max(), 0)
ax.set_ylim(lo - 0.12 * (hi - lo) - 1, hi + 0.15 * (hi - lo) + 1)
ax.set_title('Profit and cash flow are shrinking but still above zero', fontsize=11)
ax.legend(loc='best', fontsize=8, frameon=False)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
