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
h = h.dropna(subset=['d', 'revenue', 'operating_cash_flow']).sort_values('d')
h = h.drop_duplicates('d', keep='last').tail(8)
rev = h['revenue'] / 1e6
ocf = h['operating_cash_flow'] / 1e6
is_k = h['form'].astype(str).str.contains('10-K')

fig, ax = plt.subplots(figsize=(7, 3.5))
c1, c2 = '#2b7bba', '#d55e00'
ax.plot(h['d'], rev, color=c1, lw=2)
ax.plot(h['d'], ocf, color=c2, lw=2)
for mask, filled in [(is_k, True), (~is_k, False)]:
    ax.scatter(h['d'][mask], rev[mask], s=45, marker='o', facecolor=c1 if filled else 'white', edgecolor=c1, linewidth=1.8, zorder=3)
    ax.scatter(h['d'][mask], ocf[mask], s=45, marker='s', facecolor=c2 if filled else 'white', edgecolor=c2, linewidth=1.8, zorder=3)

peak = rev.max()
last_r = rev.iloc[-1]
last_o = ocf.iloc[-1]
ax.axhline(0, color='black', lw=1)
xl = h['d'].iloc[-1]
ax.annotate(f'Revenue ${last_r:.0f}M', (xl, last_r), xytext=(8, 0), textcoords='offset points', color=c1, fontweight='bold', va='center', fontsize=9)
ax.annotate(f'Operating cash flow\n-${abs(last_o):.0f}M', (xl, last_o), xytext=(8, 0), textcoords='offset points', color=c2, fontweight='bold', va='center', fontsize=9)
ax.annotate(f'peak ${peak:.0f}M', (h['d'][rev.idxmax()], peak), xytext=(0, 8), textcoords='offset points', color=c1, ha='center', fontsize=8)

ax.set_xlim(h['d'].iloc[0] - pd.Timedelta(days=30), xl + pd.Timedelta(days=170))
ax.set_ylim(min(ocf.min() * 1.15, -150), max(rev.max() * 1.2, 120))
ax.set_xticks(h['d'])
ax.set_xticklabels([d.strftime('%b %Y') for d in h['d']], fontsize=8)
ax.set_ylabel('US$ millions per year (annualized)')
ax.set_xlabel('Report period end (filled = 10-K full year, hollow = 10-Q annualized)')
ax.set_title(f'Annualized revenue fell from ${peak:.0f}M to ${last_r:.0f}M; operating cash flow is still -${abs(last_o):.0f}M', fontsize=10)
ax.spines[['top', 'right']].set_visible(False)
fig.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
