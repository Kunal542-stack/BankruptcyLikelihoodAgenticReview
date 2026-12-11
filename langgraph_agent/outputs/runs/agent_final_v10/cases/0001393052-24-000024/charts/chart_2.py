import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
history = pd.read_csv("data/history.csv")  # the company's reports up to this one: the 8 inputs (per year, 10-Qs annualized)
peers = pd.read_csv("data/peers.csv")      # same-industry peers at about the same date: the same 8 inputs
facts = json.load(open("data/facts.json"))  # case, numbers, cash, assessment (verdict, reasons, timeline)

h = history.sort_values('ddate').tail(6).copy()
dates = pd.to_datetime(h['ddate'].astype(str), format='%Y%m%d')
labels = dates.dt.strftime('%b %Y').tolist()
ca = (h['current_assets'] / 1e6).values
cl = (h['current_liabilities'] / 1e6).values
x = np.arange(len(h))
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.bar(x, ca, width=0.55, color='#1f77b4', label='Current assets (what it has)', zorder=2)
ax.plot(x, cl, color='red', marker='o', lw=3, label='Danger line: current liabilities (what it must pay)', zorder=3)
for i in range(len(x)):
    ax.text(x[i], ca[i] + 120, f'{ca[i]/cl[i]:.1f}x', ha='center', va='bottom', fontsize=9, color='#1f77b4')
ax.text(x[-1], cl[-1] + 330, f'{cl[-1]:,.0f}M', ha='center', va='bottom', fontsize=9, color='red',
        bbox=dict(facecolor='white', edgecolor='none', pad=1.5), zorder=4)
ax.text(x[-1], ca[-1] + 520, f'{ca[-1]:,.0f}M', ha='center', va='bottom', fontsize=9, color='#1f77b4')
ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=30, ha='right', fontsize=8)
ax.set_ylabel('USD millions')
ax.set_ylim(0, max(ca) * 1.35)
ax.set_title('Current assets cover near-term bills about four times over')
ax.grid(axis='y', alpha=0.3, zorder=0)
ax.legend(loc='upper left', fontsize=8, frameon=False)
fig.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
