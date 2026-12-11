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
labels = ['Cash\n(Jun 30)', 'Dartmouth\nmortgage\n(in default)', 'Woodland\nmortgage\n(Oct 5)', 'Cherry Hill\nmortgage\n(Dec 1)', 'Credit\nagreements\n(Dec 10)', 'FDP guarantee\nshare\n(Jan 2024)']
vals = [22.6, 53.0, 101.8, 228.7, 1023.0, 37.9]
colors = ['#2e7d32', '#b71c1c', '#ef6c00', '#ef6c00', '#b71c1c', '#999999']
bars = ax.bar(range(len(vals)), vals, color=colors)
for i, v in enumerate(vals):
    ax.text(i, v + 15, '\\$' + format(v, ',.1f') + 'M', ha='center', va='bottom', fontsize=8)
ax.set_xticks(range(len(vals)))
ax.set_xticklabels(labels, fontsize=7.5)
ax.set_ylabel('Amount (\\$ millions)')
ax.set_ylim(0, 1200)
ax.set_title('About \\$1.4B of debt is in default or due by Dec 2023; cash is \\$22.6M', fontsize=10)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
