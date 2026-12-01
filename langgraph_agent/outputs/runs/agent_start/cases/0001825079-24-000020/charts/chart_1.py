import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
history = pd.read_csv("data/history.csv")  # the company's reports up to this one: the 8 inputs (per year, 10-Qs annualized)
peers = pd.read_csv("data/peers.csv")      # same-industry peers at about the same date: the same 8 inputs
facts = json.load(open("data/facts.json"))  # case, numbers, cash, assessment (verdict, reasons, timeline)

labels = ['Cash, Mar 31, 2024', 'Cash + investments, May 9, 2024', 'Next note redemption (due Jul 1, 2024)', 'Q1 2024 operating cash burn']
vals = [7.754, 5.7, 10.5, 20.5]
colors = ['#2c7fb8', '#2c7fb8', '#d95f0e', '#d95f0e']
fig, ax = plt.subplots(figsize=(7, 3.5))
y = np.arange(len(labels))[::-1]
ax.barh(y, vals, color=colors)
for yi, v in zip(y, vals):
    ax.text(v + 0.3, yi, f'${v:.1f}M', va='center', fontsize=9)
ax.set_yticks(y)
ax.set_yticklabels(labels, fontsize=8)
ax.set_xlim(0, 24)
ax.set_xlabel('US$ millions')
ax.set_title('Cash is below one note redemption and one quarter of burn', fontsize=10)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
