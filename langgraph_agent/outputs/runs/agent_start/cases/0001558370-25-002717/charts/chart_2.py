import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
history = pd.read_csv("data/history.csv")  # the company's reports up to this one: the 8 inputs (per year, 10-Qs annualized)
peers = pd.read_csv("data/peers.csv")      # same-industry peers at about the same date: the same 8 inputs
facts = json.load(open("data/facts.json"))  # case, numbers, cash, assessment (verdict, reasons, timeline)

cash = 39.6
rec = 18.0
ocf = 12.7
notes = 60.0
ocf14 = ocf / 12 * 14

green = '#55a868'
light = '#abd5b2'
red = '#c44e52'

fig, ax = plt.subplots(figsize=(7, 3.5))
x = np.arange(4)
w = 0.58

ax.axhline(notes, color=red, linestyle='--', linewidth=1, alpha=0.7, zorder=1)

# bar 1: cash
ax.bar(x[0], cash, w, color=green, zorder=2)
# bar 2: cash + receivables
ax.bar(x[1], cash, w, color=green, zorder=2)
ax.bar(x[1], rec, w, bottom=cash, color=light, edgecolor=green, zorder=2)
# bar 3: cash + 14 months OCF (illustrative)
ax.bar(x[2], cash, w, color=green, zorder=2)
ax.bar(x[2], ocf14, w, bottom=cash, color=light, edgecolor=green, hatch='//', zorder=2)
# bar 4: notes
ax.bar(x[3], notes, w, color=red, zorder=2)

box = dict(fc='white', ec='none', pad=1.0)
tops = [cash, cash + rec, cash + ocf14, notes]
labels = ['$39.6M', '$%.1fM' % (cash + rec), '$%.1fM' % (cash + ocf14), '$60.0M']
for xi, t, l in zip(x, tops, labels):
    ax.text(xi, t + 1.2, l, ha='center', va='bottom', fontsize=9, bbox=box, zorder=5)

ax.text(x[1], cash / 2, 'cash\n$39.6M', ha='center', va='center', color='white', fontsize=8, zorder=3)
ax.text(x[1], cash + rec / 2, 'receivables\n$18.0M', ha='center', va='center', fontsize=8, zorder=3)
ax.text(x[2], cash + ocf14 / 2, '+$%.1fM' % ocf14, ha='center', va='center', fontsize=8,
        bbox=dict(fc=light, ec='none', pad=1.0), zorder=3)

# gap arrow
ax.annotate('', xy=(0.5, notes), xytext=(0.5, cash),
            arrowprops=dict(arrowstyle='<->', color='black', lw=1))
ax.text(0.54, (cash + notes) / 2, 'Gap\n$%.1fM' % (notes - cash), fontsize=8, va='center', ha='left')

ax.set_xticks(x)
ax.set_xticklabels(['Cash\n(Dec 31, 2024)', 'Cash +\nall receivables',
                    'Cash + 14 months of\nop. cash flow at 2024 pace\n(illustrative)',
                    'Notes principal\ndue May 2026'], fontsize=8)
ax.set_ylabel('US$ millions')
ax.set_ylim(0, 72)
ax.set_title('Cash covers only two-thirds of the $60M notes due May 2026', fontsize=10.5, loc='left')
for s in ['top', 'right']:
    ax.spines[s].set_visible(False)

fig.text(0.01, 0.01, 'Receivables and future cash flow depend on payers paying; TriCare (20-25% of revenue) has suspended payments.',
         fontsize=7, color='#444444', ha='left', va='bottom')
fig.tight_layout(rect=(0, 0.04, 1, 1))


plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
