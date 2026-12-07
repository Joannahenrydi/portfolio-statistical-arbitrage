"""Generate the README research figure from the repository's source results."""

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
plt.rcParams.update({
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
    "axes.labelcolor": "#24364a",
    "text.color": "#152538",
    "grid.alpha": 0.2,
    "svg.hashsalt": "research-figure",
})

import csv
from datetime import date

source = ROOT / "reports/stat_arb_v13_soft/S3_cost_gate_rv_rebalances.csv"
with source.open(newline="") as stream:
    rows = [row for row in csv.DictReader(stream)
            if "2017-01-01" <= row["session"] <= "2020-12-31"]
dates = [date.fromisoformat(row["session"]) for row in rows]
ratios = [float(row["delta_expected_alpha"]) / float(row["cost_gate"]) for row in rows]
admitted = sum(row["trade_admitted"].lower() == "true" for row in rows)

fig, ax = plt.subplots(figsize=(9.4, 4.3), layout="constrained")
ax.set_title("Stat-Arb v13 | Incremental cost admission", loc="left")
ax.scatter(dates, ratios, s=15, color="#16697a", alpha=0.78, label="Decision record")
ax.axhline(1, color="#a34535", linestyle="--", label="Admission threshold (1.0)")
ax.set_ylabel("Expected alpha change / recorded gate")
ax.set_xlabel(f"2017–2020 development | {admitted} admitted / {len(rows)} decision records")
ax.set_ylim(0, 1.12)
ax.grid(axis="y")
ax.legend(loc="lower right", frameon=False)

output = ROOT / "figures/research.svg"
output.parent.mkdir(exist_ok=True)
fig.savefig(output, facecolor="white", metadata={"Date": None})
plt.close(fig)
svg = output.read_text(encoding="utf-8")
output.write_text("\n".join(line.rstrip() for line in svg.splitlines()) + "\n", encoding="utf-8")
