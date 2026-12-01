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
h['burn'] = -pd.to_numeric(h['operating_cash_flow'], errors='coerce') / 12 / 1e6
h = h.dropna(subset=['burn']).tail(8).reset_index(drop=True)
dates = pd.to_datetime(h['ddate'].astype(str), format='%Y%m%d', errors='coerce')
labels = [d.strftime('%b %Y') if pd.notna(d) else str(x) for d, x in zip(dates, h['ddate'])]
cash = 7.754
fig, ax = plt.subplots(figsize=(7, 3.5))
x = np.arange(len(h))
vals = h['burn'].values.astype(float)
ax.bar(x, vals, color='#4C72B0', width=0.6, label='Monthly cash burn from operations')
ax.axhline(cash, color='red', linewidth=2, label='Cash on hand at Mar 31, 2024: 7.8M')
for xi, v in zip(x, vals):
    ax.text(xi, v + 0.15 if v >= 0 else 0.15, f'{v:.1f}M', ha='center', va='bottom', fontsize=8)
ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=30, ha='right', fontsize=8)
lo = min(0, np.nanmin(vals) - 1)
hi = max(np.nanmax(vals), cash) * 1.35
ax.set_ylim(lo, hi)
ax.set_ylabel('USD millions per month')
ax.set_title('Monthly cash burn is nearly all the cash on hand', fontsize=11)
ax.legend(loc='upper left', fontsize=8, frameon=False)
fig.tight_layout()

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
