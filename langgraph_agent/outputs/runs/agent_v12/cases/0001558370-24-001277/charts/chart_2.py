import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
history = pd.read_csv("data/history.csv")  # the company's reports up to this one: the 8 inputs (per year, 10-Qs annualized)
peers = pd.read_csv("data/peers.csv")      # same-industry peers at about the same date: the same 8 inputs
facts = json.load(open("data/facts.json"))  # case, numbers, cash, assessment (verdict, reasons, timeline)

h = history.tail(6).copy()
h['cr'] = h['current_assets'] / h['current_liabilities']
labels = [pd.to_datetime(str(d), format='%Y%m%d').strftime('%b %Y') + '\n' + str(f) for d, f in zip(h['ddate'], h['form'])]
x = np.arange(len(h))
pc = (peers['current_assets'] / peers['current_liabilities']).replace([np.inf, -np.inf], np.nan).dropna()
peer_med = float(pc.median())
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(x, h['cr'].values, marker='o', linewidth=2, color='#1f77b4', label='Cboe current ratio')
ax.axhline(peer_med, color='gray', linestyle='--', linewidth=1.5, label='Peer median (latest): %.1f' % peer_med)
ax.axhline(1.0, color='red', linewidth=2.5, label='Danger line: 1.0 (current assets = current liabilities)')
for xi, v in zip(x, h['cr'].values):
    ax.annotate('%.2f' % v, (xi, v), textcoords='offset points', xytext=(0, 8), ha='center', fontsize=8)
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=8)
ax.set_ylabel('Current assets / current liabilities (times)')
ax.set_ylim(0, max(float(h['cr'].max()), peer_med) * 1.3)
ax.set_title('Current assets cover current liabilities in every recent report')
ax.grid(axis='y', alpha=0.3)
ax.legend(loc='upper left', fontsize=7.5, frameon=False)
fig.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
