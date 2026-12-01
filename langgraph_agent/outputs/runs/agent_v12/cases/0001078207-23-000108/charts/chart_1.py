import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
history = pd.read_csv("data/history.csv")  # the company's reports up to this one: the 8 inputs (per year, 10-Qs annualized)
peers = pd.read_csv("data/peers.csv")      # same-industry peers at about the same date: the same 8 inputs
facts = json.load(open("data/facts.json"))  # case, numbers, cash, assessment (verdict, reasons, timeline)

h = history.tail(6).copy()
h['d'] = pd.to_datetime(h['ddate'].astype(str), format='%Y%m%d')
x = np.arange(len(h))
op = h['operating_income'].astype(float) / 1e6
ni = h['net_income'].astype(float) / 1e6
labels = [d.strftime('%b %Y') + '\n' + str(f) for d, f in zip(h['d'], h['form'])]
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.axhline(0, color='red', linewidth=2.5, label='Zero (break-even)')
ax.plot(x, op, color='#1f4e79', marker='o', linewidth=2.2, label='Operating income (per year)')
ax.plot(x, ni, color='#e08a00', marker='s', linewidth=2.2, label='Net income (per year)')
ax.annotate('Operating: %.0fM' % op.iloc[-1], (x[-1], op.iloc[-1]), xytext=(8, -4), textcoords='offset points', color='#1f4e79', fontsize=8, va='center')
ax.annotate('Net: %.0fM' % ni.iloc[-1], (x[-1], ni.iloc[-1]), xytext=(8, 4), textcoords='offset points', color='#e08a00', fontsize=8, va='center')
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=7.5)
ax.set_xlim(-0.4, len(h) - 1 + 0.9)
lo = min(op.min(), ni.min())
ax.set_ylim(lo * 1.1 - 5, 12)
ax.set_ylabel('USD M per year')
ax.set_title('Net loss is half the operating loss in the latest report', fontsize=10.5)
ax.grid(alpha=0.25)
ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.22), ncol=3, fontsize=7.5, frameon=False)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
