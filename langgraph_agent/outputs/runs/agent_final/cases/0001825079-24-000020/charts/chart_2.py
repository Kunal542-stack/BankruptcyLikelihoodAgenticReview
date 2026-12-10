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
labels = ['Cash and investments\nMar 31, 2024', 'Cash and investments\nMay 9, 2024', 'Total owed on\nSecured Notes']
vals = [10.9, 5.7, 44.0]
colors = ['#4c72b0', '#4c72b0', '#8c8c8c']
bars = ax.bar(labels, vals, color=colors, width=0.55)
ax.axhline(10.5, color='red', linewidth=2.5, label='Redemption due Jul 1, 2024: 10.5M')
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.8, f'{v:.1f}M', ha='center', fontsize=9)
ax.set_ylabel('USD millions')
ax.set_ylim(0, 50)
ax.set_title('Cash on hand is below the July note redemption', fontsize=12)
ax.legend(loc='upper left', fontsize=8, frameon=False)
ax.tick_params(axis='x', labelsize=9)
for s in ['top', 'right']:
    ax.spines[s].set_visible(False)
fig.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
