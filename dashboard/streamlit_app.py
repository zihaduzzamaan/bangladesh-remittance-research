"""Interactive Plotly & Streamlit dashboard for Bangladesh Workers' Remittances (Jul 2015 - Jun 2025)."""

from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Bangladesh Remittance Trends (2015–2025)",
    layout="wide",
    initial_sidebar_state="expanded",
)

FISCAL_MONTH_ORDER = [
    "July", "August", "September", "October", "November", "December",
    "January", "February", "March", "April", "May", "June",
]
CALENDAR_MONTH_ORDER = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

# Design tokens (Operate mode — restrained, high-contrast academic palette)
NAVY = "#1B4965"
TEAL = "#2A9D8F"
CORAL = "#C84B31"
AMBER = "#D97706"
SLATE = "#475569"
INK = "#0F172A"
GRID = "#E2E8F0"
SURFACE = "#F8FAFC"

CUSTOM_CSS = """
<style>
  ::selection { background: #DBEAFE; color: #0F172A; }
  :focus-visible { outline: 2px solid #1B4965 !important; outline-offset: 2px !important; }
  .block-container { padding-top: 2rem; padding-bottom: 2.5rem; max-width: 1280px; }
  h1 {
    font-size: 1.72rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em !important;
    color: #0F172A !important;
    margin-bottom: 0.25rem !important;
  }
  .lead-subtitle {
    color: #475569;
    font-size: 0.92rem;
    line-height: 1.5;
    max-width: 74ch;
    margin-bottom: 1.25rem;
  }
  div[data-testid="stMetric"] {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 0.85rem 1rem;
    font-variant-numeric: tabular-nums;
  }
  div[data-testid="stMetricLabel"] p {
    color: #475569 !important;
    font-size: 0.8rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.01em;
  }
  div[data-testid="stMetricValue"] {
    color: #0F172A !important;
    font-size: 1.55rem !important;
    font-weight: 700 !important;
    font-variant-numeric: tabular-nums;
  }
  div[data-testid="stMetricDelta"] {
    color: #475569 !important;
    font-size: 0.78rem !important;
  }
  .stTabs [data-baseweb="tab-list"] {
    gap: 0.5rem;
    border-bottom: 1px solid #E2E8F0;
    margin-bottom: 0.75rem;
  }
  .stTabs [data-baseweb="tab"] {
    font-weight: 600;
    font-size: 0.92rem;
    padding: 0.55rem 0.9rem;
    color: #475569;
  }
  .stTabs [aria-selected="true"] {
    color: #1B4965 !important;
  }
  div[data-testid="stDataFrame"] {
    font-variant-numeric: tabular-nums;
  }
</style>
"""


def resolve_dataset_path() -> Path | None:
    """Locate remittance_cleaned.csv regardless of working directory (local or Streamlit Cloud)."""
    here = Path(__file__).resolve()
    candidates = [
        here.parent.parent / "data" / "processed" / "remittance_cleaned.csv",
        Path("data/processed/remittance_cleaned.csv"),
        Path("Bangladesh_Remittance_Research/data/processed/remittance_cleaned.csv"),
        here.parent / "remittance_cleaned.csv",
    ]
    for path in candidates:
        if path.exists():
            return path
    return None


@st.cache_data(show_spinner=False)
def load_data(csv_path: str) -> pd.DataFrame:
    """Load and type-enforce the validated 120-month remittance dataset."""
    df = pd.read_csv(csv_path, parse_dates=["date"])
    return df.sort_values("date").reset_index(drop=True)


