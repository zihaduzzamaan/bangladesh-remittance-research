# Research Methodology

## 1. Study Design and Scope

This study conducts a **descriptive and exploratory time-series analysis** of monthly formal workers' remittance inflows to Bangladesh from **July 2015 through June 2025** (`N = 120` monthly observations across `10` complete Bangladesh fiscal years, `FY2015–16` to `FY2024–25`). All values are analyzed exclusively in **million US dollars (USD million)** (and **USD billion** for annual totals), without mixing currency units.

---

## 2. Four-Stage Incremental Pipeline & Colab Mapping

Implemented reproducibly in `scripts/remittance_analysis.py` and `notebooks/remittance_analysis.ipynb` (tagged to Google Colab stages `1. Data Load` → `2. Data Overview` → `3. Data Cleaning` → `4. EDA` → `5. Data Preprocessing` → `6. Data Visualization`):

1. **Stage 1 — Ingestion & Fiscal Structuring (`Data Load` / `Overview`):** Annexure-II (pp. 14–15) and Annexure-I (p. 13) of `data/raw/bb_remittance_july_2025.pdf` are parsed using `pymupdf` word coordinates, preserving the unmodified original PDF and writing `data/raw/bb_annexure2_extracted_raw.csv`. Wide fiscal-year rows (`2015-2016` through `2024-2025`) are reshaped into a chronological long panel (`2015-07-01` to `2025-06-01`, `FY2015-16` … `FY2024-25`, July = month `1` through June = month `12`) with compiling Bangladesh Bank department metadata. (On Google Colab standalone, the notebook gracefully falls back to `remittance_cleaned.csv`.)
2. **Stage 2 — Structural & Missing-Data Validation (`Cleaning` / `Preprocessing`):**
   - Core variable `remittance_usd_million` has **0 missing values**, **0 duplicate dates**, and **100% monthly continuity** across all `120` expected months (`2015-07-01` to `2025-06-01`).
   - Derived lag variables intentionally retain `NaN` where prior observations fall outside the 10-year study window (`mom_growth_pct`: `1` missing at July 2015; `yoy_same_month_growth_pct`: `12` missing for `FY2015–16`; `rolling_12m_mean_usd_m`: `11` missing for the initial 11 months). No artificial interpolation or imputation is performed.
   - Cross-verified 100% against `bb_remittance_june_2025.pdf` and 36 overlapping rows in `bb_econtrds_statisticaltable.xlsx` (Table XVIII).
3. **Stage 3 — Quantitative Estimation (`EDA`):** Computes distributional, fiscal-year, seasonal-index, and growth/volatility metrics using the formulas in Section 3 below.
4. **Stage 4 — Visual & Interactive Synthesis (`Data Visualization`):** Generates static `300 DPI` IEEE PNG charts (`figures/*.png`) and powers an interactive Plotly + Streamlit companion (`dashboard/streamlit_app.py`).

---

## 3. Analytical Formulas

- **Sample Standard Deviation:**
  $$s = \sqrt{\frac{1}{N-1}\sum_{t=1}^{N}(x_t - \bar{x})^2}$$
- **Coefficient of Variation (CV):**
  $$\text{CV} (\%) = \frac{s}{\bar{x}} \times 100$$
- **Interquartile Range (IQR):**
  $$\text{IQR} = Q_3 - Q_1$$
- **Annual Fiscal-Year Growth Rate (Undefined for Baseline `FY2015–16`):**
  $$\text{Annual Growth}_y (\%) = \frac{T_y - T_{y-1}}{T_{y-1}} \times 100$$
- **Descriptive Calendar-Month Seasonal Index:**
  $$\text{Seasonal Index}_m (\%) = \frac{\bar{X}_m}{\bar{X}_{\text{overall}}} \times 100$$
  where $\bar{X}_m$ is the 10-year arithmetic mean for calendar month $m \in \{\text{Jan}, \dots, \text{Dec}\}$ and $\bar{X}_{\text{overall}} = \$1,657.03\text{ million}$. An index above $100$ indicates inflows above the overall monthly mean; an index below $100$ indicates inflows below the overall mean.
- **Month-over-Month (MoM) and Year-over-Year (YoY) Same-Month Growth:**
  $$\text{MoM}_t (\%) = \frac{x_t - x_{t-1}}{x_{t-1}} \times 100, \qquad \text{YoY}_t (\%) = \frac{x_t - x_{t-12}}{x_{t-12}} \times 100$$

---

## 4. Visualization Standards (Static IEEE Figures & Interactive Dashboard)

Five publication-grade (`300 DPI`) figures are generated programmatically from `remittance_cleaned.csv` using `matplotlib` and `seaborn` for inclusion in the IEEE report:
1. `monthly_trend.png` — Chronological monthly series, 12-month trailing mean, overall mean, and annotated extrema.
2. `annual_comparison.png` — Fiscal-year totals (`USD billion`) highlighting minimum (`FY2016–17`) and maximum (`FY2024–25`) years.
3. `monthly_seasonality.png` — Calendar-month means and seasonal indices (`Jan–Dec`).
4. `seasonal_heatmap.png` — Fiscal-year (`FY2015–16` to `FY2024–25`) by fiscal-month (`Jul–Jun`) matrix (`USD million`).
5. `annual_growth.png` — Year-over-year annual percentage growth bars around a `0%` baseline.

Additionally, `dashboard/streamlit_app.py` renders interactive Plotly versions of all five views with dynamic fiscal-year/month filters, hover tooltips, summary tables, and CSV download support (deployable via Streamlit Community Cloud).

---

## 5. Interpretive Guardrails

All findings are strictly descriptive. Contextual macroeconomic events (such as the July 2019 2% cash incentive, the January 2022 increase to 2.5%, pandemic-era formal-channel shifts, and moving Islamic Eid dates) are cited from verified institutional and peer-reviewed sources to contextualize observed patterns without asserting causal proof.

