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
z_cr = last['current_assets'] / last['current_liabilities']
z_lv = last['total_liabilities'] / last['total_assets']

p = peers.copy()
p = p[(p['current_liabilities'] > 0) & (p['total_assets'] > 0)]
p_cr = (p['current_assets'] / p['current_liabilities']).replace([np.inf, -np.inf], np.nan).dropna()
p_lv = (p['total_liabilities'] / p['total_assets']).replace([np.inf, -np.inf], np.nan).dropna()

# clip extreme peer values for readable display only
cr_cap = 10
lv_cap = 2
p_cr_c = p_cr.clip(upper=cr_cap)
p_lv_c = p_lv.clip(upper=lv_cap)

fig, axes = plt.subplots(1, 2, figsize=(7, 3.5))

ax = axes[0]
ax.hist(p_cr_c, bins=np.linspace(0, cr_cap, 21), color='#b8b8b8', edgecolor='white')
ax.axvline(z_cr, color='#2e8b57', lw=2.5, label=f'Zynex {z_cr:.2f}')
ax.axvline(p_cr.median(), color='#444444', lw=1.5, ls='--', label=f'Peer median {p_cr.median():.2f}')
pct = (p_cr < z_cr).mean() * 100
ax.set_title(f'Liquidity: {pct:.0f}th percentile', fontsize=10)
ax.set_xlabel(f'Current ratio (x; peers above {cr_cap} shown at {cr_cap})', fontsize=8)
ax.set_ylabel('Number of peers', fontsize=9)
ax.legend(fontsize=7, frameon=False)

ax = axes[1]
ax.hist(p_lv_c, bins=np.linspace(0, lv_cap, 21), color='#b8b8b8', edgecolor='white')
ax.axvline(z_lv, color='#c0392b', lw=2.5, label=f'Zynex {z_lv:.2f}')
ax.axvline(p_lv.median(), color='#444444', lw=1.5, ls='--', label=f'Peer median {p_lv.median():.2f}')
pct2 = (p_lv < z_lv).mean() * 100
ax.set_title(f'Leverage: {pct2:.0f}th percentile', fontsize=10)
ax.set_xlabel(f'Total liabilities / total assets (x; peers above {lv_cap} shown at {lv_cap})', fontsize=8)
ax.legend(fontsize=7, frameon=False)

for a in axes:
    a.spines[['top', 'right']].set_visible(False)
    a.tick_params(labelsize=8)

fig.suptitle('Zynex has more short-term liquidity than most peers, but more leverage than the median', fontsize=10)
fig.text(0.01, 0.01, f'Peers: n={len(p_cr)}, same industry, about the same date. Zynex figures from the 10-K for 2024-12-31.', fontsize=7, color='#444444')
fig.tight_layout(rect=[0, 0.04, 1, 0.93])


plt.savefig('chart_3.png', dpi=110, bbox_inches='tight')
