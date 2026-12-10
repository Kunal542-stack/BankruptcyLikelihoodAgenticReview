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
labels = ['Cash on hand\n(June 30, 2023)', 'Undrawn revolver room\n(may not be usable)', 'Credit debt due\nDecember 2023']
vals = [22.6, 102.5, 305.7 + 689.8 + 27.5]
colors = ['#1f4e79', '#6b93bd', '#9aa5b1']
bars = ax.bar(labels, vals, color=colors, width=0.55)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 20, f'{v:,.1f}M', ha='center', va='bottom', fontsize=9)
ax.axhline(vals[2], color='red', linestyle='--', linewidth=2, label='Danger line: debt due in December 2023 (1,023M)')
ax.set_ylim(0, 1250)
ax.set_ylabel('USD millions')
ax.set_title('What the company has is a small fraction of the debt due in December')
ax.grid(axis='y', alpha=0.3)
ax.set_axisbelow(True)
ax.legend(loc='upper left', fontsize=8, frameon=True)
ax.tick_params(axis='x', labelsize=8)
fig.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
