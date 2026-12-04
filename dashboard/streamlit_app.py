"""Bangladesh Workers' Remittance Observatory (2015-2025) — Mobile-First Plotly & Streamlit UI."""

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
    initial_sidebar_state="collapsed",
)

FISCAL_MONTH_ORDER = [
    "July", "August", "September", "October", "November", "December",
    "January", "February", "March", "April", "May", "June",
]
FISCAL_SHORT_ORDER = [m[:3] for m in FISCAL_MONTH_ORDER]
CALENDAR_MONTH_ORDER = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

# Semantic color tokens (WCAG AA >= 4.5:1 contrast with #FFFFFF)
NAVY = "#1B4965"
DEEP_TEAL = "#17735C"
TEAL = "#1D786D"
CORAL = "#B33B22"
AMBER = "#B45309"
INDIGO = "#3B5B92"
STEEL = "#4A6B8A"
SLATE = "#475569"
INK = "#0F172A"
GRID = "#E2E8F0"

REGIME_COLORS = {
    "Pre-Incentive (FY16–FY19)": STEEL,
    "Incentive & Pandemic (FY20–FY22)": TEAL,
    "Recent Surge (FY23–FY25)": NAVY,
}

REGIME_BANDS = [
    ("2015-07-01", "2019-06-30", "Pre-Incentive", "rgba(74, 107, 138, 0.09)", STEEL),
    ("2019-07-01", "2022-06-30", "Incentive & COVID", "rgba(23, 115, 92, 0.09)", DEEP_TEAL),
    ("2022-07-01", "2025-06-30", "Recent Surge", "rgba(180, 83, 9, 0.09)", AMBER),
]

POLICY_MILESTONES = [
    ("2019-07-01", "Jul '19: 2% Incentive", NAVY),
    ("2020-07-01", "Jul '20: COVID Peak", DEEP_TEAL),
    ("2022-01-01", "Jan '22: 2.5% Rate", AMBER),
]

DEFAULT_BENCHMARK_FYS = ["FY2016-17", "FY2020-21", "FY2021-22", "FY2024-25"]

CUSTOM_CSS = """
<style>
  ::selection { background: #DBEAFE; color: #0F172A; }
  :focus-visible { outline: 2px solid #1B4965 !important; outline-offset: 2px !important; }
  header[data-testid="stHeader"] {
    background-color: #FFFFFF !important;
    border-bottom: 1px solid #F1F5F9;
  }
  .block-container {
    padding-top: 3.75rem !important;
    padding-bottom: 2.25rem;
    padding-left: 1.35rem;
    padding-right: 1.35rem;
    max-width: 1280px;
  }
  h1 {
    font-size: clamp(1.24rem, 3.1vw, 1.78rem) !important;
    font-weight: 700 !important;
    letter-spacing: -0.025em !important;
    line-height: 1.2 !important;
    color: #0F172A !important;
    margin-top: 0 !important;
    margin-bottom: 0.5rem !important;
    overflow-wrap: anywhere;
  }
  .scope-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 0.35rem 1.1rem;
    padding: 0.55rem 0.85rem;
    margin-top: 0.35rem;
    margin-bottom: 0.85rem;
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    font-size: 0.82rem;
    color: #334155;
    line-height: 1.45;
  }
  .scope-bar strong { color: #0F172A; font-weight: 600; }
  .kpi-strip {
    display: grid;
    grid-template-columns: 1.35fr 1fr 1fr 1fr;
    gap: 0.65rem;
    margin-top: 0.25rem;
    margin-bottom: 1rem;
  }
  .kpi-anchor {
    background-color: #1B4965;
    color: #FFFFFF;
    border-radius: 8px;
    padding: 0.9rem 1.05rem;
    font-variant-numeric: tabular-nums;
  }
  .kpi-anchor-label {
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.03em;
    text-transform: uppercase;
    color: #DBEAFE;
    margin-bottom: 0.2rem;
  }
  .kpi-anchor-value {
    font-size: 1.75rem;
    font-weight: 700;
    line-height: 1.15;
    color: #FFFFFF;
    margin-bottom: 0.24rem;
  }
  .kpi-anchor-sub { font-size: 0.78rem; color: #E2E8F0; }
  .kpi-tile {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 0.85rem 0.95rem;
    font-variant-numeric: tabular-nums;
  }
  .kpi-tile-label {
    font-size: 0.75rem;
    font-weight: 600;
    color: #475569;
    margin-bottom: 0.2rem;
  }
  .kpi-tile-value {
    font-size: 1.34rem;
    font-weight: 700;
    line-height: 1.2;
    color: #0F172A;
    margin-bottom: 0.22rem;
  }
  .kpi-tile-sub { font-size: 0.77rem; color: #475569; }
  .clarify-box {
    background-color: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 0.85rem 1rem;
    font-size: 0.85rem;
    line-height: 1.55;
    color: #1E293B;
    max-width: 74ch;
    margin-top: 0.6rem;
  }
  .clarify-box h4 {
    margin: 0 0 0.35rem 0;
    font-size: 0.92rem;
    font-weight: 700;
    color: #0F172A;
  }
  .stTabs [data-baseweb="tab-list"] {
    gap: 0.35rem;
    overflow-x: auto;
    overflow-y: hidden;
    scroll-snap-type: x proximity;
    scrollbar-width: thin;
    border-bottom: 1px solid #E2E8F0;
    margin-bottom: 0.85rem;
    padding-bottom: 4px;
  }
  .stTabs [data-baseweb="tab"] {
    min-height: 44px !important;
    font-weight: 600;
    font-size: 0.88rem;
    padding: 0.5rem 0.85rem;
    color: #475569;
    white-space: nowrap;
    flex-shrink: 0;
    scroll-snap-align: start;
  }
  .stTabs [aria-selected="true"] { color: #1B4965 !important; }

  /* Touch-friendly >= 44px interactive controls with zero BaseWeb overlap */
  div[data-testid="stSegmentedControl"] [data-baseweb="button-group"],
  div[data-testid="stPills"] [data-baseweb="button-group"],
  div[data-testid="stSegmentedControl"] > div,
  div[data-testid="stPills"] > div {
    display: flex !important;
    flex-wrap: wrap !important;
    gap: 0.45rem !important;
    row-gap: 0.45rem !important;
    column-gap: 0.45rem !important;
    border: none !important;
    background: transparent !important;
    max-width: 100% !important;
  }
  div[data-testid="stButton"] button,
  div[data-testid="stDownloadButton"] button,
  div[data-testid="stSegmentedControl"] button,
  div[data-testid="stPills"] button {
    min-height: 44px !important;
    height: auto !important;
    padding: 0.45rem 0.85rem !important;
    margin: 0 !important;
    font-size: 0.84rem !important;
    line-height: 1.25 !important;
    border-radius: 8px !important;
    white-space: normal !important;
    flex: 0 1 auto !important;
  }
  div[data-testid="stExpander"] summary,
  div[data-testid="stRadio"] [role="radiogroup"] label,
  div[data-testid="stCheckbox"] label {
    min-height: 44px !important;
    display: flex !important;
    align-items: center !important;
  }
  div[data-baseweb="select"] > div {
    max-height: none !important;
    overflow: visible !important;
    padding: 4px 8px !important;
    min-height: 44px !important;
  }
  span[data-baseweb="tag"] {
    margin: 3px 4px 3px 0 !important;
    padding: 4px 8px !important;
    font-size: 0.82rem !important;
    height: auto !important;
  }
  section[data-testid="stSidebar"] .block-container,
  section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    padding-bottom: 2.5rem !important;
  }
  section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.65rem;
  }
  div[data-testid="stDataFrame"] { font-variant-numeric: tabular-nums; }

  /* Keep Plotly responsive and separate desktop horizontal hover bar vs mobile vertical 3-button rail */
  div[data-testid="stPlotlyChart"],
  div[data-testid="stPlotlyChart"] .js-plotly-plot,
  div[data-testid="stPlotlyChart"] .plot-container,
  div[data-testid="stPlotlyChart"] .svg-container {
    width: 100% !important;
    max-width: 100% !important;
    touch-action: pan-y pinch-zoom !important;
  }
  div[class*="st-key-desk_"] div[data-testid="stPlotlyChart"] .modebar-container {
    top: 2px !important;
    right: 4px !important;
    left: auto !important;
    width: auto !important;
  }
  div[class*="st-key-desk_"] div[data-testid="stPlotlyChart"] .modebar {
    display: inline-flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
    gap: 2px !important;
    background: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 8px !important;
    padding: 2px 4px !important;
  }
  div[class*="st-key-desk_"] div[data-testid="stPlotlyChart"] .modebar-group {
    display: inline-flex !important;
    flex-direction: row !important;
    align-items: center !important;
    gap: 2px !important;
    padding-left: 2px !important;
    float: none !important;
  }
  div[class*="st-key-desk_"] div[data-testid="stPlotlyChart"] .modebar-btn {
    min-width: 28px !important;
    min-height: 28px !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    border-radius: 6px !important;
  }
  div[class*="st-key-mob_"] div[data-testid="stPlotlyChart"] svg,
  div[class*="st-key-mob_"] div[data-testid="stPlotlyChart"] .draglayer,
  div[class*="st-key-mob_"] div[data-testid="stPlotlyChart"] .nsewdrag {
    touch-action: pan-y pinch-zoom !important;
  }
  div[class*="st-key-mob_"] div[data-testid="stPlotlyChart"] .modebar-container {
    top: 46px !important;
    right: 2px !important;
    left: auto !important;
    width: 46px !important;
  }
  div[class*="st-key-mob_"] div[data-testid="stPlotlyChart"] .modebar,
  div[class*="st-key-mob_"] div[data-testid="stPlotlyChart"] .modebar.vertical {
    display: flex !important;
    flex-direction: column !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
    gap: 4px !important;
    width: 46px !important;
    padding: 4px 3px !important;
    background: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 8px !important;
    box-shadow: none !important;
  }
  div[class*="st-key-mob_"] div[data-testid="stPlotlyChart"] .modebar-group {
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    gap: 4px !important;
    padding: 0 !important;
    margin: 0 !important;
    width: 100% !important;
    float: none !important;
    background: transparent !important;
  }
  div[class*="st-key-mob_"] div[data-testid="stPlotlyChart"] .modebar-btn {
    width: 40px !important;
    min-width: 40px !important;
    height: 40px !important;
    min-height: 40px !important;
    padding: 0 !important;
    margin: 0 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    border-radius: 6px !important;
    touch-action: manipulation !important;
    -webkit-tap-highlight-color: transparent;
  }

  /* Automatic Desktop vs Mobile container switching (zero manual toggle) */
  div[class*="st-key-mob_"] {
    display: none !important;
  }

  /* Tablet and mobile breakpoint (<= 768px): auto-activate mobile charts, stack columns, touch targets */
  @media (max-width: 768px) {
    .block-container {
      padding-top: 3.65rem !important;
      padding-left: 0.85rem !important;
      padding-right: 0.85rem !important;
      padding-bottom: 1.75rem !important;
    }
    div[class*="st-key-desk_"] {
      display: none !important;
    }
    div[class*="st-key-mob_"] {
      display: block !important;
    }
    [data-testid="stHorizontalBlock"] {
      flex-wrap: wrap !important;
      gap: 0.65rem !important;
    }
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
      min-width: 100% !important;
      flex: 1 1 100% !important;
    }
    button,
    [role="tab"],
    summary,
    label {
      touch-action: manipulation !important;
      -webkit-tap-highlight-color: transparent;
    }
    .kpi-strip { grid-template-columns: 1fr 1fr; }
  }

  /* Small phone breakpoint (<= 560px) */
  @media (max-width: 560px) {
    .block-container {
      padding-top: 3.55rem !important;
      padding-left: 0.65rem !important;
      padding-right: 0.65rem !important;
      padding-bottom: 1.5rem !important;
    }
    .scope-bar {
      flex-direction: column;
      gap: 0.25rem;
      font-size: 0.78rem;
      padding: 0.55rem 0.75rem;
    }
    .kpi-strip { grid-template-columns: 1fr; gap: 0.5rem; }
    .kpi-anchor { padding: 0.85rem 0.95rem; }
    .kpi-anchor-value { font-size: 1.52rem; }
    .kpi-tile { padding: 0.8rem 0.9rem; }
    .kpi-tile-value { font-size: 1.24rem; }
    .stTabs [data-baseweb="tab"] { font-size: 0.84rem; padding: 0.45rem 0.68rem; }
    input, select, textarea { font-size: 16px !important; }
  }
</style>
"""


