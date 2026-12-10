import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
history = pd.read_csv("data/history.csv")  # the company's reports up to this one: the 8 inputs (per year, 10-Qs annualized)
peers = pd.read_csv("data/peers.csv")      # same-industry peers at about the same date: the same 8 inputs
facts = json.load(open("data/facts.json"))  # case, numbers, cash, assessment (verdict, reasons, timeline)

cur = history.iloc[-1]
def ratio_lev(d):
    return d['total_liabilities'] / d['total_assets']
def ratio_cur(d):
    return d['current_assets'] / d['current_liabilities']
items = [
    ('Operating cash flow', lambda d: d['operating_cash_flow']),
    ('Operating income', lambda d: d['operating_income']),
    ('Net income', lambda d: d['net_income']),
    ('Revenue', lambda d: d['revenue']),
    ('Liabilities / assets\n(higher = more leveraged)', ratio_lev),
    ('Current ratio\n(higher = more liquid)', ratio_cur),
]
labels, pcts, cols = [], [], []
for name, f in items:
    pv = pd.Series(f(peers)).replace([np.inf, -np.inf], np.nan).dropna()
    cv = f(cur)
    if len(pv) == 0 or pd.isna(cv):
        continue
    labels.append(name)
    pcts.append(100.0 * (pv <= cv).mean())
    cols.append('#4c72b0' if name.startswith(('Operating', 'Net', 'Revenue')) else '#dd8452')
fig, ax = plt.subplots(figsize=(7, 3.5))
y = np.arange(len(labels))[::-1]
ax.barh(y, pcts, color=cols)
for yi, p in zip(y, pcts):
    ax.text(min(p + 1.5, 93), yi, f'{p:.0f}', va='center', fontsize=8)
ax.axvline(50, color='gray', ls='--', lw=1)
ax.text(50.5, y.max() + 0.55, 'peer median', fontsize=7, color='gray')
ax.set_yticks(y)
ax.set_yticklabels(labels, fontsize=8)
ax.set_xlim(0, 100)
ax.set_xlabel(f'Percentile rank among {len(peers)} same-industry peers (0-100)')
ax.set_title('Cboe ranks high on cash flow and earnings, but is more leveraged than peers', fontsize=10)
ax.spines[['top', 'right']].set_visible(False)
plt.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
