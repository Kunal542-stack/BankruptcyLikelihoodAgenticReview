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
labels = ['Cash on hand', 'Cash + undrawn revolver', 'Amphenol sale price\n(signed, not closed)']
vals = [392.1, 392.1 + 567.9, 2100.0]
colors = ['#1f4e79', '#1f4e79', '#9fb8d1']
bars = ax.bar(labels, vals, color=colors, width=0.5, edgecolor='#1f4e79')
bars[2].set_hatch('//')
ax.axhline(1270, color='red', linewidth=2.5, label='Danger line: 2025 Notes due June 15, 2025 (1,270M)')
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 40, f'{v:,.0f}M', ha='center', va='bottom', fontsize=9, color='#1f4e79')
ax.set_ylim(0, 2500)
ax.set_ylabel('Amount (USD millions)')
ax.set_title('Cash and borrowing room do not cover the 2025 Notes', fontsize=11)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.tick_params(axis='x', labelsize=8)
ax.legend(loc='upper left', fontsize=8, frameon=False)
fig.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
