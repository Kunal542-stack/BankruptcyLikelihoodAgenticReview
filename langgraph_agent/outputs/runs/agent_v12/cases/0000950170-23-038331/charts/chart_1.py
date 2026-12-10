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
h['ratio'] = h['total_liabilities'] / h['total_assets'] * 100
p = peers.copy()
p = p[(p['total_assets'] > 0) & p['total_liabilities'].notna()]
peer_med = float((p['total_liabilities'] / p['total_assets']).median() * 100)
fig, ax = plt.subplots(figsize=(7, 3.5))
x = np.arange(len(h))
ax.plot(x, h['ratio'].values, marker='o', color='#1f3b73', linewidth=2.2, label='PREIT liabilities as % of assets')
ax.axhline(100, color='red', linewidth=2, label='Danger line: liabilities equal assets (100%)')
ax.axhline(peer_med, color='gray', linestyle='--', linewidth=1.5, label='Peer median (' + str(round(peer_med)) + '%)')
for xi, v in zip(x, h['ratio'].values):
    if not np.isnan(v):
        ax.annotate(str(round(v)) + '%', (xi, v), textcoords='offset points', xytext=(0, 7), ha='center', fontsize=8)
ax.set_xticks(x)
ax.set_xticklabels([d.strftime('%b %Y') for d in h['d']], rotation=30, ha='right', fontsize=8)
lo = min(peer_med, np.nanmin(h['ratio'].values)) - 10
hi = max(100, np.nanmax(h['ratio'].values)) + 20
ax.set_ylim(max(0, lo), hi)
ax.set_ylabel('Liabilities as % of assets')
ax.set_title('Liabilities now exceed what the company owns', fontsize=11)
ax.legend(fontsize=7, loc='lower right', frameon=True)
ax.grid(axis='y', alpha=0.3)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
