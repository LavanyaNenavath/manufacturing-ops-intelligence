"""Render an original executive operations dashboard using verified totals."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd
from pipeline import RAW, REPORT, clean, summarize, pareto, kpis

def main():
    d,_,_=clean(pd.read_csv(RAW)); k=kpis(d)
    bg="#F5F4F1"; ink="#243547"; muted="#586579"; primary="#326B87"; accent="#C2794B"
    fig=plt.figure(figsize=(14,8.5),facecolor=bg)
    fig.text(.045,.94,"Manufacturing Ops Intelligence",fontsize=28,weight="bold",color=ink)
    fig.text(.045,.90,"2025 synthetic steel-production records  |  Portfolio adaptation for Lavanya",fontsize=12,color=muted)
    cards=[("Net output",f"{k['net_output_qty']/1e6:.2f}M units"),("Plan attainment",f"{k['weighted_attainment_pct']:.2f}%"),
           ("Weighted scrap rate",f"{k['weighted_scrap_pct']:.2f}%"),("Recorded downtime",f"{k['downtime_hours']:,.0f} h")]
    for i,(label,value) in enumerate(cards):
        a=fig.add_axes([.045+i*.23,.755,.215,.105]);a.set_facecolor("white");a.set_xticks([]);a.set_yticks([])
        for s in a.spines.values():s.set_visible(False)
        a.text(.055,.70,label,fontsize=11,color=muted,transform=a.transAxes)
        a.text(.055,.22,value,fontsize=21,weight="bold",color=ink,transform=a.transAxes)
    def setup(ax,title):
        ax.set_facecolor(bg);ax.set_title(title,loc="left",fontsize=14,weight="bold",color=ink,pad=10)
        for s in ax.spines.values():s.set_visible(False)
        ax.tick_params(length=0,labelsize=10,colors=ink)
        ax.set_axisbelow(True)
    a=fig.add_axes([.075,.43,.42,.235])
    m=summarize(d,["month"])
    x=range(len(m));a.plot(x,m.planned_qty/1e6,color="#9BA9B4",label="Planned",lw=2,ls="--")
    a.plot(x,m.net_output_qty/1e6,color=primary,label="Net output",lw=2.6,marker="o",markersize=3)
    a.set_xticks(list(x),pd.to_datetime(m.month).dt.strftime("%b"));a.set_ylim(0,3.2)
    a.yaxis.set_major_formatter(FuncFormatter(lambda y,_:f"{y:.1f}M"));a.grid(axis="y",color="#DADDDC")
    a.legend(loc="lower left",frameon=False,ncol=2,fontsize=10);setup(a,"Monthly production vs plan (units)")
    a=fig.add_axes([.65,.43,.29,.235])
    lines=summarize(d,["production_line"]).sort_values("avg_downtime_per_record_min")
    labels=lines.production_line.str.replace(" Line","",regex=False)
    bars=a.barh(labels,lines.avg_downtime_per_record_min,color=[primary]*4+[accent],height=.55)
    a.bar_label(bars,fmt="%.1f",padding=4,fontsize=10,color=ink);a.set_xlim(0,100)
    a.grid(axis="x",color="#DADDDC");setup(a,"Downtime per record (minutes)")
    a=fig.add_axes([.17,.105,.33,.235])
    p=pareto(d).sort_values("downtime_minutes")
    bars=a.barh(p.downtime_reason,p.downtime_minutes/60,color=[primary]*5+[accent],height=.57)
    a.bar_label(bars,labels=[f"{v:,.0f}" for v in p.downtime_minutes/60],padding=4,fontsize=9,color=ink)
    a.set_xlim(0,5200);a.grid(axis="x",color="#DADDDC");setup(a,"Downtime by reason (hours)")
    a=fig.add_axes([.65,.105,.29,.235])
    prod=summarize(d,["product"]).sort_values("scrap_pct")
    bars=a.barh(prod["product"],prod.scrap_pct,color=[primary]*7+[accent],height=.58)
    a.bar_label(bars,labels=[f"{v:.1f}%" for v in prod.scrap_pct],padding=4,fontsize=9,color=ink)
    a.set_xlim(0,5);a.xaxis.set_major_formatter(FuncFormatter(lambda y,_:f"{y:.0f}%"))
    a.grid(axis="x",color="#DADDDC");setup(a,"Weighted scrap rate by product")
    fig.text(.045,.025,"Net output follows the generator's definition; scrap is not subtracted twice. Downtime is summed across records, not factory-clock hours.",fontsize=10,color=muted)
    REPORT.mkdir(exist_ok=True);fig.savefig(REPORT/"operations_dashboard.png",dpi=170,facecolor=bg);plt.close(fig)

if __name__=="__main__": main()
