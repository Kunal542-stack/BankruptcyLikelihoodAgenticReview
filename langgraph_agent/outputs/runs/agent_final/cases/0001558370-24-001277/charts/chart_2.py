import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
history = pd.read_csv("data/history.csv")  # the company's reports up to this one: the 8 inputs (per year, 10-Qs annualized)
peers = pd.read_csv("data/peers.csv")      # same-industry peers at about the same date: the same 8 inputs
facts = json.load(open("data/facts.json"))  # case, numbers, cash, assessment (verdict, reasons, timeline)

h = history[history['form'].astype(str).str.upper().str.startswith('10-K')].tail(6).copy()
if len(h) < 2:
    h = history.tail(5).copy()
labels = [pd.to_datetime(str(d), format='%Y%m%d').strftime('%b %Y') for d in h['ddate']]
ocf = h['operating_cash_flow'].astype(float).values / 1e6
ni = h['net_income'].astype(float).values / 1e6
x = np.arange(len(h))
w = 0.38
fig, ax = plt.subplots(figsize=(7, 3.5))
b1 = ax.bar(x - w/2, ocf, w, color='#1f77b4', label='Operating cash flow')
b2 = ax.bar(x + w/2, ni, w, color='#7f7f7f', label='Net income')
ax.axhline(0, color='red', linewidth=2, label='Zero line (cash burn starts below)')
for b, v in list(zip(b1, ocf)) + list(zip(b2, ni)):
    ax.text(b.get_x() + b.get_width()/2, v + (25 if v >= 0 else -25), f'{v:,.0f}M', ha='center', va='bottom' if v >= 0 else 'top', fontsize=8)
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=9)
ax.set_ylabel('USD millions')
lo = min(0, ocf.min(), ni.min())
hi = max(ocf.max(), ni.max())
ax.set_ylim(lo - 0.1*hi if lo < 0 else 0, hi * 1.3)
ax.set_title('Yearly cash flow and profit stay far above zero', fontsize=11)
ax.legend(loc='upper left', fontsize=8, frameon=False)
ax.grid(axis='y', alpha=0.3)
fig.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
