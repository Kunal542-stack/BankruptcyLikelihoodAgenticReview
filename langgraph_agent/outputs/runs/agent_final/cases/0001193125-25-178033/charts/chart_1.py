import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
history = pd.read_csv("data/history.csv")  # the company's reports up to this one: the 8 inputs (per year, 10-Qs annualized)
peers = pd.read_csv("data/peers.csv")      # same-industry peers at about the same date: the same 8 inputs
facts = json.load(open("data/facts.json"))  # case, numbers, cash, assessment (verdict, reasons, timeline)

h = history.tail(8).copy()
x = np.arange(len(h))
labels = pd.to_datetime(h['ddate'].astype(str), format='%Y%m%d').dt.strftime('%b %Y')
ca = h['current_assets'].astype(float).values / 1e6
cl = h['current_liabilities'].astype(float).values / 1e6

fig, ax = plt.subplots(figsize=(7, 3.5))
ax.bar(x, ca, color='#4c78a8', width=0.55, label='Current assets (what it has)')
ax.plot(x, cl, color='red', marker='o', lw=3, label='Current liabilities (due within 12 months)')

ax.text(x[-1], ca[-1] + 25, f'{ca[-1]:.0f}M', ha='center', va='bottom', color='#2f5a87', fontsize=10, fontweight='bold')
ax.text(x[-1], cl[-1] + 40, f'{cl[-1]:.0f}M', ha='center', va='bottom', color='red', fontsize=10, fontweight='bold')

ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=30, ha='right', fontsize=8)
ax.set_ylabel('USD millions')
ax.set_ylim(0, max(cl.max(), ca.max()) * 1.2)
ax.set_title('Bills due within a year now far exceed what the company holds')
ax.legend(loc='upper left', fontsize=8, frameon=False)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
