"""Bangladesh Workers' Remittance Observatory (2015-2025) — Plotly & Streamlit analytical UI."""

from pathlib import Path
import html
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Bangladesh Remittance Observatory (2015–2025)",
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

# Design tokens (restrained academic palette with verified >=4.5:1 contrast)
NAVY = "#1B4965"
TEAL = "#2A9D8F"
CORAL = "#C84B31"
AMBER = "#D97706"
SLATE = "#475569"
INK = "#0F172A"
GRID = "#E2E8F0"
SURFACE = "#F8FAFC"

# Documented historical regime milestones verified in the research paper
POLICY_MILESTONES = [
    ("2019-07-01", "Jul 2019: 2% Cash Incentive", NAVY),
    ("2020-04-01", "Apr 2020: Lockdown Dip", CORAL),
    ("2020-07-01", "Jul 2020: Pandemic Surge", TEAL),
    ("2022-01-01", "Jan 2022: 2.5% Incentive", AMBER),
]

CUSTOM_CSS = """
<style>
  ::selection { background: #DBEAFE; color: #0F172A; }
  :focus-visible { outline: 2px solid #1B4965 !important; outline-offset: 2px !important; }
  .block-container { padding-top: 1.75rem; padding-bottom: 2.5rem; max-width: 1280px; }
  h1 {
    font-size: 1.85rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.025em !important;
    line-height: 1.18 !important;
    color: #0F172A !important;
    margin-bottom: 0.35rem !important;
  }
  .scope-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem 1.25rem;
    padding: 0.6rem 0.9rem;
    margin-bottom: 1.15rem;
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    font-size: 0.82rem;
    color: #334155;
    line-height: 1.45;
  }
  .scope-bar strong { color: #0F172A; font-weight: 600; }
  .kpi-strip {
    display: grid;
    grid-template-columns: 1.45fr 1fr 1fr 1fr;
    gap: 0.75rem;
    margin-bottom: 1.25rem;
  }
  @media (max-width: 960px) {
    .kpi-strip { grid-template-columns: 1fr 1fr; }
  }
  @media (max-width: 560px) {
    .kpi-strip { grid-template-columns: 1fr; }
  }
  .kpi-anchor {
    background-color: #1B4965;
    color: #FFFFFF;
    border-radius: 8px;
    padding: 1rem 1.15rem;
    font-variant-numeric: tabular-nums;
  }
  .kpi-anchor-label {
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.02em;
    text-transform: uppercase;
    color: #DBEAFE;
    margin-bottom: 0.25rem;
  }
  .kpi-anchor-value {
    font-size: 1.85rem;
    font-weight: 700;
    line-height: 1.15;
    color: #FFFFFF;
    margin-bottom: 0.3rem;
  }
  .kpi-anchor-sub {
    font-size: 0.8rem;
    color: #E2E8F0;
  }
  .kpi-tile {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 0.95rem 1.05rem;
    font-variant-numeric: tabular-nums;
  }
  .kpi-tile-label {
    font-size: 0.78rem;
    font-weight: 600;
    color: #475569;
    margin-bottom: 0.25rem;
  }
  .kpi-tile-value {
    font-size: 1.42rem;
    font-weight: 700;
    line-height: 1.2;
    color: #0F172A;
    margin-bottom: 0.3rem;
  }
  .kpi-tile-sub {
    font-size: 0.78rem;
    color: #475569;
  }
  .clarify-box {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 0.85rem 1rem;
    font-size: 0.86rem;
    line-height: 1.55;
    color: #1E293B;
    max-width: 74ch;
  }
  .clarify-box h4 {
    margin: 0 0 0.35rem 0;
    font-size: 0.92rem;
    font-weight: 700;
    color: #0F172A;
  }
  .stTabs [data-baseweb="tab-list"] {
    gap: 0.5rem;
    border-bottom: 1px solid #E2E8F0;
    margin-bottom: 0.85rem;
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


def resolve_dataset_path(relative_subpath: str) -> Path | None:
    """Locate a dataset CSV regardless of working directory (local or Streamlit Cloud)."""
    here = Path(__file__).resolve()
    filename = Path(relative_subpath).name
    candidates = [
        here.parent.parent / relative_subpath,
        Path(relative_subpath),
        Path("Bangladesh_Remittance_Research") / relative_subpath,
        here.parent / filename,
    ]
    for path in candidates:
        if path.exists():
            return path
    return None


@st.cache_data(show_spinner=False)
def load_data(csv_path: str) -> pd.DataFrame:
    """Load and type-enforce a remittance dataset."""
    df = pd.read_csv(csv_path, parse_dates=["date"])
    return df.sort_values("date").reset_index(drop=True)


def apply_chart_theme(fig: go.Figure, title: str, x_title: str, y_title: str, height: int = 390) -> go.Figure:
    """Apply consistent high-contrast academic typography, hover styling, and subtle gridlines."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=INK, family="Inter, Segoe UI, Arial, sans-serif"), x=0.0),
        xaxis=dict(title=dict(text=x_title, font=dict(size=12, color=SLATE)), showgrid=False, linecolor=GRID, tickfont=dict(color=SLATE, size=11)),
        yaxis=dict(title=dict(text=y_title, font=dict(size=12, color=SLATE)), gridcolor=GRID, gridwidth=1, zeroline=False, tickfont=dict(color=SLATE, size=11)),
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        height=height,
        margin=dict(l=44, r=18, t=58, b=42),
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


