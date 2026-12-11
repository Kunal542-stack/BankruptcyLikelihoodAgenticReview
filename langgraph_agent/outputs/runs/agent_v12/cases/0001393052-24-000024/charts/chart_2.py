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
h = h.sort_values('d').tail(6)
x = h['d']
ca = h['current_assets'] / 1e6
cl = h['current_liabilities'] / 1e6
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(x, ca, color='#1f77b4', marker='o', lw=2.2, label='Current assets (what it has)')
ax.plot(x, cl, color='red', marker='s', lw=3, label='Current liabilities (due in 12 months): danger line')
ax.fill_between(x, cl, ca, color='#1f77b4', alpha=0.08)
for xi, a, c in zip(x, ca, cl):
    ax.annotate(f'{a/c:.1f}x', (xi, a), textcoords='offset points', xytext=(0, 8), ha='center', fontsize=8, color='#1f77b4')
ax.annotate(f'USD {ca.iloc[-1]:.0f}M', (x.iloc[-1], ca.iloc[-1]), textcoords='offset points', xytext=(-6, -16), ha='right', fontsize=8, color='#1f77b4')
ax.annotate(f'USD {cl.iloc[-1]:.0f}M', (x.iloc[-1], cl.iloc[-1]), textcoords='offset points', xytext=(-6, 10), ha='right', fontsize=8, color='red')
ax.set_ylim(0, max(ca.max(), 1) * 1.25)
ax.set_ylabel('USD millions')
ax.set_xticks(list(x))
ax.set_xticklabels([d.strftime('%b %Y') for d in x], rotation=30, ha='right')
ax.grid(axis='y', alpha=0.3)
ax.legend(loc='upper left', fontsize=8, frameon=False)
ax.set_title('What it has covers what it owes within a year about four times over')
fig.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
