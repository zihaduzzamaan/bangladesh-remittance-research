"""
Bangladesh Workers' Remittance Inflows Analysis Pipeline (July 2015 - June 2025)

Reproduces:
1. Raw table extraction from Bangladesh Bank's Monthly Report (July 2025, Annexure-II & I).
2. Data cleaning, validation, and fiscal-year structuring into a tidy CSV dataset.
3. Descriptive, annual, seasonal, monthly growth, and variability analyses.
4. Publication-grade (300 DPI) visualizations saved to ../figures/.
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import pymupdf


# ---------------------------------------------------------------------------
# Configuration and Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_PDF_PATH = BASE_DIR / "data" / "raw" / "bb_remittance_july_2025.pdf"
RAW_EXTRACTED_CSV = BASE_DIR / "data" / "raw" / "bb_annexure2_extracted_raw.csv"
PROCESSED_CSV = BASE_DIR / "data" / "processed" / "remittance_cleaned.csv"
FIGURES_DIR = BASE_DIR / "figures"

FISCAL_MONTHS = [
    "July", "August", "September", "October", "November", "December",
    "January", "February", "March", "April", "May", "June",
]
CALENDAR_MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
MONTH_TO_NUM = {m: i + 1 for i, m in enumerate(CALENDAR_MONTHS)}

STUDY_FISCAL_YEARS = [f"{y}-{y+1}" for y in range(2015, 2025)]  # 2015-2016 .. 2024-2025


def set_publication_style() -> None:
    """Configure balanced academic Matplotlib typography scaled for 3.36-in IEEE column."""
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "font.size": 9.0,
        "axes.titlesize": 10.8,
        "axes.titleweight": "bold",
        "axes.titlepad": 6,
        "axes.labelsize": 9.4,
        "axes.labelweight": "normal",
        "xtick.labelsize": 8.4,
        "ytick.labelsize": 8.6,
        "legend.fontsize": 8.2,
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linestyle": "--",
    })


# ---------------------------------------------------------------------------
# Stage 1: Raw Extraction from Official Bangladesh Bank PDF
# ---------------------------------------------------------------------------
def _parse_annexure2_page(
    page: pymupdf.Page,
    col_centers: dict[str, float],
    fy_x_range: tuple[float, float],
) -> dict[str, dict[str, float]]:
    """Extract numeric table cells from one PDF page using word coordinates."""
    words = page.get_text("words")
    fy_rows: list[tuple[float, str]] = []
    for w in words:
        txt = w[4].strip()
        if len(txt) == 9 and txt[4] == "-" and txt[:4].isdigit() and txt[5:].isdigit():
            if fy_x_range[0] <= w[0] <= fy_x_range[1]:
                fy_rows.append((w[1], txt))
    fy_rows.sort()

    records: dict[str, dict[str, float]] = {fy: {} for _, fy in fy_rows}
    for w in words:
        txt = w[4].strip().replace(",", "")
        try:
            val = float(txt)
        except ValueError:
            continue
        x_mid = (w[0] + w[2]) / 2.0
        y_mid = (w[1] + w[3]) / 2.0
        if y_mid > 700:
            continue
        best_fy = min(fy_rows, key=lambda r: abs(r[0] - y_mid))
        if abs(best_fy[0] - y_mid) > 16:
            continue
        best_col = min(col_centers.items(), key=lambda kv: abs(kv[1] - x_mid))
        if abs(best_col[1] - x_mid) <= 35:
            records[best_fy[1]][best_col[0]] = val
    return records


def extract_raw_annexures(pdf_path: Path) -> tuple[pd.DataFrame, dict[str, float]]:
    """
    Extract Annexure-II (monthly inflows, FY 2014-15 to FY 2025-26) and
    Annexure-I (official annual totals) directly from Bangladesh Bank PDF.
    """
    doc = pymupdf.open(pdf_path)

    # Page 18 (index 17): July..January; Page 19 (index 18): February..June + Total
    p18_cols = {
        "July": 156.0, "August": 218.0, "September": 280.0, "October": 342.0,
        "November": 404.0, "December": 466.0, "January": 528.0,
    }
    p19_cols = {
        "February": 82.0, "March": 144.0, "April": 206.0, "May": 268.0,
        "June": 330.0, "Reported_Total": 392.0,
    }
    r18 = _parse_annexure2_page(doc[17], p18_cols, (45.0, 95.0))
    r19 = _parse_annexure2_page(doc[18], p19_cols, (430.0, 490.0))

    rows = []
    for fy in sorted(r18.keys()):
        merged = {"Fiscal_Year": fy}
        for m in FISCAL_MONTHS:
            merged[m] = r18[fy].get(m, r19.get(fy, {}).get(m, np.nan))
        merged["Reported_Total"] = r19.get(fy, {}).get("Reported_Total", np.nan)
        rows.append(merged)
    raw_df = pd.DataFrame(rows)

    # Extract Annexure-I annual series (Page 17, index 16) for cross-reconciliation
    p17_lines = [ln.strip() for ln in doc[16].get_text("text").splitlines() if ln.strip()]
    annex1_totals: dict[str, float] = {}
    for i, token in enumerate(p17_lines[:-1]):
        if len(token) >= 7 and token[:4].isdigit() and token[4] == "-":
            fy_short = token.split()[0]
            try:
                val = float(p17_lines[i + 1].replace(",", ""))
                annex1_totals[fy_short] = val
            except ValueError:
                pass

    return raw_df, annex1_totals


# ---------------------------------------------------------------------------
# Stage 2: Cleaning, Structuring & Validation
# ---------------------------------------------------------------------------
def build_clean_dataset(raw_df: pd.DataFrame) -> pd.DataFrame:
    """
    Filter to study period (FY2015-16 to FY2024-25), reshape to tidy monthly
    observations, construct ISO dates, validate continuity, and add growth metrics.
    """
    study_df = raw_df[raw_df["Fiscal_Year"].isin(STUDY_FISCAL_YEARS)].copy()

    long_rows = []
    for _, row in study_df.iterrows():
        fy_raw = str(row["Fiscal_Year"])  # e.g., "2015-2016"
        start_yr = int(fy_raw[:4])
        end_yr = int(fy_raw[5:])
        fy_label = f"FY{start_yr}-{str(end_yr)[2:]}"

        for f_idx, month_name in enumerate(FISCAL_MONTHS, start=1):
            cal_year = start_yr if f_idx <= 6 else end_yr
            cal_month_num = MONTH_TO_NUM[month_name]
            obs_date = pd.Timestamp(year=cal_year, month=cal_month_num, day=1)

            # Institutional transition noted on Bangladesh Bank Annexure-II:
            # Up to June 2016: Foreign Exchange Policy Department (FEPD)
            # From July 2016 onward: Statistics Department
            source_dept = (
                "Foreign Exchange Policy Department (FEPD)"
                if obs_date <= pd.Timestamp("2016-06-01")
                else "Statistics Department"
            )

            long_rows.append({
                "date": obs_date,
                "fiscal_year": fy_label,
                "fiscal_month_order": f_idx,
                "calendar_year": cal_year,
                "month": month_name,
                "month_short": month_name[:3],
                "month_num": cal_month_num,
                "remittance_usd_million": float(row[month_name]),
                "source_department": source_dept,
            })

    df = pd.DataFrame(long_rows)
    df = df.sort_values("date").reset_index(drop=True)

    # Derived growth series (strictly within the 120-observation study window)
    df["mom_growth_pct"] = df["remittance_usd_million"].pct_change(periods=1) * 100.0
    df["yoy_same_month_growth_pct"] = df["remittance_usd_million"].pct_change(periods=12) * 100.0
    df["rolling_12m_mean_usd_m"] = df["remittance_usd_million"].rolling(window=12).mean()

    return df


def validate_dataset(df: pd.DataFrame) -> dict[str, object]:
    """Run strict validation checks on coverage, continuity, duplicates, and missingness."""
    expected_dates = pd.date_range("2015-07-01", "2025-06-01", freq="MS")

    missing_by_col = df.isna().sum().to_dict()
    dup_dates = int(df["date"].duplicated().sum())
    exact_continuity = bool(len(df) == 120 and (df["date"].values == expected_dates.values).all())
    all_positive = bool((df["remittance_usd_million"] > 0).all())
    fy_counts = df.groupby("fiscal_year").size().to_dict()

    report = {
        "total_observations": int(len(df)),
        "earliest_date": df["date"].min().strftime("%Y-%m-%d"),
        "latest_date": df["date"].max().strftime("%Y-%m-%d"),
        "duplicate_months": dup_dates,
        "exact_monthly_continuity": exact_continuity,
        "missing_core_remittance_values": int(df["remittance_usd_million"].isna().sum()),
        "missing_values_by_column": {k: int(v) for k, v in missing_by_col.items()},
        "all_values_positive": all_positive,
        "observations_per_fiscal_year": {k: int(v) for k, v in fy_counts.items()},
    }

    assert report["total_observations"] == 120, "Expected 120 monthly observations!"
    assert report["duplicate_months"] == 0, "Duplicate months detected!"
    assert report["exact_monthly_continuity"], "Date continuity check failed!"
    assert report["missing_core_remittance_values"] == 0, "Missing remittance values detected!"
    assert report["all_values_positive"], "Non-positive remittance values detected!"
    return report


# ---------------------------------------------------------------------------
# Stage 3: Statistical & Exploratory Analysis
# ---------------------------------------------------------------------------
def compute_analyses(
    df: pd.DataFrame,
    raw_df: pd.DataFrame,
    annex1_totals: dict[str, float],
) -> dict[str, object]:
    """Compute descriptive, annual, seasonal, growth, and variability tables."""
    series = df["remittance_usd_million"].to_numpy(dtype=float)

    q25 = float(np.percentile(series, 25))
    q75 = float(np.percentile(series, 75))
    mean_val = float(np.mean(series))
    std_val = float(np.std(series, ddof=1))

    min_idx = int(df["remittance_usd_million"].idxmin())
    max_idx = int(df["remittance_usd_million"].idxmax())

    descriptive = {
        "n_observations": int(len(series)),
        "mean_usd_m": mean_val,
        "median_usd_m": float(np.median(series)),
        "std_dev_usd_m": std_val,
        "cv_pct": (std_val / mean_val) * 100.0,
        "min_usd_m": float(df.loc[min_idx, "remittance_usd_million"]),
        "min_month": df.loc[min_idx, "date"].strftime("%Y-%m (%B %Y)"),
        "max_usd_m": float(df.loc[max_idx, "remittance_usd_million"]),
        "max_month": df.loc[max_idx, "date"].strftime("%Y-%m (%B %Y)"),
        "q25_usd_m": q25,
        "q75_usd_m": q75,
        "iqr_usd_m": q75 - q25,
        "skewness": float(df["remittance_usd_million"].skew()),
        "total_10yr_usd_m": float(np.sum(series)),
        "total_10yr_usd_b": float(np.sum(series)) / 1000.0,
    }

    # Annual Fiscal-Year Table
    annual = (
        df.groupby("fiscal_year", sort=False)
        .agg(
            months=("remittance_usd_million", "count"),
            annual_total_usd_m=("remittance_usd_million", "sum"),
            monthly_mean_usd_m=("remittance_usd_million", "mean"),
            monthly_std_usd_m=("remittance_usd_million", "std"),
            monthly_min_usd_m=("remittance_usd_million", "min"),
            monthly_max_usd_m=("remittance_usd_million", "max"),
        )
        .reset_index()
    )
    annual["annual_total_usd_b"] = annual["annual_total_usd_m"] / 1000.0
    annual["yoy_growth_pct"] = annual["annual_total_usd_m"].pct_change() * 100.0

    # Attach Bangladesh Bank Annexure-II & Annexure-I reported annual totals for transparency
    raw_study = raw_df[raw_df["Fiscal_Year"].isin(STUDY_FISCAL_YEARS)].copy()
    raw_study["fiscal_year"] = raw_study["Fiscal_Year"].apply(
        lambda s: f"FY{s[:4]}-{s[7:]}"
    )
    annual = annual.merge(
        raw_study[["fiscal_year", "Reported_Total"]].rename(
            columns={"Reported_Total": "annex2_reported_total_usd_m"}
        ),
        on="fiscal_year",
        how="left",
    )
    annual["annex1_reported_total_usd_m"] = annual["fiscal_year"].apply(
        lambda fy: annex1_totals.get(fy.replace("FY", ""), np.nan)
    )

    # Calendar-Month Seasonal Table (January - December)
    seasonal = (
        df.groupby(["month_num", "month"], as_index=False)
        .agg(
            n_years=("remittance_usd_million", "count"),
            mean_usd_m=("remittance_usd_million", "mean"),
            median_usd_m=("remittance_usd_million", "median"),
            std_usd_m=("remittance_usd_million", "std"),
            min_usd_m=("remittance_usd_million", "min"),
            max_usd_m=("remittance_usd_million", "max"),
        )
        .sort_values("month_num")
        .reset_index(drop=True)
    )
    seasonal["seasonal_index_pct"] = (seasonal["mean_usd_m"] / mean_val) * 100.0
    seasonal["cv_pct"] = (seasonal["std_usd_m"] / seasonal["mean_usd_m"]) * 100.0

    # Fiscal-Year x Fiscal-Month Matrix for Heatmap
    heatmap_pivot = df.pivot(
        index="fiscal_year", columns="fiscal_month_order", values="remittance_usd_million"
    )
    heatmap_pivot.columns = [m[:3] for m in FISCAL_MONTHS]

    # Top/Bottom 5 monthly observations
    top5 = df.nlargest(5, "remittance_usd_million")[
        ["date", "fiscal_year", "remittance_usd_million", "mom_growth_pct", "yoy_same_month_growth_pct"]
    ]
    bottom5 = df.nsmallest(5, "remittance_usd_million")[
        ["date", "fiscal_year", "remittance_usd_million", "mom_growth_pct", "yoy_same_month_growth_pct"]
    ]

    return {
        "descriptive": descriptive,
        "annual": annual,
        "seasonal": seasonal,
        "heatmap_pivot": heatmap_pivot,
        "top5": top5,
        "bottom5": bottom5,
    }


# ---------------------------------------------------------------------------
# Stage 4: Publication-Quality Visualizations (300 DPI)
# ---------------------------------------------------------------------------
def generate_charts(df: pd.DataFrame, analyses: dict[str, object], out_dir: Path) -> None:
    """Generate and save all five required IEEE-quality charts."""
    out_dir.mkdir(parents=True, exist_ok=True)
    set_publication_style()

    # Palette (colorblind-safe academic colors); design width 6.00 in -> 3.36 in print (0.560x)
    navy = "#1B4965"
    teal = "#2A9D8F"
    coral = "#C84B31"
    amber = "#D97706"
    slate = "#4A5568"
    fig_w = 6.00

    # 1. Long-Term Monthly Trend
    fig, ax = plt.subplots(figsize=(fig_w, 2.35), constrained_layout=True)
    ax.plot(
        df["date"], df["remittance_usd_million"],
        color=navy, linewidth=1.5, label="Monthly Inflows", zorder=3
    )
    ax.plot(
        df["date"], df["rolling_12m_mean_usd_m"],
        color=amber, linewidth=1.7, linestyle="--", label="12-Mo Trailing Avg", zorder=4
    )
    overall_mean = analyses["descriptive"]["mean_usd_m"]
    ax.axhline(
        overall_mean, color=slate, linestyle=":", linewidth=1.2,
        label=f"Mean (${overall_mean:,.0f}M)", zorder=2
    )

    # Annotate key observed extrema (strictly factual)
    min_row = df.loc[df["remittance_usd_million"].idxmin()]
    covid_peak = df[df["date"] == pd.Timestamp("2020-07-01")].iloc[0]
    max_row = df.loc[df["remittance_usd_million"].idxmax()]

    ax.scatter(
        [min_row["date"], covid_peak["date"], max_row["date"]],
        [min_row["remittance_usd_million"], covid_peak["remittance_usd_million"], max_row["remittance_usd_million"]],
        color=[coral, teal, coral], s=30, zorder=5
    )
    ax.annotate(
        f"Sep 2017\n${min_row['remittance_usd_million']:,.0f}M",
        xy=(min_row["date"], min_row["remittance_usd_million"]),
        xytext=(pd.Timestamp("2015-08-15"), 560),
        fontsize=8.0, fontweight="normal", color=coral,
        arrowprops=dict(arrowstyle="->", color=coral, lw=0.9, connectionstyle="arc3,rad=0.15"),
    )
    ax.annotate(
        f"Jul 2020\n${covid_peak['remittance_usd_million']:,.0f}M",
        xy=(covid_peak["date"], covid_peak["remittance_usd_million"]),
        xytext=(pd.Timestamp("2020-12-01"), 2820),
        fontsize=8.0, fontweight="normal", color=teal,
        arrowprops=dict(arrowstyle="->", color=teal, lw=0.9),
    )
    ax.annotate(
        f"Mar 2025 Peak\n${max_row['remittance_usd_million']:,.0f}M",
        xy=(max_row["date"], max_row["remittance_usd_million"]),
        xytext=(pd.Timestamp("2022-06-01"), 3260),
        fontsize=8.0, fontweight="normal", color=coral,
        arrowprops=dict(arrowstyle="->", color=coral, lw=0.9),
    )

    ax.set_title("Monthly Remittance Inflows (Jul 2015 – Jun 2025)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Remittance (USD M)")
    ax.set_ylim(450, 3800)
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("'%y"))
    ax.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.95)
    fig.savefig(out_dir / "monthly_trend.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 2. Annual Remittance Comparison (USD Billion)
    annual = analyses["annual"].copy()
    annual["fy_short"] = annual["fiscal_year"].str.replace("FY", "", regex=False)
    fig, ax = plt.subplots(figsize=(fig_w, 2.32), constrained_layout=True)
    max_fy = annual.loc[annual["annual_total_usd_b"].idxmax(), "fiscal_year"]
    min_fy = annual.loc[annual["annual_total_usd_b"].idxmin(), "fiscal_year"]
    bar_colors = [
        teal if fy == max_fy else (coral if fy == min_fy else navy)
        for fy in annual["fiscal_year"]
    ]
    bars = ax.bar(
        annual["fy_short"], annual["annual_total_usd_b"],
        color=bar_colors, edgecolor="#1F2937", linewidth=0.55, width=0.64
    )
    for bar, val in zip(bars, annual["annual_total_usd_b"]):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0, val + 0.55,
            f"{val:.2f}", ha="center", va="bottom", fontsize=7.9, fontweight="normal"
        )
    ax.set_title("Annual Remittance Totals (FY2015–16 to FY2024–25)")
    ax.set_xlabel("Fiscal Year (July–June)")
    ax.set_ylabel("Total (USD Billion)")
    ax.set_ylim(0, 35.0)
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    ax.grid(axis="x", visible=False)
    fig.savefig(out_dir / "annual_comparison.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 3. Average Monthly Seasonal Pattern (January - December)
    seasonal = analyses["seasonal"]
    fig, ax = plt.subplots(figsize=(fig_w, 2.32), constrained_layout=True)
    above_avg = seasonal["mean_usd_m"] >= overall_mean
    s_colors = [teal if flag else "#6C8EAD" for flag in above_avg]
    bars = ax.bar(
        seasonal["month"].str[:3], seasonal["mean_usd_m"],
        color=s_colors, edgecolor="#1F2937", linewidth=0.55, width=0.64
    )
    ax.axhline(
        overall_mean, color=coral, linestyle="--", linewidth=1.4,
        label=f"Overall Mean: ${overall_mean:,.0f}M (Index = 100)"
    )
    for bar, (_, r) in zip(bars, seasonal.iterrows()):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            r["mean_usd_m"] + 45,
            f"{r['seasonal_index_pct']:.1f}",
            ha="center", va="bottom", fontsize=7.6, fontweight="normal",
            bbox=dict(boxstyle="round,pad=0.06", facecolor="white", edgecolor="none", alpha=0.90),
            zorder=5,
        )
    ax.set_title("Monthly Mean Inflows & Seasonal Index (Jan–Dec)")
    ax.set_xlabel("Calendar Month (Bar Labels = Seasonal Index %)")
    ax.set_ylabel("Mean Inflow (USD M)")
    ax.set_ylim(0, 2680)
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left", frameon=True, facecolor="white")
    fig.savefig(out_dir / "monthly_seasonality.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 4. Seasonal Heatmap (Fiscal Year x Fiscal Month July-June)
    heatmap_pivot = analyses["heatmap_pivot"].copy()
    heatmap_pivot.index = [s.replace("FY", "") for s in heatmap_pivot.index]
    fig, ax = plt.subplots(figsize=(fig_w, 2.80), constrained_layout=True)
    sns.heatmap(
        heatmap_pivot,
        annot=True,
        fmt=".0f",
        cmap="YlGnBu",
        linewidths=0.6,
        linecolor="white",
        cbar_kws={"label": "USD Million", "pad": 0.015, "fraction": 0.032},
        annot_kws={"size": 7.6, "weight": "normal"},
        ax=ax,
    )
    ax.grid(False)
    ax.set_title("Monthly Remittance Heatmap (FY2015–16 to FY2024–25)")
    ax.set_xlabel("Fiscal Month (July–June)")
    ax.set_ylabel("Fiscal Year")
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0, fontsize=8.2)
    ax.set_xticklabels(ax.get_xticklabels(), rotation=0, fontsize=8.2)
    fig.savefig(out_dir / "seasonal_heatmap.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # 5. Annual Year-over-Year Growth (%)
    growth_df = annual.dropna(subset=["yoy_growth_pct"]).copy()
    fig, ax = plt.subplots(figsize=(fig_w, 2.15), constrained_layout=True)
    g_colors = [teal if v >= 0 else coral for v in growth_df["yoy_growth_pct"]]
    bars = ax.bar(
        growth_df["fy_short"], growth_df["yoy_growth_pct"],
        color=g_colors, edgecolor="#1F2937", linewidth=0.55, width=0.60
    )
    ax.axhline(0.0, color="#111827", linewidth=1.1)
    for bar, val in zip(bars, growth_df["yoy_growth_pct"]):
        offset = 1.6 if val >= 0 else -2.0
        va = "bottom" if val >= 0 else "top"
        ax.text(
            bar.get_x() + bar.get_width() / 2.0, val + offset,
            f"{val:+.1f}%", ha="center", va=va, fontsize=7.9, fontweight="normal"
        )
    ax.set_title("Annual Remittance Growth Rate (FY2016–17 to FY2024–25)")
    ax.set_xlabel("Fiscal Year (FY15–16 excluded as baseline)")
    ax.set_ylabel("YoY Growth (%)")
    ax.set_ylim(-26, 47)
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    ax.grid(axis="x", visible=False)
    fig.savefig(out_dir / "annual_growth.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main Execution Entry Point
# ---------------------------------------------------------------------------
def main() -> None:
    raw_df, annex1_totals = extract_raw_annexures(RAW_PDF_PATH)
    RAW_EXTRACTED_CSV.parent.mkdir(parents=True, exist_ok=True)
    raw_df.to_csv(RAW_EXTRACTED_CSV, index=False)

    clean_df = build_clean_dataset(raw_df)
    validation = validate_dataset(clean_df)

    PROCESSED_CSV.parent.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(PROCESSED_CSV, index=False)

    analyses = compute_analyses(clean_df, raw_df, annex1_totals)
    generate_charts(clean_df, analyses, FIGURES_DIR)

    # Print comprehensive verification summary
    print("=== VALIDATION REPORT ===")
    print(json.dumps(validation, indent=2))

    print("\n=== DESCRIPTIVE STATISTICS (USD MILLION, N=120) ===")
    for k, v in analyses["descriptive"].items():
        if isinstance(v, float):
            print(f"  {k:24s}: {v:,.2f}")
        else:
            print(f"  {k:24s}: {v}")

    print("\n=== ANNUAL FISCAL YEAR ANALYSIS ===")
    pd.set_option("display.max_columns", 20)
    pd.set_option("display.width", 160)
    print(analyses["annual"].to_string(index=False))

    print("\n=== CALENDAR MONTH SEASONAL ANALYSIS ===")
    print(analyses["seasonal"].to_string(index=False))

    print("\n=== TOP 5 HIGHEST MONTHS ===")
    print(analyses["top5"].to_string(index=False))

    print("\n=== BOTTOM 5 LOWEST MONTHS ===")
    print(analyses["bottom5"].to_string(index=False))

    # Print MoM and YoY summary metrics
    mom_valid = clean_df["mom_growth_pct"].dropna()
    yoy_valid = clean_df["yoy_same_month_growth_pct"].dropna()
    print(f"\nMoM growth valid N={len(mom_valid)}: mean={mom_valid.mean():.2f}%, std={mom_valid.std(ddof=1):.2f}%, min={mom_valid.min():.2f}% ({clean_df.loc[mom_valid.idxmin(), 'date'].strftime('%Y-%m')}), max={mom_valid.max():.2f}% ({clean_df.loc[mom_valid.idxmax(), 'date'].strftime('%Y-%m')})")
    print(f"YoY same-month growth valid N={len(yoy_valid)}: mean={yoy_valid.mean():.2f}%, std={yoy_valid.std(ddof=1):.2f}%, min={yoy_valid.min():.2f}% ({clean_df.loc[yoy_valid.idxmin(), 'date'].strftime('%Y-%m')}), max={yoy_valid.max():.2f}% ({clean_df.loc[yoy_valid.idxmax(), 'date'].strftime('%Y-%m')})")


if __name__ == "__main__":
    main()
