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
h = h.sort_values('d').dropna(subset=['current_assets', 'current_liabilities']).tail(8)
x = np.arange(len(h))
ca = h['current_assets'].values / 1e6
cl = h['current_liabilities'].values / 1e6
labels = [d.strftime('%b %Y') for d in h['d']]
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(x, ca, color='#1f77b4', marker='o', linewidth=2, label='Current assets (can become cash within 12 months)')
ax.plot(x, cl, color='red', marker='o', linewidth=2.5, label='Current liabilities (due within 12 months) - danger line')
ax.annotate('%.0fM' % cl[-1], (x[-1], cl[-1]), textcoords='offset points', xytext=(-8, 8), ha='right', color='red', fontsize=9, fontweight='bold')
ax.annotate('%.0fM' % ca[-1], (x[-1], ca[-1]), textcoords='offset points', xytext=(-8, -16), ha='right', color='#1f77b4', fontsize=9, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=8, rotation=30, ha='right')
ax.set_xlim(-0.4, len(h) - 0.4)
ax.set_ylim(0, max(cl.max(), ca.max()) * 1.25)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, p: '%dM' % v))
ax.set_ylabel('Amount (USD M)')
ax.grid(axis='y', alpha=0.3)
ax.set_title('Debts due within a year are now almost three times the assets that cover them', fontsize=10)
ax.legend(loc='upper left', fontsize=7.5, frameon=False)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
