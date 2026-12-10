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
labels = ['Cash on hand\n(Sep 30, 2024)', 'Cash + unused revolver\n(Sep 30, 2024)']
vals = [392.1, 392.1 + 567.9]
colors = ['#1f4e79', '#5b8db8']
bars = ax.bar(labels, vals, color=colors, width=0.5)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 25, f'{v:,.0f}M', ha='center', va='bottom', fontsize=10, color='#1f4e79')
ax.axhline(1270, color='red', linewidth=2.5)
ax.text(0.5, 1300, '2025 Notes due June 15, 2025: 1,270M', color='red', ha='center', va='bottom', fontsize=10, transform=ax.get_yaxis_transform())
ax.set_ylim(0, 1500)
ax.set_ylabel('USD millions')
ax.set_title('Cash and borrowing room fall short of the notes due in June 2025', fontsize=11)
ax.grid(axis='y', alpha=0.3)
ax.set_axisbelow(True)
fig.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
