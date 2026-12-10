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
labels = ['Cash\n(June 30, 2023)', 'Undrawn revolver\n(June 30, 2023)', 'Credit Agreement debt\ndue Dec 2023']
vals = [22.6, 102.5, 1023.0]
colors = ['#1f3a73', '#6c8ebf', '#b0b0b0']
bars = ax.bar(labels, vals, color=colors, width=0.55)
ax.axhline(1023.0, color='red', linewidth=2.5, label='Danger line: debt due December 2023 (1,023M)')
for b, v in zip(bars, vals):
    txt = f'{v:,.1f}M' if v < 100 else f'{v:,.0f}M'
    ax.text(b.get_x() + b.get_width() / 2, v + 20, txt, ha='center', va='bottom', fontsize=9)
ax.set_ylabel('USD millions')
ax.set_ylim(0, 1250)
ax.set_title('Cash and borrowing room are small next to the debt due in December', fontsize=11)
ax.grid(axis='y', alpha=0.3)
ax.set_axisbelow(True)
ax.legend(loc='upper left', fontsize=8, frameon=True)
plt.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