def assign_macro_regime(fy: str) -> str:
    """Map fiscal year to its documented macroeconomic phase."""
    start_yr = int(fy[2:6])
    if start_yr <= 2018:
        return "Pre-Incentive (FY16–FY19)"
    if start_yr <= 2021:
        return "Incentive & Pandemic (FY20–FY22)"
    return "Recent Surge (FY23–FY25)"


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
    """Load, sort, and annotate a remittance dataset with regime labels."""
    df = pd.read_csv(csv_path, parse_dates=["date"])
    df = df.sort_values("date").reset_index(drop=True)
    df["regime"] = df["fiscal_year"].apply(assign_macro_regime)
    return df


def apply_chart_theme(
    fig: go.Figure,
    title: str,
    x_title: str,
    y_title: str,
    mobile_mode: bool = False,
    height: int = 385,
) -> go.Figure:
    """Apply responsive layout with Pan default and dedicated mobile right-rail margin."""
    t_size = 13.5 if mobile_mode else 15
    a_size = 10.5 if mobile_mode else 12
    tick_size = 10 if mobile_mode else 11
    margins = dict(l=10, r=56, t=54, b=50) if mobile_mode else dict(l=36, r=16, t=78, b=48)
    title_pad_t = 12 if mobile_mode else 30
    h_eff = max(350, int(height * 0.96)) if mobile_mode else height

    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=t_size, color=INK, family="Inter, Segoe UI, Arial, sans-serif"),
            x=0.0,
            xanchor="left",
            y=1.0,
            yref="container",
            yanchor="top",
            pad=dict(t=title_pad_t, b=6),
        ),
        xaxis=dict(title=dict(text=x_title, font=dict(size=a_size, color=SLATE), standoff=6), showgrid=False, linecolor=GRID, tickfont=dict(color=SLATE, size=tick_size), automargin=True),
        yaxis=dict(title=dict(text=y_title, font=dict(size=a_size, color=SLATE), standoff=6), gridcolor=GRID, gridwidth=1, zeroline=False, tickfont=dict(color=SLATE, size=tick_size), automargin=True),
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        height=h_eff,
        margin=margins,
        dragmode="pan",
        modebar=dict(orientation="v" if mobile_mode else "h", bgcolor="#FFFFFF"),
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor="#CBD5E1", font=dict(color=INK, size=12)),
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", color=INK),
        uniformtext=dict(minsize=8, mode="show"),
    )
    return fig


def get_plotly_config(mobile_mode: bool = False) -> dict:
    """Configure mobile vertical rail (Reset, Capture, Fullscreen only) vs desktop hover bar."""
    if mobile_mode:
        return {
            "displayModeBar": True,
            "modeBarButtonsToRemove": [
                "zoom2d",
                "pan2d",
                "select2d",
                "lasso2d",
                "zoomIn2d",
                "zoomOut2d",
                "autoScale2d",
                "hoverClosestCartesian",
                "hoverCompareCartesian",
                "toggleSpikelines",
            ],
            "displaylogo": False,
            "responsive": True,
            "scrollZoom": False,
        }
    return {
        "displayModeBar": "hover",
        "modeBarButtonsToRemove": ["select2d", "lasso2d", "zoomIn2d", "zoomOut2d"],
        "displaylogo": False,
        "responsive": True,
        "scrollZoom": False,
    }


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
    annual["regime"] = annual["fiscal_year"].apply(assign_macro_regime)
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
            "Peak": pk["month_short"],
            "Date": pk["date"].strftime("%b %Y"),
            "Peak ($M)": round(float(pk["remittance_usd_million"]), 2),
        })
    return pd.DataFrame(rows)


