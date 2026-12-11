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
h = h.sort_values('d').tail(8)
fig, ax = plt.subplots(figsize=(7, 3.5))
x = np.arange(len(h))
ocf = h['operating_cash_flow'].astype(float) / 1e6
ni = h['net_income'].astype(float) / 1e6
ax.plot(x, ocf, marker='o', color='tab:blue', label='Operating cash flow (annualized)')
ax.plot(x, ni, marker='s', color='tab:green', label='Net income (annualized)')
ax.axhline(0, color='red', linewidth=2, label='Danger line: zero')
ax.set_xticks(x)
ax.set_xticklabels([d.strftime('%b %Y') for d in h['d']], rotation=30, ha='right')
ax.set_ylabel('USD millions')
lo = min(0, min(ocf.min(), ni.min()))
hi = max(ocf.max(), ni.max())
ax.set_ylim(lo - 0.08 * (hi - lo) - 50, hi * 1.25)
ax.set_title('Cash flow swings with the season but stays far above zero')
ax.legend(loc='upper left', fontsize=8, frameon=False)
ax.grid(axis='y', alpha=0.3)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
