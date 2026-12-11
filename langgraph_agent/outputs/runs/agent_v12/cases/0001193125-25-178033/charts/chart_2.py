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
cash = 106.4
room = 0.6
debt = 615.9
total = cash + room

ax.bar(0, cash, width=0.45, color='#1f77b4', label='Cash (June 30, 2025)')
ax.bar(0, room, width=0.45, bottom=cash, color='#2ca02c', label='Unused borrowing room')
ax.bar(1, debt, width=0.45, color='#d9d9d9', edgecolor='#888888', label='Debt due within 12 months')

ax.axhline(debt, color='red', linewidth=3, zorder=3)
ax.text(1.32, debt + 18, 'Debt due within 12 months: 616M', color='red', fontsize=9, fontweight='bold', ha='right', va='bottom')

ax.text(0, cash / 2, 'Cash 106M', color='white', fontsize=9, fontweight='bold', ha='center', va='center')
ax.annotate('Unused borrowing room 0.6M', xy=(0.225, cash + room / 2), xytext=(0.32, 200), fontsize=8, color='#2ca02c', fontweight='bold', arrowprops=dict(arrowstyle='-', color='#2ca02c'), va='center')
ax.text(0, total + 15, 'Total 107M (17% of the debt)', fontsize=9, fontweight='bold', ha='center', va='bottom')
ax.text(1, debt / 2, '616M', fontsize=10, fontweight='bold', ha='center', va='center', color='#444444')

ax.set_xticks([0, 1])
ax.set_xticklabels(['What it has (June 30, 2025)', 'What it must pay within 12 months'])
ax.set_xlim(-0.5, 1.5)
ax.set_ylim(0, 720)
ax.set_yticks([0, 200, 400, 600])
ax.set_yticklabels(['0M', '200M', '400M', '600M'])
ax.set_ylabel('Amount (USD millions)')
ax.set_title('Cash and borrowing room cover under a fifth of the debt now due', fontsize=11)
ax.yaxis.grid(True, color='#e5e5e5')
ax.set_axisbelow(True)
for s in ['top', 'right']:
    ax.spines[s].set_visible(False)
fig.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
