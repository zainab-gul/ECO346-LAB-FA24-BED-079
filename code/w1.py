"""W1: solar share 2018 beside 2023, Equal Earth, same palette and limits. N = 079."""
import io
from pathlib import Path
import numpy as np, pandas as pd, geopandas as gpd, requests, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch
from matplotlib import cm

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FIG = Path(__file__).resolve().parent.parent / "figures"; FIG.mkdir(exist_ok=True)
world = gpd.read_file(io.BytesIO(requests.get(BASE + "geo/world_ne110.gpkg", timeout=60).content))
owid = pd.read_csv(BASE + "external/owid_energy_solar.csv")
focus = pd.read_csv(BASE + "countries.csv").iloc[(79 - 1) % 217]
KEY, GRAY = "ISO_A3_EH", "#c8c8c8"

def clean(year):
    d = owid[(owid.year == year) & owid.solar_share_elec.notna()]
    d = d[d.iso_code.notna() & (d.iso_code.str.strip() != "") & ~d.iso_code.str.startswith("OWID_")]
    return d.drop_duplicates("iso_code").set_index("iso_code").solar_share_elec

for y in (2018, 2023):
    s = clean(y); world[f"v{y}"] = world[KEY].map(s)
    print(y, "map units with a value:", int(world[f"v{y}"].notna().sum()),
          "|", focus.country, s.get(focus.iso3, "no value"))

bins = [0, .5, 1, 2.5, 5, 10, 20, 41]          # same limits as Assignment 3
assert world[["v2018", "v2023"]].max().max() <= bins[-1]
cmap = ListedColormap(plt.get_cmap("YlOrBr")(np.linspace(.12, 1, len(bins) - 1)))
norm = BoundaryNorm(bins, cmap.N)
mp = world[world.CONTINENT != "Antarctica"].to_crs(8857)

fig, axs = plt.subplots(1, 2, figsize=(13, 5.4))
fig.subplots_adjust(left=.01, right=.99, top=.84, bottom=.2, wspace=.02)
for ax, y in zip(axs, (2018, 2023)):
    col = f"v{y}"
    mp[mp[col].isna()].plot(ax=ax, color=GRAY, edgecolor="#777", linewidth=.2)
    mp[mp[col].notna()].plot(ax=ax, column=col, cmap=cmap, norm=norm, edgecolor="#777", linewidth=.2)
    ax.set_axis_off(); ax.set_title(str(y), fontsize=11)
fig.suptitle("Solar share of electricity generation (%), 2018 and 2023, Equal Earth (EPSG:8857)\n"
             "Source: Our World in Data; Natural Earth 1:110m. Antarctica omitted.", fontsize=11)
cax = fig.add_axes([.28, .11, .42, .03])
cb = fig.colorbar(cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax, orientation="horizontal",
                  ticks=bins, spacing="uniform")
cb.set_label("Solar share (% of total generation), one scale for both maps", fontsize=9)
fig.legend(handles=[Patch(fc=GRAY, label="No data")], loc="lower right", frameon=False)
fig.savefig(FIG / "w1_solar_2018_vs_2023.svg"); fig.savefig("/tmp/w1.png", dpi=110)
