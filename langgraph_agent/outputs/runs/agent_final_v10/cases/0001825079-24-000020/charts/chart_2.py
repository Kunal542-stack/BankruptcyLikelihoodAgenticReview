import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
history = pd.read_csv("data/history.csv")  # the company's reports up to this one: the 8 inputs (per year, 10-Qs annualized)
peers = pd.read_csv("data/peers.csv")      # same-industry peers at about the same date: the same 8 inputs
facts = json.load(open("data/facts.json"))  # case, numbers, cash, assessment (verdict, reasons, timeline)

fig, ax = plt.subplots(figsize=(7, 3.5))
labels = ['Cash and investments\nMay 9, 2024', 'First redemption due\nJul 1, 2024', 'Full Secured Notes\npayoff']
vals = [5.7, 10.5, 44.0]
colors = ['#4472C4', '#808080', '#808080']
bars = ax.bar(labels, vals, color=colors, width=0.5, zorder=2)
ax.axhline(10.5, color='red', linewidth=2.5, zorder=3, label='Redemption due Jul 1, 2024: 10.5M')
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width()/2, v + 1.0, f'{v:.1f}M', ha='center', va='bottom', fontsize=10)
ax.set_ylabel('USD millions')
ax.set_ylim(0, 50)
ax.set_title('Cash is about half of the July note redemption', fontsize=12)
ax.legend(loc='upper left', frameon=False, fontsize=9)
for s in ['top', 'right']:
    ax.spines[s].set_visible(False)
plt.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
