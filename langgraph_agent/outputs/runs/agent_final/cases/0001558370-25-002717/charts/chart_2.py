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
labels = ['Cash at Dec 2024', 'Cash plus one year of\n2024 operating cash flow']
vals = [39.6, 39.6 + 12.7]
colors = ['#1f77b4', '#7fb3d9']
bars = ax.bar(labels, vals, color=colors, width=0.5)
ax.axhline(60.0, color='red', linewidth=2.5, label='Danger line: notes due May 2026 (60M)')
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v - 3.5, f'{v:.1f}M', ha='center', va='top', color='white', fontsize=10, fontweight='bold')
ax.text(1.45, 61.2, 'Gap of 7.7M even at the 2024 pace', ha='right', va='bottom', fontsize=8.5, color='red')
ax.set_ylim(0, 72)
ax.set_ylabel('USD millions')
ax.set_title('Cash covers about two thirds of the 2026 notes')
ax.legend(loc='upper left', fontsize=8, frameon=False)
for s in ['top', 'right']:
    ax.spines[s].set_visible(False)
fig.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
