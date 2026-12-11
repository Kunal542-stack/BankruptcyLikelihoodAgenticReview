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
h['d'] = pd.to_datetime(h['ddate'].astype(str), format='%Y%m%d')
h = h.sort_values('d').tail(8).reset_index(drop=True)
ocf = h['operating_cash_flow'] / 1e6
ni = h['net_income'] / 1e6
labels = [d.strftime('%b %Y') for d in h['d']]
x = np.arange(len(h))

fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(x, ocf, marker='o', color='#1f77b4', linewidth=2, label='Operating cash flow')
ax.plot(x, ni, marker='s', color='#555555', linewidth=2, label='Net income')
ax.axhline(0, color='red', linewidth=2, label='Danger line: zero cash flow')

ax.annotate('%dM' % round(ocf.iloc[-1]), (x[-1], ocf.iloc[-1]), textcoords='offset points', xytext=(0, 8), ha='center', fontsize=8, color='#1f77b4')
ax.annotate('%dM' % round(ni.iloc[-1]), (x[-1], ni.iloc[-1]), textcoords='offset points', xytext=(0, -14), ha='center', fontsize=8, color='#555555')

ymax = max(ocf.max(), ni.max())
ax.set_ylim(-0.12 * ymax, ymax * 1.2)
ax.set_xlim(-0.4, len(h) - 0.4)
ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=30, ha='right', fontsize=8)
ax.set_ylabel('Annualized, USD millions')
ax.set_title('Operating cash flow stays far above the zero line', fontsize=11)
ax.legend(loc='upper left', fontsize=8, frameon=False)
ax.grid(axis='y', alpha=0.3)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
