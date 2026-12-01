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
h = h.sort_values('ddate').drop_duplicates('ddate', keep='last')
h = h.dropna(subset=['total_assets', 'total_liabilities'])
h = h[h['total_assets'] > 0].tail(8)
h['ratio'] = h['total_liabilities'] / h['total_assets']
d = pd.to_datetime(h['ddate'], format='%Y%m%d')
labels = [x.strftime('%b %Y') for x in d]
x = np.arange(len(h))
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(x, h['ratio'].values, color='#1f4e79', marker='o', linewidth=2.2, label='Liabilities / assets')
ax.axhline(1.0, color='red', linewidth=2, linestyle='--', label='Danger line: liabilities = assets (1.0)')
for xi, v in zip(x, h['ratio'].values):
    ax.annotate(f'{v:.2f}', (xi, v), textcoords='offset points', xytext=(0, 8), ha='center', fontsize=8)
ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=30, ha='right', fontsize=8)
lo = min(h['ratio'].min(), 1.0) - 0.08
hi = max(h['ratio'].max(), 1.0) + 0.12
ax.set_ylim(lo, hi)
ax.set_ylabel('Liabilities as a multiple of assets')
ax.set_title('Debts now exceed everything the company owns', fontsize=11)
ax.legend(loc='lower right', fontsize=8, frameon=True)
ax.grid(axis='y', alpha=0.3)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
