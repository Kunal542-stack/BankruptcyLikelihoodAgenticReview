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
labels = ['Cash, Dec 31 2024', 'Cash, Jun 30 2025', 'Debt now current\n(Jun 30 2025)']
vals = [196.5, 106.4, 615.9]
colors = ['#9aa5b1', '#1f77b4', '#d62728']
bars = ax.bar(labels, vals, color=colors, width=0.55)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 12, f'${v:,.1f}M', ha='center', fontsize=10)
ax.set_ylim(0, 720)
ax.set_ylabel('US dollars (millions)')
ax.set_xlabel('Balance sheet item')
ax.set_title('Cash of \$106M covers about 17% of the \$616M of debt now due', fontsize=11)
ax.grid(axis='y', alpha=0.3)
ax.set_axisbelow(True)
plt.tight_layout()

plt.savefig('chart_3.png', dpi=110, bbox_inches='tight')
