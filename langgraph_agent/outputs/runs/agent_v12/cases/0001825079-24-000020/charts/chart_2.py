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
labels = ['Cash\nMar 31, 2024', 'Cash and investments\nMay 9, 2024', 'Debt classed as current\nMar 31, 2024']
vals = [7.75, 5.7, 34.3]
colors = ['#4a6fa5', '#4a6fa5', '#8c8c8c']
x = np.arange(3)
ax.bar(x, vals, color=colors, width=0.5)
ax.axhline(10.5, color='red', linewidth=3, zorder=3)
ax.text(-0.55, 11.6, 'Danger line: one quarterly note redemption, 10.5M', color='red', fontsize=9, ha='left', va='bottom')
ax.text(0, vals[0]/2, '7.8M', ha='center', va='center', color='white', fontsize=11, fontweight='bold')
ax.text(1, vals[1]/2, '5.7M', ha='center', va='center', color='white', fontsize=11, fontweight='bold')
ax.text(2, vals[2]+0.8, '34.3M', ha='center', va='bottom', fontsize=11)
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=8)
ax.set_xlim(-0.6, 2.6)
ax.set_ylim(0, 40)
ax.set_ylabel('USD M')
ax.set_title('Cash is below a single quarterly note payment')
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
fig.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
