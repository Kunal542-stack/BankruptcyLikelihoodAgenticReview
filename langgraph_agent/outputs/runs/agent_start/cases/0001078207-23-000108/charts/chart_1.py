import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
history = pd.read_csv("data/history.csv")  # the company's reports up to this one: the 8 inputs (per year, 10-Qs annualized)
peers = pd.read_csv("data/peers.csv")      # same-industry peers at about the same date: the same 8 inputs
facts = json.load(open("data/facts.json"))  # case, numbers, cash, assessment (verdict, reasons, timeline)

p = peers.copy()
p = p[(p['total_assets'] > 0)]
r = (p['total_liabilities'] / p['total_assets']).replace([np.inf, -np.inf], np.nan).dropna()
r = r[(r >= 0) & (r <= 3)]
h = history.sort_values('ddate').iloc[-1]
c = h['total_liabilities'] / h['total_assets']
med = r.median()
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.hist(r, bins=20, color='#9db4c8', edgecolor='white')
ax.axvline(med, color='#333333', linestyle='--', linewidth=1.5, label=f'Peer median {med:.2f}')
ax.axvline(c, color='#c0392b', linewidth=2.5, label=f'Nautilus {c:.2f}')
ax.set_xlabel('Total liabilities / total assets (ratio)')
ax.set_ylabel('Number of peer companies')
ax.set_title('Nautilus leverage is at the peer median (' + str(len(r)) + ' peers)')
ax.legend(frameon=False)
ax.spines[['top', 'right']].set_visible(False)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
