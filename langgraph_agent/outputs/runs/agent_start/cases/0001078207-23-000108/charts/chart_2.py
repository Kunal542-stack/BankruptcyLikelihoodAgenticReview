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
h['d'] = pd.to_datetime(h['ddate'].astype(str), format='%Y%m%d')
h['eq'] = (h['total_assets'] - h['total_liabilities']) / 1e6
h = h.dropna(subset=['eq']).sort_values('d').drop_duplicates('d')

fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(h['d'], h['eq'], color='#3b6ea5', lw=2, marker='o', ms=4)

ipk = h['eq'].idxmax()
pk_d, pk_v = h.loc[ipk, 'd'], h.loc[ipk, 'eq']
last_d, last_v = h['d'].iloc[-1], h['eq'].iloc[-1]
pct = (1 - last_v / pk_v) * 100

ax.scatter([pk_d], [pk_v], color='#222222', s=45, zorder=3)
ax.annotate(f'\\${pk_v:.0f}M (peak)', (pk_d, pk_v), xytext=(8, 6), textcoords='offset points', fontsize=9)
ax.scatter([last_d], [last_v], color='#c0392b', s=60, zorder=3)
ax.annotate(f'\\${last_v:.0f}M (latest)', (last_d, last_v), xytext=(-8, 12), textcoords='offset points',
            fontsize=9, color='#c0392b', fontweight='bold', ha='right')

ax.set_ylim(0, pk_v * 1.15)
ax.set_title(f'Nautilus equity is down {pct:.0f}% from its \\${pk_v:.0f}M peak to \\${last_v:.0f}M', fontsize=10)
ax.set_xlabel('Report period end (10-K and 10-Q)')
ax.set_ylabel('Equity (\\$ millions)\n(total assets - total liabilities)')
ax.spines[['top', 'right']].set_visible(False)
fig.autofmt_xdate()
fig.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
