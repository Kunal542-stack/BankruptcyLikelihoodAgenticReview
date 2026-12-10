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
h = h.sort_values(['d', 'filed']).drop_duplicates('d', keep='last')
h['r'] = h['total_liabilities'] / h['total_assets']
h = h.dropna(subset=['r']).tail(10)

p = peers.copy()
pr = (p['total_liabilities'] / p['total_assets']).replace([np.inf, -np.inf], np.nan).dropna()
q25, med, q75 = pr.quantile(0.25), pr.median(), pr.quantile(0.75)

fig, ax = plt.subplots(figsize=(7, 3.5))
ax.axhspan(q25, q75, color='0.85', label='Peers, middle half (latest date)')
ax.axhline(med, color='0.3', ls='--', lw=1.2, label='Peer median (about 0.5)')
ax.axhline(1.0, color='tab:red', ls=':', lw=1.5, label='Liabilities = assets')
ax.plot(h['d'], h['r'], color='tab:blue', marker='o', lw=2, label='CommScope')
ax.annotate(f"{h['r'].iloc[-1]:.2f}", (h['d'].iloc[-1], h['r'].iloc[-1]),
            textcoords='offset points', xytext=(0, 8), ha='center', fontsize=9, color='tab:blue')
ax.set_ylim(0, 1.8)
ax.set_xlabel('Report period end date')
ax.set_ylabel('Total liabilities / total assets (ratio)')
ax.set_title('CommScope owes 1.24x what it owns; peers owe about half', fontsize=10)
ax.legend(loc='upper left', ncol=2, fontsize=7, frameon=False)
fig.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
