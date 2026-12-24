"""D1: food insecure if fies_raw >= 5, beside the Assignment 4 map (>= 4). N = 079."""
import io
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, requests, mapclassify as mc, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FIG = Path(__file__).resolve().parent.parent / "figures"; FIG.mkdir(exist_ok=True)
def fetch(p): return io.BytesIO(requests.get(BASE + p, timeout=60).content)
hh = pd.read_csv(fetch("pslm_hh_subset.csv"))
gdf = gpd.read_file(fetch("geo/pak_districts_pslm2019.gpkg"))
gdf["dist_code"] = gdf.dist_code.astype("Int64")
valid = hh[hh.fies_raw.notna()]
n_hh = hh.groupby("dist_code").size()
FOCUS = 310                                      # Karachi South
PAL = ["#ffffb2", "#fecc5c", "#fd8d3c", "#f03b20", "#bd0026"]
GRAY = "#c8c8c8"
PROJ = "+proj=aea +lat_1=25 +lat_2=35 +lat_0=30 +lon_0=69 +datum=WGS84 +units=m"

fig, axs = plt.subplots(1, 2, figsize=(14, 8))
for ax, cut in zip(axs, (4, 5)):
    d = valid.assign(wfi=(valid.fies_raw >= cut) * valid.hhweight)
    g = d.groupby("dist_code")[["wfi", "hhweight"]].sum()
    share = 100 * g.wfi / g.hhweight
    j = mc.FisherJenks(share.values, k=5)
    cls = pd.Series(j.yb + 1, index=share.index)
    br = [float(share.min())] + [float(b) for b in j.bins]
    print(f"FIES >= {cut}: breaks {np.round(br, 2).tolist()} | Karachi South "
          f"{share[FOCUS]:.2f}% class {cls[FOCUS]} | class sizes {np.bincount(j.yb).tolist()}")
    m = gdf.assign(share=gdf.dist_code.map(share), cls=gdf.dist_code.map(cls),
                   n=gdf.dist_code.map(n_hh)).to_crs(PROJ)
    for k, c in enumerate(PAL, 1):
        m[m.cls == k].plot(ax=ax, color=c, edgecolor="#888", linewidth=.3)
    none = m[m.share.isna()]
    none.plot(ax=ax, color=GRAY, edgecolor="white", linewidth=.4)
    for p in none.geometry.representative_point():
        ax.annotate("not\nsurveyed", (p.x, p.y), ha="center", va="center", fontsize=5.5)
    m[m.n < 50].plot(ax=ax, facecolor="none", edgecolor="k", hatch="////", linewidth=.3)
    h = [Patch(fc=c, label=f"{br[i]:.1f} – {br[i+1]:.1f} %") for i, c in enumerate(PAL)]
    h += [Patch(fc=GRAY, label="Not surveyed"),
          Patch(fc="white", ec="k", hatch="////", label="< 50 households")]
    ax.legend(handles=h, loc="upper center", bbox_to_anchor=(.5, .02), ncol=2, fontsize=8, frameon=False)
    ax.set_title(f"FIES ≥ {cut}, five Fisher–Jenks classes", fontsize=11); ax.set_axis_off()
fig.suptitle("Food-insecure households by district (%), Pakistan, 2019–20: two thresholds", fontsize=13)
fig.text(.5, 0, "Source: PSLM 2019–20, survey-weighted. Albers equal-area conic. "
         "Each map has its own class breaks: compare legends, not colors alone.", ha="center", fontsize=8.5)
fig.savefig(FIG / "d1_threshold_4_vs_5.svg", bbox_inches="tight")
fig.savefig("/tmp/d1.png", dpi=90, bbox_inches="tight")