def apply_chart_theme(fig: go.Figure, title: str, x_title: str, y_title: str, height: int = 385) -> go.Figure:
    """Apply consistent high-contrast academic typography, hover styling, and subtle gridlines."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=INK, family="Inter, Segoe UI, Arial, sans-serif"), x=0.0),
        xaxis=dict(title=dict(text=x_title, font=dict(size=12, color=SLATE)), showgrid=False, linecolor=GRID, tickfont=dict(color=SLATE, size=11)),
        yaxis=dict(title=dict(text=y_title, font=dict(size=12, color=SLATE)), gridcolor=GRID, gridwidth=1, zeroline=False, tickfont=dict(color=SLATE, size=11)),
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        height=height,
        margin=dict(l=44, r=18, t=54, b=42),
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor="#CBD5E1", font=dict(color=INK, size=12)),
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", color=INK),
    )
    return fig


def compute_annual_summary(df_sel: pd.DataFrame, df_full: pd.DataFrame) -> pd.DataFrame:
    """Aggregate fiscal-year metrics while preserving full-series YoY baseline integrity."""
    full_totals = (
        df_full.groupby("fiscal_year", sort=False)["remittance_usd_million"]
        .sum()
        .pct_change()
        .mul(100.0)
        .rename("yoy_growth_pct")
    )
    annual = (
        df_sel.groupby("fiscal_year", sort=False)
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
    return annual.merge(full_totals, on="fiscal_year", how="left")


def compute_seasonal_summary(df_sel: pd.DataFrame) -> pd.DataFrame:
    """Compute calendar-month averages and descriptive seasonal index."""
    overall_mean = df_sel["remittance_usd_million"].mean()
    seasonal = (
        df_sel.groupby(["month_num", "month", "month_short"], as_index=False)
        .agg(
            n_years=("remittance_usd_million", "count"),
            mean_usd_m=("remittance_usd_million", "mean"),
            median_usd_m=("remittance_usd_million", "median"),
            std_usd_m=("remittance_usd_million", "std"),
        )
        .sort_values("month_num")
        .reset_index(drop=True)
    )
    seasonal["seasonal_index_pct"] = (seasonal["mean_usd_m"] / overall_mean) * 100.0
    seasonal["cv_pct"] = (seasonal["std_usd_m"] / seasonal["mean_usd_m"]) * 100.0
    return seasonal


def build_monthly_trend_fig(df_sel: pd.DataFrame, show_ma: bool, show_mean: bool) -> go.Figure:
    """Build interactive monthly time-series chart."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_sel["date"],
        y=df_sel["remittance_usd_million"],
        mode="lines+markers",
        name="Monthly Inflows",
        line=dict(color=NAVY, width=2.2),
        marker=dict(size=4.5, color=NAVY),
        customdata=np.stack([
            df_sel["fiscal_year"],
            df_sel["mom_growth_pct"].fillna(np.nan),
            df_sel["yoy_same_month_growth_pct"].fillna(np.nan),
        ], axis=-1),
        hovertemplate=(
            "<b>%{x|%b %Y}</b> (%{customdata[0]})<br>"
            "Inflow: <b>$%{y:,.2f}M</b><br>"
            "MoM: %{customdata[1]:.2f}% | YoY: %{customdata[2]:.2f}%<extra></extra>"
        ),
    ))
    if show_ma and df_sel["rolling_12m_mean_usd_m"].notna().any():
        fig.add_trace(go.Scatter(
            x=df_sel["date"],
            y=df_sel["rolling_12m_mean_usd_m"],
            mode="lines",
            name="12-Month Trailing Avg",
            line=dict(color=AMBER, width=2.1, dash="dash"),
            hovertemplate="12-Mo Avg (%{x|%b %Y}): <b>$%{y:,.2f}M</b><extra></extra>",
        ))
    if show_mean:
        m_val = df_sel["remittance_usd_million"].mean()
        fig.add_hline(
            y=m_val,
            line_dash="dot",
            line_color=SLATE,
            annotation_text=f"Selection Mean: ${m_val:,.2f}M",
            annotation_position="bottom right",
            annotation_font=dict(size=11, color=SLATE),
        )
    apply_chart_theme(fig, "Monthly Workers' Remittance Inflows", "Month and Year", "Remittance (USD Million)", height=405)
    fig.update_yaxes(tickprefix="$", ticksuffix="M", tickformat=",")
    fig.update_layout(hovermode="x unified", legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    return fig


def build_annual_tot_fig(annual: pd.DataFrame) -> go.Figure:
    """Build interactive fiscal-year total bar chart."""
    max_fy = annual.loc[annual["annual_total_usd_b"].idxmax(), "fiscal_year"]
    min_fy = annual.loc[annual["annual_total_usd_b"].idxmin(), "fiscal_year"]
    colors = [TEAL if fy == max_fy else (CORAL if fy == min_fy else NAVY) for fy in annual["fiscal_year"]]

    fig = go.Figure(go.Bar(
        x=annual["fiscal_year"],
        y=annual["annual_total_usd_b"],
        marker_color=colors,
        text=[f"${v:.2f}B" for v in annual["annual_total_usd_b"]],
        textposition="outside",
        textfont=dict(size=11, color=INK),
        hovertemplate="<b>%{x}</b><br>Total: <b>$%{y:.2f}B</b><extra></extra>",
    ))
    apply_chart_theme(fig, "Annual Remittance Totals (USD Billion)", "Fiscal Year (July–June)", "Total (USD Billion)", height=375)
    fig.update_yaxes(tickprefix="$", ticksuffix="B", range=[0, annual["annual_total_usd_b"].max() * 1.18])
    return fig


def build_annual_growth_fig(g_df: pd.DataFrame) -> go.Figure:
    """Build interactive YoY growth bar chart for valid non-baseline years."""
    g_colors = [TEAL if v >= 0 else CORAL for v in g_df["yoy_growth_pct"]]
    fig = go.Figure(go.Bar(
        x=g_df["fiscal_year"],
        y=g_df["yoy_growth_pct"],
        marker_color=g_colors,
        text=[f"{v:+.1f}%" for v in g_df["yoy_growth_pct"]],
        textposition="outside",
        textfont=dict(size=11, color=INK),
        hovertemplate="<b>%{x}</b><br>YoY Growth: <b>%{y:+.2f}%</b><extra></extra>",
    ))
    fig.add_hline(y=0, line_color=INK, line_width=1.3)
    y_min = min(-22.0, float(g_df["yoy_growth_pct"].min()) * 1.28)
    y_max = max(42.0, float(g_df["yoy_growth_pct"].max()) * 1.22)
    apply_chart_theme(fig, "Annual YoY Remittance Growth (%)", "Fiscal Year (FY2015-16 Baseline Excluded)", "YoY Growth (%)", height=375)
    fig.update_yaxes(ticksuffix="%", range=[y_min, y_max])
    return fig


def build_seasonal_bar_fig(seasonal: pd.DataFrame, overall_mean: float) -> go.Figure:
    """Build interactive calendar-month seasonal index bar chart."""
    colors = [TEAL if m >= overall_mean else "#6C8EAD" for m in seasonal["mean_usd_m"]]
    fig = go.Figure(go.Bar(
        x=seasonal["month_short"],
        y=seasonal["mean_usd_m"],
        marker_color=colors,
        text=[f"{idx:.1f}%" for idx in seasonal["seasonal_index_pct"]],
        textposition="outside",
        textfont=dict(size=11, color=INK),
        customdata=seasonal["seasonal_index_pct"],
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Mean Inflow: <b>$%{y:,.2f}M</b><br>"
            "Seasonal Index: <b>%{customdata:.2f}%</b><extra></extra>"
        ),
    ))
    fig.add_hline(
        y=overall_mean,
        line_dash="dash",
        line_color=CORAL,
        annotation_text=f"Mean: ${overall_mean:,.2f}M (Index = 100%)",
        annotation_position="top left",
        annotation_font=dict(size=11, color=CORAL),
    )
    apply_chart_theme(fig, "Calendar-Month Mean Inflows & Descriptive Seasonal Index", "Calendar Month (Bar Labels = Seasonal Index %)", "Mean Inflow (USD Million)", height=395)
    fig.update_yaxes(tickprefix="$", ticksuffix="M", tickformat=",", range=[0, seasonal["mean_usd_m"].max() * 1.24])
    return fig


