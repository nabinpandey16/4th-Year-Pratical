"""Reproducible analysis of Experiment 03: NTC thermistor.
Run from the experiment directory: python analysis.py
Data are transcribed from the supplied practical; no fabricated or adjusted observations.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle

ROOT = Path(__file__).resolve().parent
KB = 8.617e-5 # eV/K, as used in the supplied practical
COLORS = {"Heating": "#CB572D", "Cooling": "#2875A8", "Mean": "#148578"}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.labelsize": 11, "axes.titlesize": 11, "legend.frameon": False,
                     "figure.facecolor": "white", "savefig.bbox": "tight",
                     "svg.fonttype": "none", "pdf.fonttype": 42})

def load_data():
    df = pd.read_csv(ROOT / "data/thermistor_observations.csv")
    assert len(df)==24 and df.reading.is_unique
    assert np.array_equal(df.temperature_C, np.arange(21, 91, 3))
    h, c = df.resistance_heating_ohm, df.resistance_cooling_ohm
    assert np.isfinite(df.to_numpy()).all() and (h>0).all() and (c>0).all()
    df["temperature_K"] = df.temperature_C + 273.15
    df["resistance_mean_ohm"] = (h+c)/2
    df["heating_minus_cooling_ohm"] = h-c
    return df

def fit_cycle(df, label):
    r = df[f"resistance_{label.lower()}_ohm"].to_numpy()
    x = 1/df.temperature_K.to_numpy()
    y = -np.log(r) # ln(1 ohm / R), dimensionless
    n = len(x)
    dx = x-x.mean()
    sxx = dx@dx
    m = dx@(y-y.mean())/sxx
    c = y.mean()-m*x.mean()
    fitted = m*x+c
    residual = y-fitted
    sse = residual@residual
    var = sse/(n-2)
    se_m = np.sqrt(var/sxx)
    se_c = np.sqrt(var*(1/n+x.mean()**2/sxx))
    r2 = 1-sse/((y-y.mean())@(y-y.mean()))
    eg, eg_se = -2*KB*m, 2*KB*se_m
    tcrit = stats.t.ppf(.975,n-2)
    check = stats.linregress(x,y)
    assert np.isclose(m,check.slope) and np.isclose(se_m,check.stderr)
    detail = pd.DataFrame({"reading":df.reading, "temperature_C":df.temperature_C,
                           "temperature_K":df.temperature_K, "resistance_ohm":r,
                           "x_inv_K":x, "y_log_inverse_R":y, "x_squared":x*x,
                           "xy":x*y, "fitted_y":fitted, "residual":residual})
    summary = dict(dataset=label,n=n,sum_x=x.sum(),sum_y=y.sum(),sum_x2=(x*x).sum(),
                   sum_xy=(x*y).sum(),sxx=sxx,sse=sse,residual_variance=var,
                   slope_K=m,slope_SE_K=se_m,intercept=c,intercept_SE=se_c,r_squared=r2,
                   effective_gap_eV=eg,fit_SE_eV=eg_se,
                   nominal_95CI_low_eV=eg-tcrit*eg_se,nominal_95CI_high_eV=eg+tcrit*eg_se)
    return detail, summary

def analyze():
    df = load_data()
    results = {label:fit_cycle(df,label) for label in COLORS}
    summary = pd.DataFrame([v[1] for v in results.values()])
    alpha = (df.resistance_mean_ohm.iloc[-1]-df.resistance_mean_ohm.iloc[0])/(df.resistance_mean_ohm.iloc[0]*(df.temperature_C.iloc[-1]-df.temperature_C.iloc[0]))
    span = abs(summary.effective_gap_eV.iloc[0]-summary.effective_gap_eV.iloc[1])/2
    return df,results,summary,alpha,span

def save_figure(fig, name):
    ROOT.joinpath("figures").mkdir(exist_ok=True)
    fig.savefig(ROOT / "figures" / f"{name}.pdf")
    fig.savefig(ROOT / "figures" / f"{name}.svg")
    plt.close(fig)

def plot_setup():
    fig,ax=plt.subplots(figsize=(7.2,3.3))
    ax.set(xlim=(0,10),ylim=(0,5)); ax.axis("off")
    # Schematic, redrawn from the supplied setup. Not a photograph.
    ax.add_patch(Rectangle((1.1,.3),4,0.55,facecolor="#F5C0A5",edgecolor="#8A4427",lw=1.3))
    ax.text(3.1,.57,"Heating source",ha="center",va="center",weight="bold")
    ax.add_patch(Rectangle((1.45,.85),3.3,2.25,facecolor="#E4F4FA",edgecolor="#375A70",lw=1.5))
    ax.add_patch(Rectangle((1.45,.85),3.3,1.6,facecolor="#B7E0EE",edgecolor="none"))
    ax.text(3.22,1.04,"Heated bath",ha="center",va="bottom",color="#315669")
    ax.plot([3.75,3.75],[1.58,3.9],color="#41434B",lw=5,solid_capstyle="round")
    ax.plot([3.75,3.75],[1.58,3.9],color="#E3BC43",lw=2.5)
    ax.add_patch(Circle((3.75,1.58),.13,facecolor="#D94E39",edgecolor="#41434B"))
    ax.add_patch(Circle((2.45,1.65),.16,facecolor="#344054",edgecolor="black"))
    ax.text(.95,1.7,"Thermistor",ha="right",va="center")
    ax.annotate("",xy=(2.28,1.65),xytext=(1.0,1.7),arrowprops={"arrowstyle":"->"})
    ax.annotate("Thermometer",xy=(3.75,3.1),xytext=(4.95,3.65),arrowprops={"arrowstyle":"->"})
    ax.add_patch(FancyBboxPatch((6.8,2.15),2.75,2.25,boxstyle="round,pad=0.08",facecolor="#F7F4EA",edgecolor="#434343",lw=1.4))
    ax.add_patch(Rectangle((7.12,3.46),2.1,.55,facecolor="#DBEEE4",edgecolor="#434343"))
    ax.text(8.17,3.74,r"$R$ ($\Omega$)",ha="center",va="center")
    ax.text(8.17,2.87,"Digital multimeter",ha="center",va="center")
    ax.plot([2.36,2.36,6.8],[1.8,4.53,4.53],color="#202832",lw=1.2)
    ax.plot([6.8,6.8],[4.53,4.16],color="#202832",lw=1.2)
    ax.plot([2.55,2.55,6.43,6.43,6.8],[1.8,4.19,4.19,3.1,3.1],color="#202832",lw=1.2)
    ax.text(3.1,4.75,"Two resistance leads",ha="center",fontsize=9)
    save_figure(fig,"00_setup")

def plot_results(df, results):
    fig,ax=plt.subplots(figsize=(7.2,3.8))
    for label,color in COLORS.items():
        ax.plot(df.temperature_C,df[f"resistance_{label.lower()}_ohm"],"o-",ms=3.5,lw=1.7,label=label,color=color)
    ax.set(xlabel="Temperature (°C)",ylabel="Resistance (Ω)")
    ax.grid(alpha=.18);ax.legend(ncol=3)
    save_figure(fig,"01_resistance_temperature")
    for i,(label,(d,s)) in enumerate(results.items(),start=2):
        fig,(ax,rx)=plt.subplots(2,1,figsize=(7.2,4.8),sharex=True,gridspec_kw={"height_ratios":[2.4,1]},layout="constrained")
        color=COLORS[label]
        x=d.x_inv_K.to_numpy()*1000
        xf=np.linspace(x.min(),x.max(),200)
        ax.scatter(x,d.y_log_inverse_R,color=color,s=20,zorder=3,label="Observed")
        ax.plot(xf,s["slope_K"]*xf/1000+s["intercept"],color="#343B45",lw=1.4,label="OLS fit")
        ax.set(ylabel=r"$\ln(1\,\Omega/R)$",title=f"{label}: effective gap = {s['effective_gap_eV']:.4f} eV; $R^2$ = {s['r_squared']:.4f}")
        ax.legend(loc="lower left")
        rx.axhline(0,color="#343B45",lw=1,ls="--")
        rx.scatter(x,d.residual,s=16,color=color)
        rx.set(xlabel=r"$1/T$ ($10^{-3}\ \mathrm{K}^{-1}$)",ylabel="Residual")
        for a in (ax,rx):a.grid(alpha=.17)
        save_figure(fig,f"0{i}_{label.lower()}_fit")
    fig,ax=plt.subplots(figsize=(7.2,3.3))
    ax.axhline(0,color="#303B47",lw=1)
    ax.plot(df.temperature_C,df.heating_minus_cooling_ohm,"o-",color="#7447A3",ms=3.5)
    j=df.heating_minus_cooling_ohm.idxmax()
    ax.annotate(f"{df.heating_minus_cooling_ohm[j]:.1f} Ω at {df.temperature_C[j]} °C",
                xy=(df.temperature_C[j],df.heating_minus_cooling_ohm[j]),xytext=(42,16.5),
                arrowprops={"arrowstyle":"->","color":"#7447A3"})
    ax.set(xlabel="Temperature (°C)",ylabel="Heating − cooling (Ω)")
    ax.grid(alpha=.18)
    save_figure(fig,"05_cycle_difference")

def main():
    df,results,summary,alpha,span=analyze()
    df.to_csv(ROOT/"data/derived_observations.csv",index=False,float_format="%.10g")
    for label,(detail,_) in results.items():
        detail.to_csv(ROOT/f"data/{label.lower()}_calculations.csv",index=False,float_format="%.12g")
    summary.to_csv(ROOT/"data/fit_summary.csv",index=False,float_format="%.12g")
    plot_setup(); plot_results(df,results)
    print(summary[["dataset","n","slope_K","slope_SE_K","intercept","r_squared","effective_gap_eV","fit_SE_eV"]].to_string(index=False))
    print(f"Endpoint temperature coefficient: {alpha:.6f} per °C")
    print(f"Half inter-cycle gap difference: {span:.5f} eV (sensitivity, not a statistical SE)")

if __name__=="__main__":
    main()
