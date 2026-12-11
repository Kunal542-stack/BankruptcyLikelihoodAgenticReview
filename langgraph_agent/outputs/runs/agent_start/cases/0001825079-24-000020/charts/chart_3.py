import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
history = pd.read_csv("data/history.csv")  # the company's reports up to this one: the 8 inputs (per year, 10-Qs annualized)
peers = pd.read_csv("data/peers.csv")      # same-industry peers at about the same date: the same 8 inputs
facts = json.load(open("data/facts.json"))  # case, numbers, cash, assessment (verdict, reasons, timeline)

last = history.iloc[-1]
rows = []
for col, lab in [('revenue','Revenue'),('net_income','Net income'),('operating_cash_flow','Operating cash flow')]:
    s = peers[col].dropna()
    v = last[col]
    if len(s) and pd.notna(v):
        rows.append((lab, (s < v).mean()*100))
cr_p = peers['current_assets']/peers['current_liabilities']
cr_p = cr_p.replace([np.inf,-np.inf], np.nan).dropna()
if last['current_liabilities'] and pd.notna(last['current_liabilities']) and len(cr_p):
    cr = last['current_assets']/last['current_liabilities']
    rows.append(('Current ratio', (cr_p < cr).mean()*100))
labels = [r[0] for r in rows][::-1]
vals = [r[1] for r in rows][::-1]
fig, ax = plt.subplots(figsize=(7, 3.5))
colors = ['#d95f02' if v < 20 else '#7f7f7f' for v in vals]
ax.barh(labels, vals, color=colors)
ax.axvline(50, color='black', lw=1, ls='--')
ax.text(50.5, len(vals)-0.45, 'peer median', fontsize=8, va='bottom')
for i, v in enumerate(vals):
    ax.text(v+1.5, i, f'{v:.0f}th', va='center', fontsize=9, fontweight='bold')
ax.set_xlim(0, 100)
ax.set_xlabel(f'Percentile rank among {peers.shape[0]} same-industry peers (0 = lowest, 100 = highest)')
ax.set_ylabel('Metric')
ax.set_title('Velo3D is in the bottom 10% of peers on revenue, income and cash flow', fontsize=10)
ax.spines[['top','right']].set_visible(False)
plt.tight_layout()

plt.savefig('chart_3.png', dpi=110, bbox_inches='tight')
