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
h['d'] = pd.to_datetime(h['ddate'].astype(str), format='%Y%m%d', errors='coerce')
h = h.dropna(subset=['d']).sort_values('d').tail(8)
fig, ax = plt.subplots(figsize=(7, 3.5))
x = h['d']
ax.plot(x, h['operating_cash_flow'] / 1e6, marker='o', color='tab:blue', label='Operating cash flow')
ax.plot(x, h['net_income'] / 1e6, marker='s', color='tab:gray', label='Net income')
ax.axhline(0, color='red', linewidth=2, label='Danger line: zero')
ax.set_xticks(list(x))
ax.set_xticklabels([d.strftime('%b %Y') for d in x], rotation=30, ha='right', fontsize=8)
ax.set_ylabel('USD M per year (10-Qs annualized)', fontsize=8)
ax.set_title('Profit and cash flow are shrinking but still above zero', fontsize=11)
ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.28), ncol=3, fontsize=8, frameon=False)
ax.grid(alpha=0.3)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
