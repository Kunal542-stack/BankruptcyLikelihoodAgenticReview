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
h = h.sort_values('ddate').tail(8)
h['d'] = pd.to_datetime(h['ddate'].astype(str), format='%Y%m%d')
labels = [d.strftime('%b %Y') + '\n' + str(f) for d, f in zip(h['d'], h['form'])]
x = np.arange(len(h))
ca = h['current_assets'].astype(float) / 1e6
cl = h['current_liabilities'].astype(float) / 1e6
fig, ax = plt.subplots(figsize=(7, 3.5))
last_ratio = ca.iloc[-1] / cl.iloc[-1] if cl.iloc[-1] else float('nan')
ax.plot(x, ca, color='tab:blue', marker='o', linewidth=2, label='Current assets (cash and other short-term assets)')
ax.plot(x, cl, color='red', marker='o', linewidth=2, label='Current liabilities (due within 12 months) - danger line')
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=7)
ax.set_ylabel('USD millions')
ax.set_ylim(0, max(ca.max(), cl.max()) * 1.35)
ax.set_title('Short-term assets stay above what is due within a year', fontsize=11)
ax.legend(loc='upper left', fontsize=7, frameon=False)
ax.grid(axis='y', alpha=0.3)
ax.text(0.99, 0.04, 'Latest ratio: %.2f times' % last_ratio, transform=ax.transAxes, ha='right', fontsize=8)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