def _bar_text_positions(values: pd.Series, labels: list[str], threshold_frac: float = 0.32) -> tuple[list[str], list[str], list[str]]:
    """Place labels cleanly inside wide horizontal bars (white ink) or outside short bars (dark ink)."""
    max_val = float(values.max()) if not values.empty else 0.0
    pos_list, col_list, out_labels = [], [], []
    for v, lbl in zip(values, labels):
        if max_val > 0 and float(v) >= max_val * threshold_frac:
            pos_list.append("inside")
            col_list.append("#FFFFFF")
            out_labels.append(f"{lbl} ")
        else:
            pos_list.append("outside")
            col_list.append(INK)
            out_labels.append(f" {lbl}")
    return pos_list, col_list, out_labels


def build_monthly_trend_fig(
    df_sel: pd.DataFrame,
    show_ma: bool,
    show_mean: bool,
    show_milestones: bool,
    mobile_mode: bool,
) -> go.Figure:
    """Build mobile-clean monthly time series without overlapping SVG buttons or text."""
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
        trace_name = "Simulated Monthly Mean"
    else:
        df_plot = df_sel
        trace_name = "Monthly Inflows"

    fig = go.Figure()
    min_d, max_d = df_plot["date"].min(), df_plot["date"].max()

    if show_milestones:
        for b_start, b_end, b_lbl, fill_rgba, txt_col in REGIME_BANDS:
            s_dt = max(min_d, pd.Timestamp(b_start))
            e_dt = min(max_d, pd.Timestamp(b_end))
            if s_dt < e_dt:
                fig.add_vrect(
                    x0=s_dt,
                    x1=e_dt,
                    fillcolor=fill_rgba,
                    line_width=0,
                    layer="below",
                    annotation_text=None if mobile_mode else b_lbl,
                    annotation_position="top left",
                    annotation_font=dict(size=10, color=txt_col),
                )
        ms_x, ms_y, ms_txt, ms_col = [], [], [], []
        for dt_str, label, col in POLICY_MILESTONES:
            row_match = df_plot[df_plot["date"] == pd.Timestamp(dt_str)]
            if not row_match.empty:
                fig.add_vline(x=pd.Timestamp(dt_str), line_dash="dot", line_width=1.1, line_color=col, opacity=0.65)
                ms_x.append(row_match.iloc[0]["date"])
                ms_y.append(float(row_match.iloc[0]["remittance_usd_million"]))
                ms_txt.append(label)
                ms_col.append(col)
        if ms_x:
            fig.add_trace(go.Scatter(
                x=ms_x,
                y=ms_y,
                mode="markers",
                name="Policy Milestones",
                marker=dict(size=10 if mobile_mode else 9, color=ms_col, line=dict(width=1.5, color="#FFFFFF")),
                text=ms_txt,
                hovertemplate="<b>%{text}</b><br>%{x|%b %Y}: <b>$%{y:,.2f}M</b><extra></extra>",
            ))

    fig.add_trace(go.Scatter(
        x=df_plot["date"],
        y=df_plot["remittance_usd_million"],
        mode="lines+markers",
        name=trace_name,
        line=dict(color=NAVY, width=2.2),
        marker=dict(size=4.0 if mobile_mode else 4.5, color=NAVY),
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
            name="12-Mo Avg",
            line=dict(color=AMBER, width=2.2, dash="dash"),
            hovertemplate="12-Mo Avg (%{x|%b %Y}): <b>$%{y:,.2f}M</b><extra></extra>",
        ))
    if show_mean:
        m_val = float(df_sel["remittance_usd_million"].mean())
        fig.add_hline(
            y=m_val, line_dash="dot", line_color=SLATE,
            annotation_text=f"Mean: ${m_val:,.0f}M",
            annotation_position="bottom right",
            annotation_font=dict(size=10, color=SLATE),
        )

    apply_chart_theme(fig, "Monthly Remittance Trajectory", "", "USD Million", mobile_mode=mobile_mode, height=425 if not mobile_mode else 390)
    fig.update_yaxes(tickprefix="$", ticksuffix="M", tickformat=",")
    fig.update_layout(
        hovermode="closest" if mobile_mode else "x unified",
        legend=dict(orientation="h", yanchor="top", y=-0.16, xanchor="center", x=0.5),
        margin=dict(b=72),
    )
    return fig


def build_annual_tot_fig(annual: pd.DataFrame, mobile_mode: bool) -> go.Figure:
    """Build vertical (desktop) or horizontal (mobile) color-encoded fiscal-year bar chart."""
    max_fy = annual.loc[annual["annual_total_usd_b"].idxmax(), "fiscal_year"]
    min_fy = annual.loc[annual["annual_total_usd_b"].idxmin(), "fiscal_year"]
    colors = [DEEP_TEAL if fy == max_fy else (CORAL if fy == min_fy else REGIME_COLORS[assign_macro_regime(fy)]) for fy in annual["fiscal_year"]]
    labels = [fy.replace("FY", "") for fy in annual["fiscal_year"]]
    avg_b = float(annual["annual_total_usd_b"].mean())
    max_b = max(1.0, float(annual["annual_total_usd_b"].max()))

    if mobile_mode:
        raw_txt = [f"${v:.2f}B" for v in annual["annual_total_usd_b"]]
        pos_list, col_list, disp_txt = _bar_text_positions(annual["annual_total_usd_b"], raw_txt)
        fig = go.Figure(go.Bar(
            y=labels,
            x=annual["annual_total_usd_b"],
            orientation="h",
            marker_color=colors,
            text=disp_txt,
            textposition=pos_list,
            insidetextanchor="end",
            textfont=dict(size=10.5, color=col_list, family="Inter, Segoe UI, Arial, sans-serif"),
            customdata=annual["regime"],
            hovertemplate="<b>FY%{y}</b> (%{customdata})<br>Total: <b>$%{x:.2f}B</b><extra></extra>",
        ))
        fig.add_vline(x=avg_b, line_dash="dot", line_color=SLATE, line_width=1.5)
        fig.add_annotation(
            x=avg_b, y=1.02, xref="x", yref="paper",
            text=f"Avg: ${avg_b:.1f}B", showarrow=False,
            xanchor="center", yanchor="bottom",
            font=dict(size=10, color=SLATE), bgcolor="#FFFFFF",
        )
        apply_chart_theme(fig, "Annual Remittance Totals ($B)", "USD Billion", "", mobile_mode=True, height=400)
        fig.update_layout(margin=dict(t=76, b=50, r=56))
        fig.update_xaxes(tickprefix="$", ticksuffix="B", range=[0, max_b * 1.12])
        fig.update_yaxes(autorange="reversed")
    else:
        fig = go.Figure(go.Bar(
            x=labels,
            y=annual["annual_total_usd_b"],
            marker_color=colors,
            text=[f"${v:.2f}B" for v in annual["annual_total_usd_b"]],
            textposition="outside",
            textfont=dict(size=10, color=INK),
            customdata=annual["regime"],
            hovertemplate="<b>FY%{x}</b> (%{customdata})<br>Total: <b>$%{y:.2f}B</b><extra></extra>",
        ))
        fig.add_hline(y=avg_b, line_dash="dot", line_color=SLATE, annotation_text=f"Avg: ${avg_b:.2f}B", annotation_position="top left", annotation_font=dict(size=10, color=SLATE))
        apply_chart_theme(fig, "Annual Remittance Totals ($B)", "Fiscal Year", "Total ($B)", mobile_mode=False, height=395)
        fig.update_xaxes(tickangle=-35)
        fig.update_yaxes(tickprefix="$", ticksuffix="B", range=[0, max_b * 1.20])
    return fig


