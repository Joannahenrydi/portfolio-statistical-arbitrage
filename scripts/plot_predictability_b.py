"""Plot the aggregate results without access to private data."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from scripts.predictability_b import OUT


def main():
    data = pd.read_csv(OUT/"summary.csv").query("window == 'development'")
    navy, teal, orange = "#163451", "#00766B", "#AD4726"
    fig, (a,b) = plt.subplots(1,2,figsize=(12,5.4))
    fig.subplots_adjust(left=.08, right=.97, top=.72, bottom=.22, wspace=.25)
    fig.text(.05,.89,"The blended score showed no clear 21-session edge",size=20,weight="bold",color=navy)
    fig.text(.05,.81,"2022–2024 development   /   35 snapshots at 21 sessions   /   Mean sector-adjusted rank IC −0.0040",size=12,color=navy)
    for ax in (a,b):
        ax.spines[:].set_visible(False)
        ax.grid(axis="y",color="#DFE6EC")
        ax.set_axisbelow(True)
        ax.tick_params(length=0,colors=navy)
    for key, label, color in [("fundamental_surprise","Fundamental",teal),("momentum","Momentum",orange),("blend","Blend",navy)]:
        x = data[data.signal == key].sort_values("horizon")
        a.plot(range(6),x["mean"],"o-",color=color,label=label,lw=2)
    a.set_xticks(range(6),x.horizon)
    a.axhline(0,color=navy,lw=.7)
    a.legend(ncol=3,loc="upper center",frameon=False,fontsize=9)
    a.set_ylim(min(-.025,data["mean"].min()-.005),data["mean"].max()+.014)
    a.set_title("Mean rank IC by forward horizon (sessions)",loc="left",color=navy,weight="bold")
    q = x[x.horizon == 21].iloc[0][["q1","q2","q3","q4","q5"]].astype(float)*100
    bars = b.bar(["Q1 low","Q2","Q3","Q4","Q5 high"],q,color=[orange,navy,navy,navy,teal])
    b.bar_label(bars,fmt="%.3f%%",padding=4,color=navy)
    b.set_ylim(0,1)
    b.set_title("Mean 21-session return by blend quintile",loc="left",color=navy,weight="bold")
    fig.text(.05,.065,"Quintiles are formed within sectors and averaged equally across sectors. Returns exclude implementation costs. Horizons other than 21 are exploratory.",size=9,color=navy)
    fig.savefig(OUT/"study.png",dpi=160)


if __name__ == "__main__":
    main()
