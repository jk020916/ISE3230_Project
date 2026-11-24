"""Figure 2 of the report: risk lost/gained per staff member. Reads results.json."""
import json, os
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
o = json.load(open(os.path.join(HERE, "results.json")))
base = o["base"]["risk"]
staff = "ABCDE"
labels = ["A (Junior, 9–13)", "B (Mid, 9–14)", "C (Senior, 10–16)", "D (Junior, 11–15)", "E (Senior, 12–18)"]
loss = [base - o[f"drop_{j}"]["risk"] for j in staff]
gain = [o[f"ext60_{j}"]["risk"] - base for j in staff]

fig, ax = plt.subplots(figsize=(6.5, 3.4), dpi=200)
y, h = np.arange(5), 0.36
b1 = ax.barh(y - h / 2 - 0.01, loss, h, color="#2a78d6", label="Risk lost if staff member removed")
b2 = ax.barh(y + h / 2 + 0.01, gain, h, color="#eb6834", label="Risk gained if shift extended 1 hour")
for b in list(b1) + list(b2):
    ax.text(b.get_width() + 3, b.get_y() + b.get_height() / 2, f"{int(b.get_width())}", va="center", fontsize=8, color="#333")
ax.set_yticks(y, labels, fontsize=8); ax.invert_yaxis(); ax.set_xlim(0, 310)
ax.set_xlabel(f"Change in reviewed risk score (baseline = {base:,.0f})", fontsize=8)
ax.tick_params(axis="x", labelsize=8)
for s in ["top", "right"]: ax.spines[s].set_visible(False)
for s in ["left", "bottom"]: ax.spines[s].set_color("#999")
ax.xaxis.grid(True, color="#e5e5e5"); ax.set_axisbelow(True)
ax.legend(fontsize=7.5, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
plt.tight_layout(); plt.savefig(os.path.join(HERE, "fig_staff_value.png"))