def build_annual_growth_fig(g_df: pd.DataFrame, mobile_mode: bool) -> go.Figure:
    """Build diverging YoY growth bar chart (horizontal on mobile to stop tick overlaps)."""
    g_colors = [DEEP_TEAL if v >= 0 else CORAL for v in g_df["yoy_growth_pct"]]
    labels = [fy.replace("FY", "") for fy in g_df["fiscal_year"]]
    y_min = min(-24.0, float(g_df["yoy_growth_pct"].min()) * 1.45)
    y_max = max(44.0, float(g_df["yoy_growth_pct"].max()) * 1.34)

    if mobile_mode:
        fig = go.Figure(go.Bar(
            y=labels,
            x=g_df["yoy_growth_pct"],
            orientation="h",
            marker_color=g_colors,
            text=[f"{v:+.1f}%" for v in g_df["yoy_growth_pct"]],
            textposition="outside",
            textfont=dict(size=10, color=INK),
            cliponaxis=False,
            hovertemplate="<b>FY%{y}</b><br>YoY: <b>%{x:+.2f}%</b><extra></extra>",
        ))
        fig.add_vline(x=0, line_color=INK, line_width=1.2)
        apply_chart_theme(fig, "Annual YoY Growth (%)", "YoY (%)", "", mobile_mode=True, height=390)
        fig.update_xaxes(ticksuffix="%", range=[y_min, y_max])
        fig.update_yaxes(autorange="reversed")
    else:
        fig = go.Figure(go.Bar(
            x=labels,
            y=g_df["yoy_growth_pct"],
            marker_color=g_colors,
            text=[f"{v:+.1f}%" for v in g_df["yoy_growth_pct"]],
            textposition="outside",
            textfont=dict(size=10, color=INK),
            hovertemplate="<b>FY%{x}</b><br>YoY Growth: <b>%{y:+.2f}%</b><extra></extra>",
        ))
        fig.add_hline(y=0, line_color=INK, line_width=1.2)
        apply_chart_theme(fig, "Annual YoY Growth (%)", "Fiscal Year", "YoY (%)", mobile_mode=False, height=395)
        fig.update_xaxes(tickangle=-35)
        fig.update_yaxes(ticksuffix="%", range=[y_min, y_max])
    return fig


def build_seasonal_bar_fig(seasonal: pd.DataFrame, overall_mean: float, mobile_mode: bool) -> go.Figure:
    """Build tiered color-encoded calendar-month seasonal index chart (inside labels on mobile)."""
    colors = [
        DEEP_TEAL if idx >= 105.0 else (NAVY if idx >= 100.0 else STEEL)
        for idx in seasonal["seasonal_index_pct"]
    ]
    custom_arr = np.stack([seasonal["seasonal_index_pct"], seasonal["cv_pct"].fillna(0.0)], axis=-1)
    max_m = max(1.0, float(seasonal["mean_usd_m"].max()))

    if mobile_mode:
        raw_txt = [f"{idx:.1f}%" for idx in seasonal["seasonal_index_pct"]]
        pos_list, col_list, disp_txt = _bar_text_positions(seasonal["mean_usd_m"], raw_txt)
        fig = go.Figure(go.Bar(
            y=seasonal["month_short"],
            x=seasonal["mean_usd_m"],
            orientation="h",
            marker_color=colors,
            text=disp_txt,
            textposition=pos_list,
            insidetextanchor="end",
            textfont=dict(size=10.5, color=col_list, family="Inter, Segoe UI, Arial, sans-serif"),
            customdata=custom_arr,
            hovertemplate="<b>%{y}</b><br>Mean: <b>$%{x:,.2f}M</b><br>Index: <b>%{customdata[0]:.2f}%</b> | CV: %{customdata[1]:.2f}%<extra></extra>",
        ))
        fig.add_vline(x=overall_mean, line_dash="dash", line_color=CORAL, line_width=1.6)
        fig.add_annotation(
            x=overall_mean, y=1.02, xref="x", yref="paper",
            text=f"Mean: ${overall_mean:,.0f}M", showarrow=False,
            xanchor="center", yanchor="bottom",
            font=dict(size=10, color=CORAL), bgcolor="#FFFFFF",
        )
        apply_chart_theme(fig, "Calendar-Month Mean & Index", "Mean Inflow ($M)", "", mobile_mode=True, height=430)
        fig.update_layout(margin=dict(t=78, b=50, r=56))
        fig.update_xaxes(tickprefix="$", ticksuffix="M", tickformat=",", range=[0, max_m * 1.12])
        fig.update_yaxes(autorange="reversed")
    else:
        fig = go.Figure(go.Bar(
            x=seasonal["month_short"],
            y=seasonal["mean_usd_m"],
            marker_color=colors,
            text=[f"{idx:.1f}%" for idx in seasonal["seasonal_index_pct"]],
            textposition="outside",
            textfont=dict(size=10, color=INK),
            customdata=custom_arr,
            hovertemplate="<b>%{x}</b><br>Mean: <b>$%{y:,.2f}M</b><br>Index: <b>%{customdata[0]:.2f}%</b> | CV: %{customdata[1]:.2f}%<extra></extra>",
        ))
        fig.add_hline(y=overall_mean, line_dash="dash", line_color=CORAL, annotation_text=f"Mean: ${overall_mean:,.0f}M (100%)", annotation_position="top left", annotation_font=dict(size=10.5, color=CORAL))
        apply_chart_theme(fig, "Calendar-Month Mean & Seasonal Index", "Calendar Month", "Mean ($M)", mobile_mode=False, height=410)
        fig.update_yaxes(tickprefix="$", ticksuffix="M", tickformat=",", range=[0, max_m * 1.24])
    return fig


def build_heatmap_fig(df_sel: pd.DataFrame, fy_order: list[str], mobile_mode: bool) -> go.Figure:
    """Build Fiscal-Year x Fiscal-Month heatmap with non-overlapping bottom colorbar title."""
    piv = df_sel.pivot_table(index="fiscal_year", columns="month", values="remittance_usd_million", aggfunc="mean")
    rows_present = [fy for fy in fy_order if fy in piv.index]
    cols_present = [m for m in FISCAL_MONTH_ORDER if m in piv.columns]
    piv = piv.loc[rows_present, cols_present]
    piv.index = [fy.replace("FY", "") for fy in piv.index]
    piv.columns = [c[:3] for c in cols_present]

    colorscale = ["#F0F9FF", "#7DD3FC", "#1D786D", "#1B4965", "#0F2942"]
    if mobile_mode:
        piv_t = piv.T
        text_vals = (piv_t / 1000.0).round(1).astype(str).values
        fig = px.imshow(
            piv_t,
            color_continuous_scale=colorscale,
            aspect="auto",
            labels=dict(x="Fiscal Year", y="Month", color="USD M"),
        )
        fig.update_traces(
            text=text_vals,
            texttemplate="%{text}",
            textfont=dict(size=8.5),
            hovertemplate="<b>FY%{x} — %{y}</b><br>Inflow: <b>$%{z:,.2f}M</b><extra></extra>",
        )
        apply_chart_theme(fig, "Fiscal-Month Heatmap ($B cells / $M hover)", "Fiscal Year", "", mobile_mode=True, height=485)
        fig.update_xaxes(tickangle=-40, title_standoff=8)
        fig.update_coloraxes(
            colorbar=dict(
                orientation="h", yanchor="top", y=-0.34, xanchor="center", x=0.5,
                thickness=11, len=0.90,
                title=dict(text="USD Million", side="bottom", font=dict(size=10.5, color=SLATE)),
            )
        )
        fig.update_layout(margin=dict(l=8, r=56, t=58, b=138))
    else:
        fig = px.imshow(
            piv,
            text_auto=".0f",
            color_continuous_scale=colorscale,
            aspect="auto",
            labels=dict(x="Fiscal Month (Jul–Jun)", y="Fiscal Year", color="USD M"),
        )
        fig.update_traces(
            textfont=dict(size=10.5),
            hovertemplate="<b>FY%{y} — %{x}</b><br>Inflow: <b>$%{z:,.2f}M</b><extra></extra>",
        )
        apply_chart_theme(fig, "Cross-Year Fiscal-Month Heatmap ($M)", "Fiscal Month (Jul–Jun)", "Fiscal Year", mobile_mode=False, height=455)
        fig.update_coloraxes(
            colorbar=dict(
                orientation="h", yanchor="top", y=-0.26, xanchor="center", x=0.5,
                thickness=11, len=0.88,
                title=dict(text="USD Million", side="bottom", font=dict(size=11, color=SLATE)),
            )
        )
        fig.update_layout(margin=dict(b=120))
    return fig


