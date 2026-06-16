# worldbank_population_viz.py
# World Bank Population Distribution Visualizer
# Indicator: SP.POP.TOTL | Source: data.worldbank.org

import requests
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

# ── 1. Fetch data from the World Bank API ───────────────────────────────────

BASE_URL = "https://api.worldbank.org/v2/country/{code}/indicator/SP.POP.TOTL"
PARAMS   = {"format": "json", "date": "2023", "per_page": 1}

# World Bank region aggregate codes
REGIONS = {
    "East Asia & Pacific":       "EAS",
    "South Asia":                "SAS",
    "Sub-Saharan Africa":        "SSF",
    "Europe & Central Asia":     "ECS",
    "Latin Am. & Caribbean":     "LCN",
    "Middle East & N. Africa":   "MEA",
    "North America":             "NAC",
}

# World Bank income group aggregate codes
INCOME_GROUPS = {
    "Low Income":          "LIC",
    "Lower Middle Income": "LMC",
    "Upper Middle Income": "UMC",
    "High Income":         "HIC",
}

def fetch_population(code: str) -> float | None:
    """Return latest population (in millions) for a given World Bank code."""
    r = requests.get(BASE_URL.format(code=code), params=PARAMS, timeout=10)
    r.raise_for_status()
    data = r.json()
    try:
        value = data[1][0]["value"]
        return round(value / 1_000_000, 1) if value else None
    except (IndexError, KeyError, TypeError):
        return None

def fetch_trend(code: str = "WLD", start: int = 1960, end: int = 2023) -> pd.DataFrame:
    """Return a time-series DataFrame of world population."""
    params = {"format": "json", "date": f"{start}:{end}", "per_page": 100}
    r = requests.get(BASE_URL.format(code=code), params=params, timeout=10)
    r.raise_for_status()
    rows = r.json()[1]
    df = pd.DataFrame([
        {"year": int(row["date"]), "population_B": row["value"] / 1e9}
        for row in rows if row["value"]
    ]).sort_values("year")
    return df

# ── 2. Collect region & income data ────────────────────────────────────────

print("Fetching region data…")
region_pop  = {k: fetch_population(v) for k, v in REGIONS.items()}
print("Fetching income group data…")
income_pop  = {k: fetch_population(v) for k, v in INCOME_GROUPS.items()}
print("Fetching global trend…")
trend_df    = fetch_trend()

# ── 3. Plot ─────────────────────────────────────────────────────────────────

REGION_COLORS = ["#185FA5","#1D9E75","#D85A30","#7F77DD",
                 "#D4537E","#BA7517","#639922"]
INCOME_COLORS = ["#E24B4A","#D85A30","#378ADD","#1D9E75"]
TREND_COLOR   = "#185FA5"

fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle("World Bank — Total Population (SP.POP.TOTL)", fontsize=15, fontweight="bold")

# — Chart 1: By Region —
ax = axes[0]
labels  = list(region_pop.keys())
values  = list(region_pop.values())
bars = ax.bar(labels, values, color=REGION_COLORS, edgecolor="white", linewidth=0.5)
ax.set_title("Population by Region (2023)", fontsize=12)
ax.set_ylabel("Population (millions)")
ax.set_xticklabels(labels, rotation=35, ha="right", fontsize=8)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}M"))
for bar, val in zip(bars, values):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 20,
            f"{val:,.0f}M", ha="center", va="bottom", fontsize=7.5)
ax.spines[["top", "right"]].set_visible(False)

# — Chart 2: By Income Group —
ax = axes[1]
labels2 = list(income_pop.keys())
values2 = list(income_pop.values())
bars2 = ax.bar(labels2, values2, color=INCOME_COLORS, edgecolor="white", linewidth=0.5)
ax.set_title("Population by Income Group (2023)", fontsize=12)
ax.set_ylabel("Population (millions)")
ax.set_xticklabels(labels2, rotation=20, ha="right", fontsize=9)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}M"))
for bar, val in zip(bars2, values2):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 20,
            f"{val:,.0f}M", ha="center", va="bottom", fontsize=8)
ax.spines[["top", "right"]].set_visible(False)

# — Chart 3: Global Trend —
ax = axes[2]
ax.bar(trend_df["year"], trend_df["population_B"], color=TREND_COLOR,
       alpha=0.85, edgecolor="white", linewidth=0.3)
ax.set_title("Global Population Trend (1960–2023)", fontsize=12)
ax.set_ylabel("Population (billions)")
ax.set_xlabel("Year")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.1f}B"))
ax.spines[["top", "right"]].set_visible(False)

plt.tight_layout()
plt.savefig("worldbank_population.png", dpi=150, bbox_inches="tight")
plt.show()
print("Saved → worldbank_population.png")
