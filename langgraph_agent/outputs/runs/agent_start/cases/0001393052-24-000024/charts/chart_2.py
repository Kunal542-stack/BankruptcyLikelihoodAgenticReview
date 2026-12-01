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
h = h[h['form'].astype(str).str.upper().str.startswith('10-K')].copy()
h = h.drop_duplicates(subset='ddate', keep='last').sort_values('ddate').tail(5)
labels = [pd.to_datetime(str(d), format='%Y%m%d').strftime('FYE %b %Y') for d in h['ddate']]
x = np.arange(len(h))
w = 0.2
series = [('Revenue', 'revenue', '#6c7a89'), ('Operating income', 'operating_income', '#1f77b4'),
          ('Net income', 'net_income', '#2ca02c'), ('Operating cash flow', 'operating_cash_flow', '#d62728')]
fig, ax = plt.subplots(figsize=(7, 3.5))
for i, (name, col, c) in enumerate(series):
    vals = h[col].astype(float).values / 1e9
    bars = ax.bar(x + (i - 1.5) * w, vals, w, label=name, color=c)
    for xi, v in zip(x + (i - 1.5) * w, vals):
        ax.text(xi, v + 0.04, f'{v:.2f}', ha='center', va='bottom', fontsize=6)
ax.axhline(0, color='black', lw=0.8)
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=8)
ax.set_ylabel('US$ billions per fiscal year')
ax.set_xlabel('Fiscal year-end (annual 10-K reports only)')
ax.set_title('Annual revenue grew while profit and cash flow stayed positive', fontsize=10)
ax.legend(frameon=False, fontsize=7, loc='upper left', ncol=2)
ax.spines[['top', 'right']].set_visible(False)
ax.set_ylim(0, max(h['revenue'].astype(float).max() / 1e9 * 1.2, 1))
fig.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
