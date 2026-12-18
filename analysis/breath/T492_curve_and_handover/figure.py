"""Two explanatory examples from the earlier group f2 interval. No model fit."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

from curve import HERE, recordings, trailing, turns, arches, probes

INK = "#183451"
MUTED = "#48627a"
TEAL = "#00766f"
RUST = "#b74724"


def figure():
    rid, fs, raw = next(recordings("f2"))
    assert rid == "f2y01"
    y = trailing(raw, fs, .2)
    events, _ = arches(y, fs, list(turns(y, fs, .2)), "high")
    example = events[events[:, 3] <= .05][0]
    a, c = example[5:7].astype(int)
    assert (a, c) == (17687, 18352)
    plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": MUTED,
                         "xtick.color": MUTED, "ytick.color": MUTED, "font.family": "DejaVu Sans"})
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(9.4, 7.7), dpi=160)
    fig.subplots_adjust(left=.108, right=.958, top=.855, bottom=.155, hspace=.78)
    for panel in (ax, bx):
        panel.spines[:].set_visible(False)
        panel.tick_params(length=0, pad=6, labelsize=10)
        panel.grid(axis="y", color="#dae4e9", lw=.8)
        panel.set_axisbelow(True)
    fig.text(.052, .948, "Two ways a breath can look flat", weight="bold", size=21)
    fig.text(.052, .906, "One respiratory recording  ·  Two peaks above, two short flat patches below", color=MUTED)
    x = np.arange(c-a+1)/fs
    z = y[a:c+1] - (y[a]+y[c])/2
    line = np.linspace(z[0], z[-1], len(z))
    m = x[-1]/2
    mid = np.interp(m, x, z)
    ax.fill_between(x, z, line, color="#d8efeb")
    ax.plot(x, z, color=TEAL, lw=2.7)
    ax.plot([0,x[-1]], z[[0,-1]], "--", color=INK, lw=1.5)
    ax.vlines(m, mid, 0, color=RUST, lw=1.7)
    ax.scatter([0,x[-1]], z[[0,-1]], zorder=5, color=INK, s=42)
    ax.scatter(m, mid, zorder=5, color=RUST, s=44)
    ax.text(0, 20, "First peak", ha="left", weight="bold")
    ax.text(x[-1], 20, "Next peak", ha="right", weight="bold")
    ax.text(m, 20, "Straight line between peaks", ha="center", color=MUTED)
    ax.text(m-.06, -117, "Gap at\nhalf time",
            ha="right", va="center", color=RUST, weight="bold")
    ax.set(xlim=(-.04, 2.70), ylim=(-280,50), xticks=[0,.5,1,1.5,2,2.5],
           yticks=[-250,-125,0], ylabel="Signal offset\n(sensor units)", xlabel="Seconds since first peak")
    bx.set_title("Two falling traces level off, then leave the band in different directions",
                 loc="left", pad=12, fontsize=12, weight="bold")
    bx.axhspan(-10, 10, color="#eaf0f4")
    bx.axvspan(-.2, 0, color="#f9e3b8", alpha=.78)
    bx.hlines([-10, 10], 0, 1.35, color="#687c8d", linestyle="dashed", lw=1.1)
    bx.text(-.10, 41, "Flat\npatch", ha="center", va="center", fontsize=10, weight="bold")
    rows = probes(y, fs)
    for t, color in [(163, TEAL), (169, RUST)]:
        _, span, _, _, r = rows[rows[:,0] == t][0]
        k = fs*t + round(.1*fs)
        indices = np.arange(-fs, round(1.35*fs)+1)
        delta = 100*(y[k+indices]-y[k])/r
        hit = np.flatnonzero((indices > 0) & (np.abs(delta) >= 10))[0]
        print(rid, t, "flat span %", 100*span, "first exit", indices[hit]/fs, "level", delta[hit])
        bx.plot(indices/fs, delta, color=color, lw=2.5, linestyle="-" if t == 163 else (0,(4,2)))
        sx, sy = indices[hit]/fs, delta[hit]
        bx.scatter(sx, sy, s=54, zorder=5, color=color, edgecolors="white")
        bx.annotate(f"{'Up' if sy>0 else 'Down'} after {sx:.2f} s", (sx,sy),
                    xytext=(.61,24) if sy>0 else (.04,-26), color=color, weight="bold",
                    arrowprops=dict(arrowstyle="-", color=color, shrinkB=5))
    bx.set(xlim=(-1.02,1.35), ylim=(-31,61), xticks=[-1,-.5,0,.5,1],
           yticks=[-10,10,30,50], ylabel="Change from end\nof flat patch", xlabel="Seconds from end of flat patch")
    bx.yaxis.set_major_formatter(FuncFormatter(lambda v,_: f"{v:g}%"))
    fig.text(.052,.053,"The band extends 10% of the recent signal range above and below each patch’s final level.",
             color=MUTED, size=10)
    fig.text(.052,.023,"Source   PhysioNet Fantasia  ·  f2y01  ·  200 ms trailing mean  ·  Selected examples, 30–40 min",
             color=MUTED, size=9)
    fig.savefig(HERE / "curve.png")
    plt.close(fig)


if __name__ == "__main__":
    figure()

