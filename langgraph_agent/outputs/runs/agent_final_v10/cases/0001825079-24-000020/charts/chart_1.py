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
h['ocf'] = pd.to_numeric(h['operating_cash_flow'], errors='coerce')
h = h.dropna(subset=['ocf']).tail(6)
h['dt'] = pd.to_datetime(h['ddate'].astype(str), format='%Y%m%d', errors='coerce')
h = h.dropna(subset=['dt'])
burn = (-h['ocf']).clip(lower=0) / 12 / 1e6
labels = [d.strftime('%b %Y') for d in h['dt']]
cash = 7.754
fig, ax = plt.subplots(figsize=(7, 3.5))
x = np.arange(len(burn))
ax.bar(x, burn.values, color='#4472c4', width=0.55, label='Monthly cash burn from operations')
ax.axhline(cash, color='red', linewidth=2, label='Cash on hand at Mar 31, 2024: 7.8M')
for xi, v in zip(x, burn.values):
    ax.text(xi, v + 0.2, f'{v:.1f}M', ha='center', va='bottom', fontsize=8)
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=8)
top = max(float(burn.max()) if len(burn) else 0.0, cash) * 1.45
ax.set_ylim(0, top)
ax.set_ylabel('USD millions per month')
ax.set_title('Monthly cash burn is close to all the cash on hand', fontsize=11)
ax.legend(loc='upper left', fontsize=8, frameon=False)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
fig.tight_layout()


plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