def compute_peak_month_drift(df_sel: pd.DataFrame) -> pd.DataFrame:
    """Identify the peak inflow month inside each selected fiscal year."""
    rows = []
    for fy, grp in df_sel.groupby("fiscal_year", sort=False):
        pk = grp.loc[grp["remittance_usd_million"].idxmax()]
        rows.append({
            "Fiscal Year": fy,
            "Peak Month": pk["month"],
            "Calendar Date": pk["date"].strftime("%b %Y"),
            "Peak Inflow ($M)": round(float(pk["remittance_usd_million"]), 2),
        })
    return pd.DataFrame(rows)


def build_monthly_trend_fig(df_sel: pd.DataFrame, show_ma: bool, show_mean: bool, show_milestones: bool) -> go.Figure:
    """Build interactive monthly time-series chart with optional documented policy milestones."""
    # Aggregate by month when viewing the 2,500-row synthetic demo so each month plots a single mean point
    if df_sel["date"].duplicated().any():
        df_plot = (
            df_sel.groupby(["date", "fiscal_year"], as_index=False)
            .agg(remittance_usd_million=("remittance_usd_million", "mean"))
            .sort_values("date")
            .reset_index(drop=True)
        )
        df_plot["mom_growth_pct"] = df_plot["remittance_usd_million"].pct_change(1) * 100.0
        df_plot["yoy_same_month_growth_pct"] = df_plot["remittance_usd_million"].pct_change(12) * 100.0
        df_plot["rolling_12m_mean_usd_m"] = df_plot["remittance_usd_million"].rolling(12).mean()
        trace_name = "Monthly Simulated Mean"
    else:
        df_plot = df_sel
        trace_name = "Monthly Inflows"

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_plot["date"],
        y=df_plot["remittance_usd_million"],
        mode="lines+markers",
        name=trace_name,
        line=dict(color=NAVY, width=2.2),
        marker=dict(size=4.5, color=NAVY),
        customdata=np.stack([
            df_plot["fiscal_year"],
            df_plot["mom_growth_pct"].fillna(np.nan),
            df_plot["yoy_same_month_growth_pct"].fillna(np.nan),
        ], axis=-1),
        hovertemplate=(
            "<b>%{x|%b %Y}</b> (%{customdata[0]})<br>"
            "Inflow: <b>$%{y:,.2f}M</b><br>"
            "MoM: %{customdata[1]:.2f}% | YoY: %{customdata[2]:.2f}%<extra></extra>"
        ),
    ))
    if show_ma and df_plot["rolling_12m_mean_usd_m"].notna().any():
        fig.add_trace(go.Scatter(
            x=df_plot["date"],
            y=df_plot["rolling_12m_mean_usd_m"],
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
    if show_milestones:
        min_d, max_d = df_plot["date"].min(), df_plot["date"].max()
        for dt_str, label, col in POLICY_MILESTONES:
            dt = pd.Timestamp(dt_str)
            if min_d <= dt <= max_d:
                fig.add_vline(
                    x=dt,
                    line_dash="dot",
                    line_width=1.2,
                    line_color=col,
                    opacity=0.65,
                )
                fig.add_annotation(
                    x=dt,
                    y=1.0,
                    yref="paper",
                    text=label,
                    showarrow=False,
                    textangle=0,
                    yanchor="bottom",
                    font=dict(size=10, color=col),
                    bgcolor="rgba(255,255,255,0.88)",
                )

    apply_chart_theme(fig, "Monthly Workers' Remittance Trajectory & Policy Regime Markers", "Month and Year", "Remittance (USD Million)", height=420)
    fig.update_yaxes(tickprefix="$", ticksuffix="M", tickformat=",")
    fig.update_layout(hovermode="x unified", legend=dict(orientation="h", yanchor="bottom", y=1.05, xanchor="right", x=1))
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
    apply_chart_theme(fig, "Calendar-Month Mean Inflows & Descriptive Seasonal Index", "Calendar Month (Labels = Seasonal Index %)", "Mean Inflow (USD Million)", height=395)
    fig.update_yaxes(tickprefix="$", ticksuffix="M", tickformat=",", range=[0, seasonal["mean_usd_m"].max() * 1.24])
    return fig


def build_heatmap_fig(df_sel: pd.DataFrame, fy_order: list[str]) -> go.Figure:
    """Build chronologically ordered Fiscal-Year x Fiscal-Month heatmap."""
    piv = df_sel.pivot_table(index="fiscal_year", columns="month", values="remittance_usd_million", aggfunc="mean")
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
    apply_chart_theme(fig, "Cross-Year Fiscal-Month Heatmap (USD Million)", "Fiscal Month (July–June)", "Fiscal Year", height=420)
    return fig


def render_kpi_strip(
    total_b: float,
    n_obs: int,
    decade_delta_str: str,
    mean_m: float,
    med_m: float,
    cv_pct: float | None,
    max_row: pd.Series,
    min_row: pd.Series,
    seasonal_top_str: str,
    is_synthetic: bool = False,
) -> None:
    """Render an asymmetric anchor KPI band matching the research editorial hierarchy."""
    cv_txt = f"Median ${med_m:,.2f}M · CV {cv_pct:.2f}%" if cv_pct is not None else f"Median ${med_m:,.2f}M"
    spread_ratio = max_row["remittance_usd_million"] / min_row["remittance_usd_million"]
    anchor_lbl = "Simulated Volume (Synthetic Demo)" if is_synthetic else "Cumulative Formal Volume"
    obs_lbl = "simulated rows" if is_synthetic else "verified monthly records"
    html_block = f"""
    <div class="kpi-strip">
      <div class="kpi-anchor">
        <div class="kpi-anchor-label">{anchor_lbl}</div>
        <div class="kpi-anchor-value">${total_b:,.2f}B</div>
        <div class="kpi-anchor-sub">N = {n_obs:,} {obs_lbl} · {html.escape(decade_delta_str)}</div>
      </div>
      <div class="kpi-tile">
        <div class="kpi-tile-label">Monthly Average &amp; Dispersion</div>
        <div class="kpi-tile-value">${mean_m:,.2f}M</div>
        <div class="kpi-tile-sub">{html.escape(cv_txt)}</div>
      </div>
      <div class="kpi-tile">
        <div class="kpi-tile-label">Observed Range (Peak / Trough)</div>
        <div class="kpi-tile-value">${max_row['remittance_usd_million']:,.2f}M</div>
        <div class="kpi-tile-sub">{max_row['date'].strftime('%b %Y')} peak vs. ${min_row['remittance_usd_million']:,.2f}M ({min_row['date'].strftime('%b %Y')}, {spread_ratio:.2f}x)</div>
      </div>
      <div class="kpi-tile">
        <div class="kpi-tile-label">Descriptive Seasonal Peak</div>
        <div class="kpi-tile-value">{html.escape(seasonal_top_str)}</div>
        <div class="kpi-tile-sub">Index &gt; 100 indicates above-mean month</div>
      </div>
    </div>
    """
    st.markdown(html_block, unsafe_allow_html=True)


def main() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    official_path = resolve_dataset_path("data/processed/remittance_cleaned.csv")
    synthetic_path = resolve_dataset_path("data/synthetic_demo/remittance_synthetic_2500.csv")

    if official_path is None:
        st.error("Official dataset `remittance_cleaned.csv` not found. Verify `data/processed/remittance_cleaned.csv` exists.")
        st.stop()

    with st.sidebar:
        st.header("Dataset & Regime Filters")
        dataset_options = ["Official Bangladesh Bank Data (N = 120)"]
        if synthetic_path is not None:
            dataset_options.append("Synthetic Stress-Test Demo (N = 2,500)")
        dataset_mode = st.radio(
            "Dataset Source (Kept Strictly Separate)",
            options=dataset_options,
            index=0,
        )
        is_synthetic = dataset_mode.startswith("Synthetic")
        active_path = synthetic_path if (is_synthetic and synthetic_path is not None) else official_path

        df_full = load_data(str(active_path))
        all_fys = sorted(df_full["fiscal_year"].unique())

        regime = st.radio(
            "Macroeconomic Regime Lens",
            options=[
                "Full Decade (FY16–FY25)",
                "Pre-Incentive Regime (FY16–FY19)",
                "Incentive & Pandemic Era (FY20–FY22)",
                "Recent Surge & Adjustment (FY23–FY25)",
                "Custom Selection",
            ],
            index=0,
        )
        if regime == "Full Decade (FY16–FY25)":
            default_fys = all_fys
        elif regime == "Pre-Incentive Regime (FY16–FY19)":
            default_fys = all_fys[:4]
        elif regime == "Incentive & Pandemic Era (FY20–FY22)":
            default_fys = all_fys[4:7]
        elif regime == "Recent Surge & Adjustment (FY23–FY25)":
            default_fys = all_fys[7:]
        else:
            default_fys = all_fys

        selected_fys = st.multiselect(
            "Fiscal Years (July–June)",
            options=all_fys,
            default=default_fys,
            disabled=(regime != "Custom Selection"),
        )
        selected_months = st.multiselect("Calendar Months", options=CALENDAR_MONTH_ORDER, default=CALENDAR_MONTH_ORDER)

        st.subheader("Visual Overlays")
        show_ma = st.checkbox("12-Month Trailing Average", value=True)
        show_mean = st.checkbox("Selection Mean Line", value=True)
        show_milestones = st.checkbox("Policy & Pandemic Milestones", value=True)

        if not selected_fys or not selected_months:
            st.warning("Select at least one fiscal year and one calendar month to render charts.")
            st.stop()

        df_sel = df_full[
            df_full["fiscal_year"].isin(selected_fys) & df_full["month"].isin(selected_months)
        ].copy()

        st.divider()
        export_name = "bangladesh_remittances_synthetic_2500_filtered.csv" if is_synthetic else "bangladesh_remittances_official_filtered.csv"
        st.download_button(
            label="Export Filtered CSV",
            data=df_sel.to_csv(index=False).encode("utf-8"),
            file_name=export_name,
            mime="text/csv",
            width="stretch",
        )

    st.title("Bangladesh Workers' Remittance Observatory (2015–2025)")
    if is_synthetic:
        st.markdown(
            '<div class="scope-bar">'
            '<span><strong>Active Mode:</strong> Isolated Synthetic Demo (<em>N</em> = 2,500 simulated rows, Seed 202506)</span>'
            '<span><strong>Rule Separation:</strong> Strictly separated from official research findings</span>'
            '<span><strong>Unit:</strong> USD Million</span>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.info(
            "Viewing the isolated 2,500-row synthetic stress-test dataset (`data/synthetic_demo/remittance_synthetic_2500.csv`). "
            "All statistics in the IEEE/APA research report and primary notebook strictly use the verified N = 120 Bangladesh Bank dataset."
        )
    else:
        st.markdown(
            '<div class="scope-bar">'
            '<span><strong>Primary Authority:</strong> Bangladesh Bank Statistics Dept.</span>'
            '<span><strong>Window:</strong> Jul 2015 – Jun 2025 (10 Fiscal Years, <em>N</em> = 120)</span>'
            '<span><strong>Unit:</strong> USD Million Only</span>'
            '<span><strong>Method Scope:</strong> Descriptive &amp; Exploratory (Non-Causal)</span>'
            '</div>',
            unsafe_allow_html=True,
        )

    total_b = df_sel["remittance_usd_million"].sum() / 1000.0
    mean_m = df_sel["remittance_usd_million"].mean()
    med_m = df_sel["remittance_usd_million"].median()
    sd_m = df_sel["remittance_usd_million"].std(ddof=1) if len(df_sel) > 1 else None
    cv_pct = (sd_m / mean_m) * 100.0 if sd_m is not None and mean_m > 0 else None
    min_row = df_sel.loc[df_sel["remittance_usd_million"].idxmin()]
    max_row = df_sel.loc[df_sel["remittance_usd_million"].idxmax()]

    annual = compute_annual_summary(df_sel, df_full)
    seasonal = compute_seasonal_summary(df_sel)

    if len(annual) >= 2:
        first_fy_b = float(annual.iloc[0]["annual_total_usd_b"])
        last_fy_b = float(annual.iloc[-1]["annual_total_usd_b"])
        span_pct = ((last_fy_b - first_fy_b) / first_fy_b) * 100.0
        decade_delta_str = f"{annual.iloc[0]['fiscal_year']} (${first_fy_b:.2f}B) → {annual.iloc[-1]['fiscal_year']} (${last_fy_b:.2f}B, {span_pct:+.1f}%)"
    else:
        decade_delta_str = f"{annual.iloc[0]['fiscal_year']} selected"

    top_s = seasonal.loc[seasonal["seasonal_index_pct"].idxmax()]
    seasonal_top_str = f"{top_s['month_short']} ({top_s['seasonal_index_pct']:.1f}%)"

    render_kpi_strip(
        total_b=total_b,
        n_obs=len(df_sel),
        decade_delta_str=decade_delta_str,
        mean_m=mean_m,
        med_m=med_m,
        cv_pct=cv_pct,
        max_row=max_row,
        min_row=min_row,
        seasonal_top_str=seasonal_top_str,
        is_synthetic=is_synthetic,
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "Trajectory & Annual Growth",
        "Seasonality & Peak Drift",
        "Data Tables",
        "Research Scope & Clarification",
    ])

    with tab1:
        st.plotly_chart(build_monthly_trend_fig(df_sel, show_ma, show_mean, show_milestones), width="stretch")
        g_df = annual.dropna(subset=["yoy_growth_pct"])
        col_a, col_b = st.columns(2)
        col_a.plotly_chart(build_annual_tot_fig(annual), width="stretch")
        with col_b:
            if g_df.empty:
                st.info("FY2015-16 is the study baseline (FY2014-15 lies outside the study period). Include FY2016-17 or later to display Year-over-Year growth.")
            else:
                st.plotly_chart(build_annual_growth_fig(g_df), width="stretch")

    with tab2:
        col_s1, col_s2 = st.columns([1.45, 1.0])
        with col_s1:
            st.plotly_chart(build_seasonal_bar_fig(seasonal, mean_m), width="stretch")
        with col_s2:
            st.markdown("#### Intra-Year Peak Month Migration")
            st.caption("Tracks how each fiscal year's highest-inflow month shifted earlier across the decade (May–June in FY2016–19 toward March–April in FY2022–25).")
            st.dataframe(compute_peak_month_drift(df_sel), width="stretch", hide_index=True)

        st.plotly_chart(build_heatmap_fig(df_sel, all_fys), width="stretch")
        st.markdown(
            '<div class="clarify-box">'
            '<h4>Seasonal Interpretation Clarification</h4>'
            'Calendar-month indices measure recurring historical averages relative to the selection mean (Index = 100%). '
            'Elevated averages in June (112.27%), May (109.83%), and March (105.53%) align contextually with June fiscal year-end settlements '
            'and the backward shift of lunar Eid festivals across the Gregorian calendar, and should not be read as direct causal proof.'
            '</div>',
            unsafe_allow_html=True,
        )

    with tab3:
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
            st.markdown("#### Fiscal-Year Summary")
            st.dataframe(annual_disp, width="stretch", hide_index=True)
        with col_t2:
            st.markdown("#### Calendar-Month Seasonal Summary")
            st.dataframe(seasonal_disp, width="stretch", hide_index=True)

        st.markdown("#### Filtered Monthly Observations")
        if is_synthetic:
            df_disp = (
                df_sel.assign(date=df_sel["date"].dt.strftime("%Y-%m-%d"))
                .rename(columns={
                    "synthetic_id": "Row ID",
                    "date": "Simulated Date",
                    "fiscal_year": "Fiscal Year",
                    "month": "Month",
                    "remittance_usd_million": "Simulated ($M)",
                    "data_origin": "Origin Tag",
                })[["Row ID", "Simulated Date", "Fiscal Year", "Month", "Simulated ($M)", "Origin Tag"]]
                .round(2)
            )
        else:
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

    with tab4:
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            st.markdown("#### Research Questions & Analytical Scope")
            st.markdown(
                "**Central Question:** *How have monthly workers' remittance inflows in Bangladesh changed over the period "
                "July 2015 to June 2025, and what recurring seasonal patterns can be identified?*\n\n"
                "- **SQ1 (Trend & Dispersion):** Ten-year path, central tendency, and dispersion (`N = 120`).\n"
                "- **SQ2 (Annual Growth):** Fiscal-year totals and YoY swings (`FY2015–16` to `FY2024–25`).\n"
                "- **SQ3 (Seasonality):** Above- and below-mean calendar months via descriptive seasonal indices.\n"
                "- **SQ4 (Cross-Year Migration):** Peak-month shifts and monthly volatility."
            )
        with col_c2:
            st.markdown("#### Methodological Boundaries, Data Separation & APA Standard")
            st.markdown(
                "- **Strict Original vs. Synthetic Separation:** Official findings use exclusively the verified `N = 120` Bangladesh Bank records "
                "(`data/processed/remittance_cleaned.csv`). The `2,500`-row synthetic dataset (`data/synthetic_demo/remittance_synthetic_2500.csv`, seed `202506`) "
                "is isolated strictly for interactive dashboard stress-testing.\n"
                "- **FY2015–16 Departmental Transition:** Compilation shifted from FEPD to the Statistics Department in mid-2016; summed Annexure-II "
                "months (`USD 14,806.83M`) and Annexure-I's revised annual figure (`USD 14,931.18M`, `0.83%` gap) are both preserved transparently.\n"
                "- **Cross-Source Verification & APA 7th Citation:** `100%` match with Bangladesh Bank's June 2025 report and `35/36` exact match with "
                "*Monthly Economic Trends* Table XVIII (`Mar 2020`: `1,276.29M` vs. `1,276.26M`). All citations in the report follow APA 7th Edition."
            )


if __name__ == "__main__":
    main()
