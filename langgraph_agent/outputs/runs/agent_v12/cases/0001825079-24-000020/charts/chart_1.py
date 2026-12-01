import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
history = pd.read_csv("data/history.csv")  # the company's reports up to this one: the 8 inputs (per year, 10-Qs annualized)
peers = pd.read_csv("data/peers.csv")      # same-industry peers at about the same date: the same 8 inputs
facts = json.load(open("data/facts.json"))  # case, numbers, cash, assessment (verdict, reasons, timeline)

h = history.copy()
h['ddate'] = h['ddate'].astype(str)
h = h.sort_values('ddate').drop_duplicates(subset=['ddate'], keep='last')
h = h[h['operating_cash_flow'].notna() & (h['operating_cash_flow'] < 0)].tail(6)
burn = (-h['operating_cash_flow'] / 12 / 1e6).values
mon = {'03':'Mar','06':'Jun','09':'Sep','12':'Dec'}
labels = [mon.get(d[4:6], d[4:6]) + ' ' + d[:4] + '\n' + str(f) for d, f in zip(h['ddate'], h['form'])]
cash = 7.75
fig, ax = plt.subplots(figsize=(7, 3.5))
bars = ax.bar(range(len(burn)), burn, color='#4a6fa5', width=0.55, label='Monthly cash burn from operations (USD M)')
for i, v in enumerate(burn):
    ax.text(i, v + 0.2, f'{v:.1f}M', ha='center', fontsize=9)
ax.axhline(cash, color='red', linewidth=2.5, label='Cash at Mar 31, 2024: 7.8M')
ax.set_xticks(range(len(burn)))
ax.set_xticklabels(labels, fontsize=8)
ax.set_ylabel('USD M per month')
ax.set_ylim(0, max(burn.max(), cash) * 1.35)
ax.set_title('One month of cash burn is close to all the cash left')
ax.legend(loc='upper right', fontsize=8, frameon=False)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
