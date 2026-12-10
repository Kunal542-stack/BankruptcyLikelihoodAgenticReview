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
p['cr'] = p['current_assets'] / p['current_liabilities']
p = p.replace([np.inf, -np.inf], np.nan).dropna(subset=['cr'])
p = p[p['cr'] > 0]
h = history.iloc[-1]
v = h['current_assets'] / h['current_liabilities']
med = p['cr'].median()
vals = p['cr'].clip(0.1, 100)
bins = np.logspace(-1, 2, 31)
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.hist(vals, bins=bins, color='#9aa7b4', edgecolor='white')
ax.set_xscale('log')
ax.axvline(med, color='#333333', linestyle='--', linewidth=1.5)
ax.axvline(v, color='#d62728', linewidth=2.5)
ymax = ax.get_ylim()[1]
ax.text(med * 0.92, ymax * 0.95, 'Peer median %.2f' % med, ha='right', va='top', fontsize=9, color='#333333')
ax.text(v * 1.08, ymax * 0.75, 'Veeva %.2f' % v, ha='left', va='top', fontsize=9, color='#d62728', fontweight='bold')
ax.set_xlabel('Current ratio (current assets / current liabilities, log scale)')
ax.set_ylabel('Number of peers')
ax.set_title('Veeva covers its short-term obligations about 3x better than the typical peer (n=%d peers)' % len(p), fontsize=10)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
