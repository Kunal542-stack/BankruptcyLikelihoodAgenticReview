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
cash = 392.1
rev = 567.9
notes = 1270.0
sale = 2100.0
# Bar 1: liquidity (stacked cash + revolver)
ax.bar(0, cash, color='#2c7fb8', label='Cash')
ax.bar(0, rev, bottom=cash, color='#7fcdbb', label='Undrawn revolver')
# Bar 2: notes due
ax.bar(1, notes, color='#d95f0e', label='2025 Notes due Jun 15, 2025')
# Bar 3: pending sale (hatched = not yet received)
ax.bar(2, sale, color='white', edgecolor='#555555', hatch='//', label='Amphenol sale proceeds (pending, conditional)')
ax.axhline(notes, color='#d95f0e', ls='--', lw=1)
ax.text(0, cash + rev + 40, f'${cash+rev:,.0f}M', ha='center', fontsize=9)
ax.text(1, notes + 40, f'${notes:,.0f}M', ha='center', fontsize=9)
ax.text(2, sale + 40, f'~${sale:,.0f}M', ha='center', fontsize=9)
ax.text(0.5, 1420, f'Gap ~${notes-cash-rev:,.0f}M', ha='center', fontsize=9, color='#d95f0e')
ax.set_xticks([0, 1, 2])
ax.set_xticklabels(['Cash + revolver\navailable', '2025 Notes\nmaturity', 'Pending sale\n(gross)'])
ax.set_ylabel('US$ millions')
ax.set_ylim(0, 2400)
ax.set_title('Liquidity covers only ~75% of the 2025 Notes; the pending sale would cover them', fontsize=10)
ax.legend(fontsize=7, loc='upper left', frameon=False)
ax.spines[['top', 'right']].set_visible(False)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