def build_regime_boxplot_fig(df_sel: pd.DataFrame, group_by_col: str, show_points: bool, mobile_mode: bool) -> go.Figure:
    """Build dispersion & outlier boxplot colored by macroeconomic regime."""
    fig = px.box(
        df_sel,
        x=group_by_col,
        y="remittance_usd_million",
        color="regime",
        color_discrete_map=REGIME_COLORS,
        points="all" if show_points else "outliers",
        hover_data={"date": "|%b %Y", "remittance_usd_million": ":,.2f"},
    )
    fig.update_traces(marker=dict(size=4.0, opacity=0.72))
    x_lbl = "Macroeconomic Regime" if group_by_col == "regime" else "Fiscal Year"
    apply_chart_theme(fig, f"Dispersion & Outliers by {x_lbl}", "", "Inflow ($M)", mobile_mode=mobile_mode, height=415)
    fig.update_yaxes(tickprefix="$", ticksuffix="M", tickformat=",")
    if group_by_col == "fiscal_year":
        fig.update_xaxes(tickangle=-40 if mobile_mode else -35)
    elif mobile_mode:
        fig.update_xaxes(tickangle=-18)
    fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.24, xanchor="center", x=0.5, title_text=""), margin=dict(b=92))
    return fig


def build_multiyear_lines_fig(df_sel: pd.DataFrame, compare_fys: list[str], mobile_mode: bool) -> go.Figure:
    """Compare selected fiscal years along the July-June fiscal cycle cleanly."""
    sub = df_sel[df_sel["fiscal_year"].isin(compare_fys)]
    if sub.empty:
        sub = df_sel
    agg = (
        sub.groupby(["fiscal_year", "fiscal_month_order", "month_short"], as_index=False)["remittance_usd_million"]
        .mean()
        .sort_values(["fiscal_year", "fiscal_month_order"])
    )
    fig = px.line(
        agg,
        x="month_short",
        y="remittance_usd_million",
        color="fiscal_year",
        markers=True,
        color_discrete_sequence=[CORAL, TEAL, AMBER, NAVY, INDIGO, STEEL],
        category_orders={"month_short": FISCAL_SHORT_ORDER},
    )
    fig.update_traces(line=dict(width=2.2), marker=dict(size=4.5))
    apply_chart_theme(fig, "Intra-Year Path Comparison (Jul → Jun)", "Fiscal Month", "Inflow ($M)", mobile_mode=mobile_mode, height=415)
    fig.update_yaxes(tickprefix="$", ticksuffix="M", tickformat=",")
    fig.update_layout(
        hovermode="closest" if mobile_mode else "x unified",
        legend=dict(orientation="h", yanchor="top", y=-0.22, xanchor="center", x=0.5, title_text=""),
        margin=dict(b=92),
    )
    return fig


