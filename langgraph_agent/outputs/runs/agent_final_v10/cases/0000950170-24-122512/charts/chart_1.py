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
h = h.sort_values(['ddate','filed']).drop_duplicates('ddate', keep='last').tail(8)
h = h[(h['total_assets']>0)]
ratio = (h['total_liabilities']/h['total_assets']).astype(float).values
labels = [pd.to_datetime(d, format='%Y%m%d').strftime('%b %Y') for d in h['ddate']]
x = np.arange(len(h))
pp = peers[peers['total_assets']>0]
peer_med = float((pp['total_liabilities']/pp['total_assets']).median())
fig, ax = plt.subplots(figsize=(7,3.5))
ax.plot(x, ratio, marker='o', color='#1f4e79', linewidth=2, label='CommScope liabilities / assets')
ax.axhline(1.0, color='red', linewidth=2, label='Danger line: liabilities equal assets (1.0)')
ax.axhline(peer_med, color='gray', linestyle='--', linewidth=1.5, label='Peer median (%.2f)' % peer_med)
for xi, r in zip(x, ratio):
    ax.annotate('%.2f' % r, (xi, r), textcoords='offset points', xytext=(0,8), ha='center', fontsize=8, color='#1f4e79')
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=8)
ax.set_xlim(-0.4, len(x)-0.6)
ax.set_ylim(0, max(ratio.max(), 1.0)+0.25)
ax.set_ylabel('Liabilities / assets (x)', fontsize=9)
ax.set_title('Liabilities are larger than assets, far above peers', fontsize=11)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.legend(loc='upper center', bbox_to_anchor=(0.5,-0.12), ncol=3, fontsize=7, frameon=False)
fig.subplots_adjust(bottom=0.27, left=0.09, right=0.97, top=0.88)

plt.savefig('chart_1.png', dpi=110, bbox_inches='tight')
