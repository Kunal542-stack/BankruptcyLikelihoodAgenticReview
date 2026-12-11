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
h = h[(h['total_assets'] > 0) & h['total_liabilities'].notna()]
h['d'] = pd.to_datetime(h['ddate'].astype(str), format='%Y%m%d')
h = h.sort_values('d')
h = h[h['d'] >= '2023-01-01']
ratio = h['total_liabilities'] / h['total_assets']
pm = (peers['total_liabilities'] / peers['total_assets']).replace([np.inf, -np.inf], np.nan).median()

fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(h['d'], ratio, marker='o', color='#d62728', label='TPI Composites')
ax.axhline(1.0, color='black', linestyle='--', linewidth=1)
ax.text(h['d'].iloc[0], 1.04, 'Liabilities = assets', fontsize=8, va='bottom')
last_d = h['d'].iloc[-1]
ax.scatter([last_d], [pm], color='gray', marker='D', zorder=5, label=f'Peer median, latest period ({pm:.2f})')
ax.annotate(f'{ratio.iloc[-1]:.2f}x', (last_d, ratio.iloc[-1]), textcoords='offset points', xytext=(0, 8), ha='center', color='#d62728', fontsize=9)
ax.annotate(f'{pm:.2f}x', (last_d, pm), textcoords='offset points', xytext=(0, -14), ha='center', color='gray', fontsize=9)
ax.set_ylim(0, max(2.1, ratio.max() * 1.15))
ax.set_xlim(h['d'].iloc[0] - pd.Timedelta(days=30), last_d + pd.Timedelta(days=60))
ax.set_title('TPI owes 1.8x what it owns; the typical peer owes about 0.5x')
ax.set_xlabel('Report period end date')
ax.set_ylabel('Total liabilities / total assets (ratio)')
ax.grid(alpha=0.3)
ax.legend(loc='upper left', fontsize=8, bbox_to_anchor=(0.0, 0.88))
fig.autofmt_xdate()
fig.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
