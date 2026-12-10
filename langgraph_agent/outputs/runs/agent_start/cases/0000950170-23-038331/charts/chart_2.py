import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
history = pd.read_csv("data/history.csv")  # the company's reports up to this one: the 8 inputs (per year, 10-Qs annualized)
peers = pd.read_csv("data/peers.csv")      # same-industry peers at about the same date: the same 8 inputs
facts = json.load(open("data/facts.json"))  # case, numbers, cash, assessment (verdict, reasons, timeline)

fig, ax = plt.subplots(figsize=(7, 3.8))
net = -90.0
da = 52.3
pik = 42.7
ocf = 33.1
other = ocf - (net + da + pik)
labels = ['Net loss', 'Depreciation &\namortization', 'Paid-in-kind\ninterest', 'Other items\n(balancing figure)', 'Operating\ncash flow']
steps = [net, da, pik, other]
bottoms = []
heights = []
colors = []
run = 0.0
for i, s in enumerate(steps):
    if i == 0:
        bottoms.append(0); heights.append(s); colors.append('#b71c1c'); run = s
    else:
        bottoms.append(run); heights.append(s); colors.append('#8c8c8c'); run += s
bottoms.append(0); heights.append(ocf); colors.append('#2e7d32')
x = np.arange(5)
ax.bar(x, heights, bottom=bottoms, color=colors, width=0.6)
ax.axhline(0, color='black', lw=0.8)
vals = steps + [ocf]
txt = [f'{net:.1f}', f'+{da:.1f}', f'+{pik:.1f}', f'+{other:.1f}', f'+{ocf:.1f}']
for i in range(5):
    top = max(bottoms[i], bottoms[i] + heights[i])
    bot = min(bottoms[i], bottoms[i] + heights[i])
    if i == 0:
        ax.text(i, 4, txt[i], ha='center', va='bottom', fontsize=9)
    else:
        ax.text(i, top + 3, txt[i], ha='center', va='bottom', fontsize=9)
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=8)
ax.set_ylabel('$ millions, six months to Jun 30, 2023')
ax.set_ylim(-100, 55)
ax.set_title('Non-cash charges explain the loss, but $33M of operating cash\nis small against ~$1.4B of debt due or in default by Dec 2023', fontsize=10)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