def build_mom_histogram_figs(df_sel: pd.DataFrame, mobile_mode: bool) -> tuple[go.Figure, go.Figure]:
    """Build MoM momentum diverging bar chart and regime-stacked histogram."""
    if df_sel["date"].duplicated().any():
        df_m = df_sel.groupby("date", as_index=False)["remittance_usd_million"].mean().sort_values("date")
        df_m["mom_growth_pct"] = df_m["remittance_usd_million"].pct_change(1) * 100.0
    else:
        df_m = df_sel.dropna(subset=["mom_growth_pct"]).copy()

    df_m = df_m.dropna(subset=["mom_growth_pct"])
    bar_cols = [DEEP_TEAL if v >= 0 else CORAL for v in df_m["mom_growth_pct"]]
    fig_mom = go.Figure(go.Bar(
        x=df_m["date"],
        y=df_m["mom_growth_pct"],
        marker_color=bar_cols,
        hovertemplate="<b>%{x|%b %Y}</b><br>MoM Change: <b>%{y:+.2f}%</b><extra></extra>",
    ))
    fig_mom.add_hline(y=0, line_color=INK, line_width=1.1)
    apply_chart_theme(fig_mom, "Month-over-Month Swings (%)", "", "MoM (%)", mobile_mode=mobile_mode, height=380)
    fig_mom.update_yaxes(ticksuffix="%")

    mean_v = float(df_sel["remittance_usd_million"].mean())
    med_v = float(df_sel["remittance_usd_million"].median())
    fig_hist = px.histogram(
        df_sel,
        x="remittance_usd_million",
        color="regime",
        nbins=16,
        color_discrete_map=REGIME_COLORS,
        barmode="stack",
    )
    fig_hist.add_vline(x=mean_v, line_dash="dash", line_color=CORAL, line_width=1.6)
    fig_hist.add_vline(x=med_v, line_dash="dot", line_color=INK, line_width=1.6)
    fig_hist.add_annotation(
        x=mean_v, y=1.02, xref="x", yref="paper", text=f"Mean ${mean_v:,.0f}M",
        showarrow=False, xanchor="left", yanchor="bottom", font=dict(size=9.5, color=CORAL), bgcolor="#FFFFFF",
    )
    fig_hist.add_annotation(
        x=med_v, y=0.96, xref="x", yref="paper", text=f"Med ${med_v:,.0f}M",
        showarrow=False, xanchor="right", yanchor="top", font=dict(size=9.5, color=INK), bgcolor="#FFFFFF",
    )
    apply_chart_theme(fig_hist, "Inflow Distribution by Regime", "Inflow ($M)", "Months", mobile_mode=mobile_mode, height=385)
    fig_hist.update_xaxes(tickprefix="$", ticksuffix="M", tickformat=",")
    fig_hist.update_layout(
        legend=dict(orientation="h", yanchor="top", y=-0.24, xanchor="center", x=0.5, title_text=""),
        margin=dict(t=76 if mobile_mode else 88, b=88),
    )
    return fig_mom, fig_hist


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
    """Render responsive focal KPI band."""
    cv_txt = f"Med ${med_m:,.0f}M · CV {cv_pct:.1f}%" if cv_pct is not None else f"Med ${med_m:,.0f}M"
    spread_ratio = max_row["remittance_usd_million"] / min_row["remittance_usd_million"]
    anchor_lbl = "Simulated Volume (Synthetic Demo)" if is_synthetic else "Cumulative Formal Volume"
    obs_lbl = "simulated rows" if is_synthetic else "verified months"
    html_block = f"""
    <div class="kpi-strip">
      <div class="kpi-anchor">
        <div class="kpi-anchor-label">{anchor_lbl}</div>
        <div class="kpi-anchor-value">${total_b:,.2f}B</div>
        <div class="kpi-anchor-sub">N = {n_obs:,} {obs_lbl} · {html.escape(decade_delta_str)}</div>
      </div>
      <div class="kpi-tile">
        <div class="kpi-tile-label">Monthly Average</div>
        <div class="kpi-tile-value">${mean_m:,.2f}M</div>
        <div class="kpi-tile-sub">{html.escape(cv_txt)}</div>
      </div>
      <div class="kpi-tile">
        <div class="kpi-tile-label">Peak vs. Trough</div>
        <div class="kpi-tile-value">${max_row['remittance_usd_million']:,.2f}M</div>
        <div class="kpi-tile-sub">{max_row['date'].strftime('%b %Y')} vs. ${min_row['remittance_usd_million']:,.2f}M ({min_row['date'].strftime('%b %Y')}, {spread_ratio:.2f}x)</div>
      </div>
      <div class="kpi-tile">
        <div class="kpi-tile-label">Seasonal Peak</div>
        <div class="kpi-tile-value">{html.escape(seasonal_top_str)}</div>
        <div class="kpi-tile-sub">Index &gt; 100 = above-mean month</div>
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

    dataset_options = ["Official Data (N = 120)"]
    if synthetic_path is not None:
        dataset_options.append("Synthetic Demo (N = 2,500)")

    st.title("Bangladesh Workers' Remittance Observatory (2015–2025)")

    # Auto-responsive top control bar (no manual mobile toggle)
    c_mode, c_regime = st.columns([1.15, 1.45])
    with c_mode:
        dataset_mode = st.segmented_control(
            "Dataset Source",
            options=dataset_options,
            default=dataset_options[0],
        ) or dataset_options[0]
    with c_regime:
        regime = st.segmented_control(
            "Macro Regime",
            options=["All 10Y", "FY16–19", "FY20–22", "FY23–25"],
            default="All 10Y",
        ) or "All 10Y"

    is_synthetic = dataset_mode.startswith("Synthetic")
    active_path = synthetic_path if (is_synthetic and synthetic_path is not None) else official_path
    df_full = load_data(str(active_path))
    all_fys = sorted(df_full["fiscal_year"].unique())

    if regime == "All 10Y":
        preset_fys = all_fys
    elif regime == "FY16–19":
        preset_fys = all_fys[:4]
    elif regime == "FY20–22":
        preset_fys = all_fys[4:7]
    else:
        preset_fys = all_fys[7:]

    # Interactive touch-friendly filters directly reachable on mobile without opening a cramped sidebar
    with st.expander("Filters & CSV Export (Years · Months · Download)", expanded=False):
        fy_short_map = {fy.replace("FY", ""): fy for fy in all_fys}
        preset_short_fys = [fy.replace("FY", "") for fy in preset_fys]
        picked_fy_shorts = st.pills(
            "Fiscal Years (July–June)",
            options=list(fy_short_map.keys()),
            selection_mode="multi",
            default=preset_short_fys,
            key=f"fy_pills_{regime}_{len(all_fys)}",
        )
        selected_fys = [fy_short_map[s] for s in picked_fy_shorts]

        month_scope = st.segmented_control(
            "Calendar Months",
            options=["All 12", "Peak (Mar, May, Jun)", "Trough (Sep, Nov, Feb)", "Custom"],
            default="All 12",
        ) or "All 12"
        if month_scope == "All 12":
            selected_months = CALENDAR_MONTH_ORDER
        elif month_scope == "Peak (Mar, May, Jun)":
            selected_months = ["March", "May", "June"]
        elif month_scope == "Trough (Sep, Nov, Feb)":
            selected_months = ["February", "September", "November"]
        else:
            short_to_full = {m[:3]: m for m in CALENDAR_MONTH_ORDER}
            picked_short = st.pills(
                "Select Months",
                options=list(short_to_full.keys()),
                selection_mode="multi",
                default=list(short_to_full.keys()),
            )
            selected_months = [short_to_full[s] for s in picked_short]

        if selected_fys and selected_months:
            df_export_preview = df_full[df_full["fiscal_year"].isin(selected_fys) & df_full["month"].isin(selected_months)]
            export_name = "bangladesh_remittances_synthetic_2500_filtered.csv" if is_synthetic else "bangladesh_remittances_official_filtered.csv"
            st.download_button(
                label="Export Filtered CSV",
                data=df_export_preview.to_csv(index=False).encode("utf-8"),
                file_name=export_name,
                mime="text/csv",
                key="main_export_csv",
                width="stretch",
            )

    if not selected_fys or not selected_months:
        st.warning("Select at least one fiscal year and one calendar month to render charts.")
        st.stop()

    df_sel = df_full[
        df_full["fiscal_year"].isin(selected_fys) & df_full["month"].isin(selected_months)
    ].copy()

    # Compact, non-overflowing sidebar snapshot
    with st.sidebar:
        st.header("Selection Snapshot")
        st.caption(f"Dataset: **{'Synthetic Demo (N=2,500)' if is_synthetic else 'Official BB (N=120)'}**")
        st.caption(f"Scope: **{len(selected_fys)}** FYs · **{len(selected_months)}** Months · **{len(df_sel):,}** rows")
        export_name = "bangladesh_remittances_synthetic_2500_filtered.csv" if is_synthetic else "bangladesh_remittances_official_filtered.csv"
        st.download_button(
            label="Export Filtered CSV",
            data=df_sel.to_csv(index=False).encode("utf-8"),
            file_name=export_name,
            mime="text/csv",
            key="sb_export_csv",
            width="stretch",
        )
        st.divider()
        st.caption("Official findings use solely `remittance_cleaned.csv` (`N = 120`). Mobile layout switches automatically at `<= 768px`.")

    if is_synthetic:
        st.markdown(
            '<div class="scope-bar">'
            '<span><strong>Mode:</strong> Isolated Synthetic Demo (<em>N</em> = 2,500, Seed 202506)</span>'
            '<span><strong>Separation:</strong> Kept strictly separate from official findings</span>'
            '<span><strong>Unit:</strong> USD Million</span>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.info("Viewing the isolated 2,500-row synthetic stress-test dataset (`data/synthetic_demo/remittance_synthetic_2500.csv`).")
    else:
        st.markdown(
            '<div class="scope-bar">'
            '<span><strong>Authority:</strong> Bangladesh Bank Statistics Dept.</span>'
            '<span><strong>Window:</strong> Jul 2015 – Jun 2025 (<em>N</em> = 120)</span>'
            '<span><strong>Unit:</strong> USD Million Only</span>'
            '<span><strong>Scope:</strong> Descriptive &amp; Non-Causal</span>'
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
        decade_delta_str = f"{annual.iloc[0]['fiscal_year']} (${first_fy_b:.1f}B) → {annual.iloc[-1]['fiscal_year']} (${last_fy_b:.1f}B, {span_pct:+.1f}%)"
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

    p_cfg_desk = get_plotly_config(False)
    p_cfg_mob = get_plotly_config(True)
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Trajectory",
        "Seasonality",
        "Regimes",
        "Data Tables",
        "Scope & APA",
    ])

    with tab1:
        # Touch-friendly interactive buttons right above the chart
        tc1, tc2 = st.columns([1.0, 1.35])
        with tc1:
            horizon = st.segmented_control(
                "Trajectory Horizon",
                options=["All", "5Y", "3Y", "1Y"],
                default="All",
            ) or "All"
        with tc2:
            active_overlays = st.pills(
                "Chart Overlays",
                options=["12-Mo Avg", "Mean Line", "Milestones"],
                selection_mode="multi",
                default=["12-Mo Avg", "Mean Line", "Milestones"],
            )

        show_ma = "12-Mo Avg" in active_overlays
        show_mean = "Mean Line" in active_overlays
        show_milestones = "Milestones" in active_overlays

        if horizon != "All" and not df_sel.empty:
            max_dt = df_sel["date"].max()
            years_back = {"5Y": 5, "3Y": 3, "1Y": 1}[horizon]
            df_traj = df_sel[df_sel["date"] > (max_dt - pd.DateOffset(years=years_back))].copy()
            if df_traj.empty:
                df_traj = df_sel
        else:
            df_traj = df_sel

        g_df = annual.dropna(subset=["yoy_growth_pct"])

        with st.container(key="desk_tab1"):
            st.plotly_chart(build_monthly_trend_fig(df_traj, show_ma, show_mean, show_milestones, False), width="stretch", config=p_cfg_desk, key="desk_traj_fig")
            col_a, col_b = st.columns(2)
            col_a.plotly_chart(build_annual_tot_fig(annual, False), width="stretch", config=p_cfg_desk, key="desk_ann_tot_fig")
            with col_b:
                if g_df.empty:
                    st.info("FY2015-16 is the study baseline (FY2014-15 lies outside the study period). Include FY2016-17 or later for YoY growth.")
                else:
                    st.plotly_chart(build_annual_growth_fig(g_df, False), width="stretch", config=p_cfg_desk, key="desk_ann_g_fig")

        with st.container(key="mob_tab1"):
            st.plotly_chart(build_monthly_trend_fig(df_traj, show_ma, show_mean, show_milestones, True), width="stretch", config=p_cfg_mob, key="mob_traj_fig")
            st.plotly_chart(build_annual_tot_fig(annual, True), width="stretch", config=p_cfg_mob, key="mob_ann_tot_fig")
            if g_df.empty:
                st.info("FY2015-16 is the study baseline (FY2014-15 lies outside the study period). Include FY2016-17 or later for YoY growth.")
            else:
                st.plotly_chart(build_annual_growth_fig(g_df, True), width="stretch", config=p_cfg_mob, key="mob_ann_g_fig")

    with tab2:
        peak_df = compute_peak_month_drift(df_sel)
        peak_cfg = {
            "Fiscal Year": st.column_config.TextColumn("FY", width="small"),
            "Peak": st.column_config.TextColumn("Mo", width="small"),
            "Date": st.column_config.TextColumn("Date", width="small"),
            "Peak ($M)": st.column_config.ProgressColumn(
                "Peak ($M)",
                format="$%,.0fM",
                min_value=0,
                max_value=float(peak_df["Peak ($M)"].max() * 1.05),
            ),
        }

        with st.container(key="desk_tab2"):
            col_s1, col_s2 = st.columns([1.45, 1.0])
            with col_s1:
                st.plotly_chart(build_seasonal_bar_fig(seasonal, mean_m, False), width="stretch", config=p_cfg_desk, key="desk_seas_bar_fig")
            with col_s2:
                st.markdown("#### Peak Month Drift")
                st.caption("Annual maxima shifted from May–June (FY16–19) toward March–April (FY22–25).")
                st.dataframe(peak_df, width="stretch", hide_index=True, column_config=peak_cfg)
            st.plotly_chart(build_heatmap_fig(df_sel, all_fys, False), width="stretch", config=p_cfg_desk, key="desk_heat_fig")

        with st.container(key="mob_tab2"):
            st.plotly_chart(build_seasonal_bar_fig(seasonal, mean_m, True), width="stretch", config=p_cfg_mob, key="mob_seas_bar_fig")
            st.markdown("#### Peak Month Drift")
            st.caption("Annual maxima shifted from May–June (FY16–19) toward March–April (FY22–25).")
            st.dataframe(peak_df, width="stretch", hide_index=True, column_config=peak_cfg)
            st.plotly_chart(build_heatmap_fig(df_sel, all_fys, True), width="stretch", config=p_cfg_mob, key="mob_heat_fig")

        st.markdown(
            '<div class="clarify-box">'
            '<h4>Seasonal Interpretation Clarification</h4>'
            'Elevated indices in June (112.27%), May (109.83%), and March (105.53%) align contextually with June fiscal year-end settlements '
            'and moving lunar Eid festivals across the Gregorian calendar, representing historical averages rather than causal proof.'
            '</div>',
            unsafe_allow_html=True,
        )

    with tab3:
        rc1, rc2 = st.columns([1.15, 1.0])
        with rc1:
            box_group = st.segmented_control(
                "Group Distribution By",
                options=["Fiscal Year", "Macro Regime"],
                default="Fiscal Year",
            ) or "Fiscal Year"
        with rc2:
            show_pts = st.toggle("Overlay Monthly Observations", value=not is_synthetic)

        grp_col = "regime" if box_group == "Macro Regime" else "fiscal_year"
        avail_fys = list(df_sel["fiscal_year"].unique())
        default_cmp = [fy for fy in DEFAULT_BENCHMARK_FYS if fy in avail_fys] or avail_fys[:4]

        with st.container(key="desk_tab3_box"):
            st.plotly_chart(build_regime_boxplot_fig(df_sel, grp_col, show_pts, False), width="stretch", config=p_cfg_desk, key="desk_box_fig")
        with st.container(key="mob_tab3_box"):
            st.plotly_chart(build_regime_boxplot_fig(df_sel, grp_col, show_pts, True), width="stretch", config=p_cfg_mob, key="mob_box_fig")

        compare_fys = st.pills(
            "Compare Fiscal-Year Trajectories (Jul → Jun)",
            options=avail_fys,
            selection_mode="multi",
            default=default_cmp,
        )

        fig_mom_d, fig_hist_d = build_mom_histogram_figs(df_sel, False)
        fig_mom_m, fig_hist_m = build_mom_histogram_figs(df_sel, True)

        with st.container(key="desk_tab3_rest"):
            st.plotly_chart(build_multiyear_lines_fig(df_sel, compare_fys, False), width="stretch", config=p_cfg_desk, key="desk_cmp_fig")
            mc1, mc2 = st.columns(2)
            mc1.plotly_chart(fig_mom_d, width="stretch", config=p_cfg_desk, key="desk_mom_fig")
            mc2.plotly_chart(fig_hist_d, width="stretch", config=p_cfg_desk, key="desk_hist_fig")

        with st.container(key="mob_tab3_rest"):
            st.plotly_chart(build_multiyear_lines_fig(df_sel, compare_fys, True), width="stretch", config=p_cfg_mob, key="mob_cmp_fig")
            st.plotly_chart(fig_mom_m, width="stretch", config=p_cfg_mob, key="mob_mom_fig")
            st.plotly_chart(fig_hist_m, width="stretch", config=p_cfg_mob, key="mob_hist_fig")

    with tab4:
        annual_disp_full = annual.rename(columns={
            "fiscal_year": "Fiscal Year",
            "regime": "Macro Regime",
            "annual_total_usd_b": "Total ($B)",
            "monthly_mean_usd_m": "Mean ($M)",
            "monthly_std_usd_m": "SD ($M)",
            "yoy_growth_pct": "YoY (%)",
        })[["Fiscal Year", "Macro Regime", "Total ($B)", "Mean ($M)", "SD ($M)", "YoY (%)"]].round(2)
        annual_disp_mob = annual_disp_full[["Fiscal Year", "Total ($B)", "YoY (%)"]]

        seasonal_disp_full = seasonal.rename(columns={
            "month_short": "Month",
            "mean_usd_m": "Mean ($M)",
            "median_usd_m": "Median ($M)",
            "std_usd_m": "SD ($M)",
            "seasonal_index_pct": "Index (%)",
            "cv_pct": "CV (%)",
        })[["Month", "Mean ($M)", "Median ($M)", "SD ($M)", "Index (%)", "CV (%)"]].round(2)
        seasonal_disp_mob = seasonal_disp_full[["Month", "Mean ($M)", "Index (%)"]]

        annual_cfg = {
            "Fiscal Year": st.column_config.TextColumn("Fiscal Year", width="small"),
            "Total ($B)": st.column_config.ProgressColumn("Total ($B)", format="$%.2fB", min_value=0, max_value=float(annual_disp_full["Total ($B)"].max() * 1.05)),
            "Mean ($M)": st.column_config.NumberColumn("Mean ($M)", format="$%,.1fM"),
            "SD ($M)": st.column_config.NumberColumn("SD ($M)", format="$%,.1fM"),
            "YoY (%)": st.column_config.NumberColumn("YoY (%)", format="%+.2f%%"),
        }
        seasonal_cfg = {
            "Month": st.column_config.TextColumn("Month", width="small"),
            "Mean ($M)": st.column_config.NumberColumn("Mean ($M)", format="$%,.1fM"),
            "Median ($M)": st.column_config.NumberColumn("Median ($M)", format="$%,.1fM"),
            "SD ($M)": st.column_config.NumberColumn("SD ($M)", format="$%,.1fM"),
            "Index (%)": st.column_config.ProgressColumn("Index (%)", format="%.1f%%", min_value=0, max_value=float(max(120.0, seasonal_disp_full["Index (%)"].max() * 1.05))),
            "CV (%)": st.column_config.NumberColumn("CV (%)", format="%.1f%%"),
        }

        with st.container(key="desk_tab4_top"):
            st.markdown("#### Fiscal-Year Performance Summary")
            st.dataframe(annual_disp_full, width="stretch", hide_index=True, column_config=annual_cfg)
            st.markdown("#### Calendar-Month Seasonal Index Summary")
            st.dataframe(seasonal_disp_full, width="stretch", hide_index=True, column_config=seasonal_cfg)

        with st.container(key="mob_tab4_top"):
            st.markdown("#### Fiscal-Year Performance Summary")
            st.dataframe(annual_disp_mob, width="stretch", hide_index=True, column_config=annual_cfg)
            st.markdown("#### Calendar-Month Seasonal Index Summary")
            st.dataframe(seasonal_disp_mob, width="stretch", hide_index=True, column_config=seasonal_cfg)

        st.markdown("#### Observation Explorer")
        search_txt = st.text_input("Search by Year or Month (e.g., `2025` or `Mar`)", value="", placeholder="Type a year or month...")
        if is_synthetic:
            df_disp_full = (
                df_sel.assign(date=df_sel["date"].dt.strftime("%Y-%m-%d"))
                .rename(columns={
                    "synthetic_id": "ID",
                    "date": "Sim Date",
                    "fiscal_year": "Fiscal Year",
                    "month_short": "Month",
                    "remittance_usd_million": "Simulated ($M)",
                    "data_origin": "Origin",
                })[["ID", "Sim Date", "Fiscal Year", "Month", "Simulated ($M)", "Origin"]]
                .round(2)
            )
            df_disp_mob = df_disp_full[["Sim Date", "Month", "Simulated ($M)"]]
        else:
            df_disp_full = (
                df_sel.assign(date=df_sel["date"].dt.strftime("%Y-%m-%d"))
                .rename(columns={
                    "date": "Date",
                    "fiscal_year": "Fiscal Year",
                    "month_short": "Month",
                    "remittance_usd_million": "Inflow ($M)",
                    "mom_growth_pct": "MoM (%)",
                    "yoy_same_month_growth_pct": "YoY (%)",
                    "rolling_12m_mean_usd_m": "12-Mo Avg ($M)",
                })[["Date", "Fiscal Year", "Month", "Inflow ($M)", "MoM (%)", "YoY (%)", "12-Mo Avg ($M)"]]
                .round(2)
            )
            df_disp_mob = df_disp_full[["Date", "Month", "Inflow ($M)", "MoM (%)"]]

        if search_txt.strip():
            q = search_txt.strip().lower()
            mask = df_disp_full.astype(str).apply(lambda col: col.str.lower().str.contains(q, na=False)).any(axis=1)
            df_disp_full = df_disp_full[mask]
            df_disp_mob = df_disp_mob[mask]

        with st.container(key="desk_tab4_exp"):
            st.dataframe(df_disp_full, width="stretch", hide_index=True, height=330)
        with st.container(key="mob_tab4_exp"):
            st.dataframe(df_disp_mob, width="stretch", hide_index=True, height=310)

    with tab5:
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            st.markdown("#### Research Questions & Analytical Scope")
            st.markdown(
                "**Central Question:** *How have monthly workers' remittance inflows in Bangladesh changed over the period "
                "July 2015 to June 2025, and what recurring seasonal patterns can be identified?*\n\n"
                "- **SQ1 (Trend & Dispersion):** Ten-year trajectory, central tendency, and dispersion (`N = 120`).\n"
                "- **SQ2 (Annual Growth):** Fiscal-year totals and YoY swings (`FY2015–16` to `FY2024–25`).\n"
                "- **SQ3 (Seasonality):** Above- and below-mean calendar months via descriptive seasonal indices.\n"
                "- **SQ4 (Cross-Year Migration):** Peak-month shifts and monthly volatility."
            )
        with col_c2:
            st.markdown("#### Strict Data Separation & APA 7th Compliance")
            st.markdown(
                "- **Original vs. Synthetic Separation:** Verified research statistics use solely `data/processed/remittance_cleaned.csv` (`N = 120`). "
                "The `2,500`-row synthetic dataset (`data/synthetic_demo/remittance_synthetic_2500.csv`, seed `202506`) is strictly isolated for dashboard scale testing.\n"
                "- **FY2015–16 Transition & Verification:** Monthly Annexure-II sums (`USD 14,806.83M`) and Annexure-I's revised annual figure (`USD 14,931.18M`, `0.83%` gap) "
                "are documented transparently; `35/36` entries match Table XVIII (`Mar 2020`: `1,276.29M` vs. `1,276.26M`).\n"
                "- **Full APA 7th Edition:** Both in-text citations and the alphabetical unnumbered reference list in the paper and notebook conform to APA 7th."
            )

    # Responsive breakpoint resize sync + mobile vertical-scroll mistouch prevention
    st.html(
        """<script>
        (function() {
          if (window.__remitResizeInstalled) return;
          window.__remitResizeInstalled = true;
          function syncPlots() {
            window.dispatchEvent(new Event("resize"));
            if (window.Plotly && window.Plotly.Plots) {
              document.querySelectorAll(".js-plotly-plot").forEach(function(el) {
                if (el.offsetParent !== null) {
                  try { window.Plotly.Plots.resize(el); } catch (e) {}
                }
              });
            }
          }
          var mq = window.matchMedia("(max-width: 768px)");
          if (mq.addEventListener) {
            mq.addEventListener("change", function() { setTimeout(syncPlots, 70); });
          }
          window.addEventListener("resize", function() { setTimeout(syncPlots, 90); });
          document.addEventListener("click", function(e) {
            if (e.target && e.target.closest && e.target.closest('[role="tab"]')) {
              setTimeout(syncPlots, 90);
            }
          });

          // Prevent accidental pan/tap mistouches while scrolling vertically on touchscreens
          var scrollCooldownUntil = 0;
          var touchState = null;
          document.addEventListener("scroll", function() {
            scrollCooldownUntil = Date.now() + 280;
          }, { capture: true, passive: true });

          document.addEventListener("touchstart", function(e) {
            if (!mq.matches || e.touches.length !== 1) {
              touchState = null;
              return;
            }
            var t = e.touches[0];
            var plot = e.target && e.target.closest && e.target.closest(".js-plotly-plot");
            var onBar = e.target && e.target.closest && e.target.closest(".modebar");
            touchState = {
              sx: t.clientX,
              sy: t.clientY,
              moved: false,
              mode: (plot && !onBar && Date.now() < scrollCooldownUntil) ? "scroll" : null,
              inPlot: !!(plot && !onBar),
            };
            if (touchState.mode === "scroll") {
              e.stopPropagation();
            }
          }, { capture: true, passive: true });

          document.addEventListener("touchmove", function(e) {
            if (!mq.matches || !touchState || e.touches.length !== 1) return;
            var t = e.touches[0];
            var dx = Math.abs(t.clientX - touchState.sx);
            var dy = Math.abs(t.clientY - touchState.sy);
            if (dx > 6 || dy > 6) touchState.moved = true;
            if (touchState.inPlot) {
              if (!touchState.mode && (dx > 6 || dy > 6)) {
                touchState.mode = dy >= dx * 1.15 ? "scroll" : "pan";
              }
              if (touchState.mode === "scroll") {
                e.stopPropagation();
              }
            }
          }, { capture: true, passive: true });

          document.addEventListener("click", function(e) {
            if (!mq.matches) return;
            var inChart = e.target && e.target.closest && e.target.closest('[data-testid="stPlotlyChart"]');
            if (inChart && (Date.now() < scrollCooldownUntil || (touchState && touchState.moved))) {
              e.preventDefault();
              e.stopPropagation();
            }
          }, true);
        })();
        </script>""",
        unsafe_allow_javascript=True,
    )


if __name__ == "__main__":
    main()
