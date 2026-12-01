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
ratio = (p['total_liabilities'] / p['total_assets']) * 100
ratio = ratio[np.isfinite(ratio)]
last = history.iloc[-1]
v = last['total_liabilities'] / last['total_assets'] * 100
med = ratio.median()
clipped = ratio.clip(upper=150)
fig, ax = plt.subplots(figsize=(7, 3.5))
bins = np.arange(0, 155, 10)
ax.hist(clipped, bins=bins, color='#9aa5b1', edgecolor='white')
ax.axvline(med, color='#444444', linestyle='--', linewidth=1.3)
ax.axvline(v, color='#d62728', linewidth=2.2)
ymax = ax.get_ylim()[1]
ax.text(v + 2, ymax * 0.93, 'Veeva: %.0f%%' % v, color='#d62728', fontsize=9, fontweight='bold', va='top')
ax.text(med + 2, ymax * 0.78, 'Peer median: %.0f%%' % med, color='#444444', fontsize=9, va='top')
ax.set_xlabel('Total liabilities as % of total assets (peers above 150% shown at 150%)')
ax.set_ylabel('Number of peer companies')
ax.set_title('Veeva owes far less relative to its assets than a typical peer')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()


plt.savefig('chart_3.png', dpi=110, bbox_inches='tight')
