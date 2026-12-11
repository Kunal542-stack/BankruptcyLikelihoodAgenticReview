import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
history = pd.read_csv("data/history.csv")  # the company's reports up to this one: the 8 inputs (per year, 10-Qs annualized)
peers = pd.read_csv("data/peers.csv")      # same-industry peers at about the same date: the same 8 inputs
facts = json.load(open("data/facts.json"))  # case, numbers, cash, assessment (verdict, reasons, timeline)

fig, ax = plt.subplots(figsize=(7, 3.5))
labels = ['Cash on hand', 'Borrowing room left']
vals = [107.3, 0.6]
y = [1, 0]
ax.barh(y, vals, color='#4C78A8', height=0.5)
ax.axvline(615.9, color='red', linewidth=3)
ax.set_yticks(y)
ax.set_yticklabels(labels, fontsize=10)
ax.set_xlim(0, 720)
ax.set_ylim(-0.6, 1.9)
ax.text(107.3 + 10, 1, '107M', va='center', fontsize=11, fontweight='bold', color='#2F5A8A')
ax.text(0.6 + 10, 0, '0.6M', va='center', fontsize=11, fontweight='bold', color='#2F5A8A')
ax.text(605, 1.75, 'Debt due now: 616M', color='red', fontsize=11, fontweight='bold', ha='right', va='center')
ax.set_xlabel('USD millions')
ax.set_title('Cash and credit cover only a small part of the debt now due', fontsize=12)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()

plt.savefig('chart_2.png', dpi=110, bbox_inches='tight')
