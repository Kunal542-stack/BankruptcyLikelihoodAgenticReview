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
h = h.sort_values('ddate').drop_duplicates('ddate', keep='last').tail(8)
h = h[(h['total_assets'] > 0) & h['total_liabilities'].notna()]
ratio = (h['total_liabilities'] / h['total_assets']) * 100
labels = pd.to_datetime(h['ddate'], format='%Y%m%d').dt.strftime('%b %Y').tolist()
x = np.arange(len(h))

pp = peers.copy()
pp = pp[(pp['total_assets'] > 0) & pp['total_liabilities'].notna()]
peer_med = float((pp['total_liabilities'] / pp['total_assets']).median() * 100)

fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(x, ratio.values, color='#1f4e79', marker='o', linewidth=2.2, label='CommScope')
ax.axhline(peer_med, color='gray', linestyle='--', linewidth=1.5, label='Peer median (' + str(round(peer_med)) + '%)')
ax.axhline(100, color='red', linewidth=2, label='Danger line: liabilities = assets (100%)')
for xi, v in zip(x, ratio.values):
    ax.annotate(str(round(v)) + '%', (xi, v), textcoords='offset points', xytext=(0, 8), ha='center', fontsize=8, color='#1f4e79')
ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=30, ha='right', fontsize=8)
ax.set_ylabel('Liabilities as % of assets')
ymax = max(ratio.max(), 100) * 1.25
ax.set_ylim(0, ymax)
ax.set_title('Debts now exceed everything the company owns', fontsize=11)
ax.legend(fontsize=8, loc='lower left', frameon=True)
ax.grid(axis='y', alpha=0.3)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
