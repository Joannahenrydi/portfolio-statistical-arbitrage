"""Rebuild the figure using only aggregate statistics."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scripts.ml_study import OUT


def main():
    x = (
        pd.read_csv(OUT / "summary.csv", index_col=0)
        .drop(index="Blend")
        .sort_values("ic", ascending=False)
    )
    navy, teal, rust = "#18354F", "#00776C", "#AE4627"
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5.8))
    fig.subplots_adjust(left=0.16, right=0.96, top=0.72, bottom=0.24, wspace=0.25)
    fig.text(
        0.04,
        0.89,
        "No model reliably improved on the equal blend",
        size=21,
        weight="bold",
        color=navy,
    )
    fig.text(
        0.04,
        0.81,
        "US equities   /   35 expanding-window predictions   /   2022–2024 historical development",
        size=12,
        color=navy,
    )
    y = np.arange(len(x))
    a.axvline(0, color=navy, ls="--", lw=1)
    a.hlines(y, x.low, x.high, color=teal, lw=3)
    a.scatter(x.delta, y, color=navy, zorder=3)
    a.set_yticks(y, x.index)
    a.set_title("Rank IC gain vs. blend · 95% interval", loc="left", color=navy, weight="bold")
    b.barh(y - 0.16, x.spread_0, height=0.3, color=teal, label="Gross")
    b.barh(y + 0.16, x.spread_5, height=0.3, color=rust, label="5 bp per side per leg")
    b.axvline(0, color=navy, lw=0.8)
    b.set_yticks([])
    b.set_title("Top minus bottom quintile (bp)", loc="left", color=navy, weight="bold")
    b.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2, frameon=False, fontsize=9)
    for ax in [a, b]:
        ax.set_ylim(len(x) - 0.5, -0.5)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, colors=navy, pad=6)
        ax.grid(axis="x", color="#DCE6EA")
        ax.set_axisbelow(True)
    fig.text(
        0.04,
        0.045,
        "Intervals use paired date-level differences with three HAC lags. Spread stress assumes full turnover on both legs. Borrow is excluded.",
        size=10,
        color=navy,
    )
    fig.savefig(OUT / "comparison.png", dpi=160)


if __name__ == "__main__":
    main()
