"""Gráfico del README: conversión por canal con intervalo de confianza del 95%."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / "reports/channels.csv").sort_values("conversion_rate").reset_index(drop=True)
muted = d.channel.str.startswith("Self-referral") | d.channel.isin(["Unassigned", "Other"])
fig, ax = plt.subplots(figsize=(9, 4.6))
for y, (r, m) in enumerate(zip(d.itertuples(), muted)):
    color = "#8a8984" if m else "#2a78d6"
    ax.plot([r.ci_low * 100, r.ci_high * 100], [y, y], color=color, lw=2)
    ax.scatter(r.conversion_rate * 100, y, s=64, color=color, zorder=3, edgecolor="white", linewidth=1.5)
    ax.text(r.ci_high * 100 + 0.25, y, f"{r.conversion_rate:.1%}  ({r.sessions:,} sessions)", va="center", fontsize=9, color="#52514e")
ax.set_yticks(range(len(d)), d.channel)
ax.set_xlim(0, 22)
ax.set_xticks(range(0, 21, 5))
ax.xaxis.set_major_formatter("{x:.0f}%")
ax.set_title("Email and true referrals convert best, but email volume is tiny", loc="left", fontsize=12, fontweight="bold", pad=24)
ax.text(0, 1.03, "Purchase conversion rate per session, 95% CI. Gray = not an acquisition channel or not identifiable",
        transform=ax.transAxes, fontsize=9, color="#52514e")
ax.grid(axis="x", color="#e6e5e0", lw=0.8)
ax.set_axisbelow(True)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(length=0)
fig.tight_layout()
fig.savefig(ROOT / "reports/figures/channel_conversion.png", dpi=160)
