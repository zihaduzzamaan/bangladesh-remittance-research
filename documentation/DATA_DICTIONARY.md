# Data Dictionary

## 1. Raw Extracted Table (`data/raw/bb_annexure2_extracted_raw.csv`)

Extracted directly and without modification from Bangladesh Bank, *Monthly Report on Workers' Remittance Inflows in Bangladesh: July, 2025*, Annexure-II (pp. 14–15).

| Column | Type | Unit | Origin | Description |
|---|---|---|---|---|
| `Fiscal_Year` | String | — | Original | Bangladesh fiscal year label in `YYYY-YYYY` format (`2014-2015` through `2025-2026`). |
| `July` … `June` | Float | USD million | Original | Monthly workers' remittance inflows disbursed through formal banking channels in each fiscal month. |
| `Reported_Total` | Float | USD million | Original | Official fiscal-year total as printed in Annexure-II. |

> **Note:** The untouched official binary files from Bangladesh Bank (`bb_remittance_july_2025.pdf`, `bb_remittance_june_2025.pdf`, `bb_remittance_01_compressed.pdf`, `bb_econtrds_statisticaltable.xlsx`, `bb_time_series_data1972-2024.xlsx`, and `bb_annual_report_2024-2025.pdf`) are also preserved in `data/raw/`.

---

## 2. Cleaned Analytical Dataset (`data/processed/remittance_cleaned.csv`)

Contains `120` monthly observations covering **10 complete Bangladesh fiscal years** (`FY2015-16` through `FY2024-25`; July 2015 – June 2025).

| Variable | Data Type | Unit | Origin | Definition & Notes |
|---|---|---|---|---|
| `date` | Date (`YYYY-MM-DD`) | Calendar month | Derived | First day of the observation month (`2015-07-01` to `2025-06-01`), parsed from fiscal year and month name. |
| `fiscal_year` | String | — | Derived | Standardized Bangladesh fiscal year label (`FY2015-16` through `FY2024-25`, July–June cycle). |
| `fiscal_month_order` | Integer (`1`–`12`) | Month index | Derived | Position within the Bangladesh fiscal year (`1` = July, `6` = December, `7` = January, `12` = June). |
| `calendar_year` | Integer | Year | Derived | Gregorian calendar year (`2015`–`2025`) corresponding to `date`. |
| `month` | String | — | Original | Full calendar month name (`January`–`December`). |
| `month_short` | String | — | Derived | Three-letter month abbreviation (`Jan`–`Dec`). |
| `month_num` | Integer (`1`–`12`) | Month index | Derived | Gregorian calendar month number (`1` = January … `12` = December). |
| `remittance_usd_million` | Float | USD million | Original | Official monthly workers' remittance inflows to Bangladesh in million US dollars. |
| `source_department` | String | — | Original metadata | Compiling Bangladesh Bank department documented in Annexure-II (`Foreign Exchange Policy Department (FEPD)` through June 2016; `Statistics Department` from July 2016 onward). |
| `mom_growth_pct` | Float | Percent (`%`) | Derived | Month-over-month percentage change: `((x_t - x_{t-1}) / x_{t-1}) * 100`. `NaN` for `2015-07-01` (first observation in study period; `N = 119` valid). |
| `yoy_same_month_growth_pct` | Float | Percent (`%`) | Derived | Year-over-year percentage change relative to the same calendar month 12 months earlier: `((x_t - x_{t-12}) / x_{t-12}) * 100`. `NaN` for `FY2015-16` (`12` observations; `N = 108` valid). |
| `rolling_12m_mean_usd_m` | Float | USD million | Derived | Trailing 12-month simple moving average of `remittance_usd_million` (`N = 109` valid; first `11` months `NaN`). |

---

## 3. Isolated Synthetic Demo Dataset (`data/synthetic_demo/remittance_synthetic_2500.csv`)

Generated separately by `scripts/generate_synthetic_demo.py` (seed `202506`, `N = 2,500` rows) strictly for interactive dashboard scale testing, never mixed with official data:

| Variable | Data Type | Unit | Origin | Definition & Notes |
|---|---|---|---|---|
| `synthetic_id` | Integer (`1`–`2500`) | Row index | Synthetic | Unique identifier for each simulated observation. |
| `date` | Date (`YYYY-MM-DD`) | Calendar month | Synthetic | Simulated observation month sampled across `2015-07-01` to `2025-06-01`. |
| `fiscal_year` | String | — | Synthetic | Sampled Bangladesh fiscal year (`FY2015-16` through `FY2024-25`). |
| `fiscal_month_order` | Integer (`1`–`12`) | Month index | Synthetic | Fiscal-year month position (`1` = July … `12` = June). |
| `calendar_year` | Integer | Year | Synthetic | Gregorian calendar year corresponding to `date`. |
| `month` / `month_short` / `month_num` | String / Integer | — | Synthetic | Calendar month labels and index (`1`–`12`). |
| `remittance_usd_million` | Float | USD million | Synthetic | Simulated inflow drawn around the empirical calendar-month mean scaled by fiscal-year regime. |
| `data_origin` | String | — | Audit tag | Fixed string `"SYNTHETIC_DEMO_ONLY"` separating synthetic records from official data. |
| `generator_seed` | Integer | — | Audit tag | Fixed RNG seed (`202506`) for exact reproducibility. |