def build_heatmap_fig(df_sel: pd.DataFrame, fy_order: list[str]) -> go.Figure:
    """Build chronologically ordered Fiscal-Year x Fiscal-Month heatmap."""
    piv = df_sel.pivot(index="fiscal_year", columns="month", values="remittance_usd_million")
    rows_present = [fy for fy in fy_order if fy in piv.index]
    cols_present = [m for m in FISCAL_MONTH_ORDER if m in piv.columns]
    piv = piv.loc[rows_present, cols_present]
    piv.columns = [c[:3] for c in cols_present]
    fig = px.imshow(
        piv,
        text_auto=".0f",
        color_continuous_scale="YlGnBu",
        aspect="auto",
        labels=dict(x="Fiscal Month (July–June)", y="Fiscal Year", color="USD Million"),
    )
    fig.update_traces(hovertemplate="<b>%{y} — %{x}</b><br>Inflow: <b>$%{z:,.2f}M</b><extra></extra>")
    apply_chart_theme(fig, "Monthly Remittance Heatmap (USD Million)", "Fiscal Month (July–June)", "Fiscal Year", height=420)
    return fig


def main() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    csv_path = resolve_dataset_path()
    if csv_path is None:
        st.error("Dataset `remittance_cleaned.csv` not found. Verify `data/processed/remittance_cleaned.csv` exists.")
        st.stop()

    df_full = load_data(str(csv_path))
    all_fys = list(df_full["fiscal_year"].unique())

    st.title("Bangladesh Workers' Remittance Trends & Seasonal Patterns (2015–2025)")
    st.markdown(
        '<p class="lead-subtitle">Verified official monthly workers\' remittance inflows from Bangladesh Bank '
        '(July 2015 – June 2025, <i>N</i> = 120, measured in USD million). Descriptive &amp; exploratory companion.</p>',
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.header("Analysis Filters")
        preset = st.radio(
            "Period Preset",
            options=["All 10 Years (FY16–FY25)", "Post-Incentive (FY20–FY25)", "Recent 3 Years (FY23–FY25)", "Custom Selection"],
            index=0,
        )
        if preset == "All 10 Years (FY16–FY25)":
            default_fys = all_fys
        elif preset == "Post-Incentive (FY20–FY25)":
            default_fys = all_fys[4:]
        elif preset == "Recent 3 Years (FY23–FY25)":
            default_fys = all_fys[-3:]
        else:
            default_fys = all_fys

        selected_fys = st.multiselect(
            "Fiscal Years",
            options=all_fys,
            default=default_fys,
            disabled=(preset != "Custom Selection"),
        )
        selected_months = st.multiselect("Calendar Months", options=CALENDAR_MONTH_ORDER, default=CALENDAR_MONTH_ORDER)
        show_ma = st.checkbox("Show 12-Month Trailing Average", value=True)
        show_mean = st.checkbox("Show Selection Mean Line", value=True)

        if not selected_fys or not selected_months:
            st.warning("Select at least one fiscal year and one calendar month to render charts.")
            st.stop()

        df_sel = df_full[
            df_full["fiscal_year"].isin(selected_fys) & df_full["month"].isin(selected_months)
        ].copy()

        st.divider()
        st.download_button(
            label="Export Filtered Data (CSV)",
            data=df_sel.to_csv(index=False).encode("utf-8"),
            file_name="bangladesh_remittances_filtered.csv",
            mime="text/csv",
            width="stretch",
        )

    total_b = df_sel["remittance_usd_million"].sum() / 1000.0
    mean_m = df_sel["remittance_usd_million"].mean()
    med_m = df_sel["remittance_usd_million"].median()
    sd_m = df_sel["remittance_usd_million"].std(ddof=1) if len(df_sel) > 1 else None
    cv_pct = (sd_m / mean_m) * 100.0 if sd_m is not None and mean_m > 0 else None
    min_row = df_sel.loc[df_sel["remittance_usd_million"].idxmin()]
    max_row = df_sel.loc[df_sel["remittance_usd_million"].idxmax()]

    mean_sub = f"Median ${med_m:,.2f}M · CV {cv_pct:.2f}%" if cv_pct is not None else f"Median ${med_m:,.2f}M"
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Cumulative Total", f"${total_b:,.2f}B", f"N = {len(df_sel)} monthly observations", delta_color="off")
    c2.metric("Mean Monthly Inflow", f"${mean_m:,.2f}M", mean_sub, delta_color="off")
    c3.metric("Peak Month", f"${max_row['remittance_usd_million']:,.2f}M", max_row["date"].strftime("%b %Y"), delta_color="off")
    c4.metric("Lowest Month", f"${min_row['remittance_usd_million']:,.2f}M", min_row["date"].strftime("%b %Y"), delta_color="off")

    tab1, tab2, tab3 = st.tabs(["Trends & Annual Growth", "Seasonality & Heatmap", "Data & Methodology"])

    with tab1:
        st.plotly_chart(build_monthly_trend_fig(df_sel, show_ma, show_mean), width="stretch")
        annual = compute_annual_summary(df_sel, df_full)
        g_df = annual.dropna(subset=["yoy_growth_pct"])
        col_a, col_b = st.columns(2)
        col_a.plotly_chart(build_annual_tot_fig(annual), width="stretch")
        with col_b:
            if g_df.empty:
                st.info("FY2015-16 is the study baseline (FY2014-15 lies outside the study period). Include FY2016-17 or later to display Year-over-Year growth.")
            else:
                st.plotly_chart(build_annual_growth_fig(g_df), width="stretch")

    with tab2:
        seasonal = compute_seasonal_summary(df_sel)
        st.plotly_chart(build_seasonal_bar_fig(seasonal, mean_m), width="stretch")
        st.plotly_chart(build_heatmap_fig(df_sel, all_fys), width="stretch")

    with tab3:
        st.subheader("Research Question & Interpretive Scope")
        st.markdown(
            "**Central Research Question:** *How have monthly workers' remittance inflows in Bangladesh changed "
            "over the period July 2015 to June 2025, and what recurring seasonal patterns can be identified?*\n\n"
            "- **Descriptive Scope:** Seasonal indices above `100%` highlight months averaging above the overall mean; "
            "they summarize historical regularities rather than causal proof.\n"
            "- **Data Integrity:** All `120` monthly observations match Bangladesh Bank's July 2025 and June 2025 reports (`USD million`); "
            "for `FY2015-16`, summed monthly Annexure-II inflows (`USD 14,806.83M`) and Annexure-I's adjusted annual total (`USD 14,931.18M`) "
            "are both preserved transparently."
        )

        annual_disp = annual.rename(columns={
            "fiscal_year": "Fiscal Year",
            "months": "Months",
            "annual_total_usd_b": "Total ($B)",
            "monthly_mean_usd_m": "Mean ($M)",
            "monthly_std_usd_m": "SD ($M)",
            "monthly_min_usd_m": "Min ($M)",
            "monthly_max_usd_m": "Max ($M)",
            "yoy_growth_pct": "YoY Growth (%)",
        })[["Fiscal Year", "Months", "Total ($B)", "Mean ($M)", "SD ($M)", "Min ($M)", "Max ($M)", "YoY Growth (%)"]].round(2)

        seasonal_disp = seasonal.rename(columns={
            "month": "Month",
            "n_years": "Years",
            "mean_usd_m": "Mean ($M)",
            "median_usd_m": "Median ($M)",
            "std_usd_m": "SD ($M)",
            "seasonal_index_pct": "Seasonal Index (%)",
            "cv_pct": "CV (%)",
        })[["Month", "Years", "Mean ($M)", "Median ($M)", "SD ($M)", "Seasonal Index (%)", "CV (%)"]].round(2)

        col_t1, col_t2 = st.columns(2)
        with col_t1:
            st.markdown("**Fiscal-Year Summary**")
            st.dataframe(annual_disp, width="stretch", hide_index=True)
        with col_t2:
            st.markdown("**Calendar-Month Seasonal Summary**")
            st.dataframe(seasonal_disp, width="stretch", hide_index=True)

        st.markdown("**Filtered Monthly Observations**")
        df_disp = (
            df_sel.assign(date=df_sel["date"].dt.strftime("%Y-%m-%d"))
            .rename(columns={
                "date": "Date",
                "fiscal_year": "Fiscal Year",
                "month": "Month",
                "remittance_usd_million": "Remittance ($M)",
                "mom_growth_pct": "MoM Growth (%)",
                "yoy_same_month_growth_pct": "YoY Same-Month (%)",
                "rolling_12m_mean_usd_m": "12-Mo Avg ($M)",
                "source_department": "Compiling Dept.",
            })[["Date", "Fiscal Year", "Month", "Remittance ($M)", "MoM Growth (%)", "YoY Same-Month (%)", "12-Mo Avg ($M)", "Compiling Dept."]]
            .round(2)
        )
        st.dataframe(df_disp, width="stretch", hide_index=True)


if __name__ == "__main__":
    main()
