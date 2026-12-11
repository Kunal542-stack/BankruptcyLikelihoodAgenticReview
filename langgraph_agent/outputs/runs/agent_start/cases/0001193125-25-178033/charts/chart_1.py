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
h = h.sort_values('d').drop_duplicates('d', keep='last')
h = h.dropna(subset=['current_assets', 'current_liabilities'], how='all')
fig, ax = plt.subplots(figsize=(7, 3.5))
ca = h['current_assets'] / 1e6
cl = h['current_liabilities'] / 1e6
ax.plot(h['d'], ca, marker='o', color='#1f77b4', label='Current assets')
ax.plot(h['d'], cl, marker='o', color='#d62728', label='Current liabilities')
ax.fill_between(h['d'], ca, cl, where=(cl >= ca), color='#d62728', alpha=0.12, interpolate=True)
last = h.iloc[-1]
lx = last['d']
ax.annotate('%.0f' % (last['current_liabilities'] / 1e6), (lx, last['current_liabilities'] / 1e6), textcoords='offset points', xytext=(-6, 6), ha='right', color='#d62728', fontsize=9)
ax.annotate('%.0f' % (last['current_assets'] / 1e6), (lx, last['current_assets'] / 1e6), textcoords='offset points', xytext=(-6, -13), ha='right', color='#1f77b4', fontsize=9)
ax.set_ylim(bottom=0)
ax.set_title('Current liabilities now far exceed current assets after debt acceleration', fontsize=10)
ax.set_xlabel('Report period end date')
ax.set_ylabel('US$ millions (balance sheet date)')
ax.legend(loc='upper left', fontsize=8)
ax.grid(alpha=0.3)
fig.autofmt_xdate()
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
