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
p = p[(p['total_assets'] > 0) & p['total_liabilities'].notna()]
ratio = (p['total_liabilities'] / p['total_assets'] * 100).replace([np.inf, -np.inf], np.nan).dropna()
h = history.dropna(subset=['total_assets', 'total_liabilities'])
h = h[h['total_assets'] > 0]
comp = float(h.iloc[-1]['total_liabilities'] / h.iloc[-1]['total_assets'] * 100)
cap = 200
clipped = ratio.clip(upper=cap)
med = float(ratio.median())
pct = float((ratio < comp).mean() * 100)
fig, ax = plt.subplots(figsize=(7, 3.5))
bins = np.linspace(0, cap, 21)
ax.hist(clipped, bins=bins, color='#9aa5b1', edgecolor='white', label='Peers (n=' + str(len(ratio)) + ')')
ax.axvline(med, color='#1f4e79', linestyle='--', linewidth=1.5)
ax.text(med + 2, ax.get_ylim()[1] * 0.92, 'Peer median ' + str(round(med)) + '%', color='#1f4e79', fontsize=8)
ax.axvline(comp, color='#c0392b', linewidth=2.5)
ax.text(comp + 2, ax.get_ylim()[1] * 0.75, 'PREIT ' + str(round(comp)) + '%\n(above ' + str(round(pct)) + '% of peers)', color='#c0392b', fontsize=8)
ax.set_title('PREIT owes more than it owns, a higher ratio than almost all peers', fontsize=10)
ax.set_xlabel('Total liabilities / total assets (percent); peers above ' + str(cap) + ' percent are shown in the last bar')
ax.set_ylabel('Number of peer companies')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
fig.tight_layout()

plt.savefig('chart_3.png', dpi=110, bbox_inches='tight')
