# Data Sources and Provenance

## 1. Primary Analytical Source

- **Original Publisher:** Bangladesh Bank (Central Bank of Bangladesh), Statistics Department
- **Statutory Authority:** Article 69 of the Bangladesh Bank Order, 1972 (President's Order No. 127 of 1972)
- **Publication Title:** *Monthly Report on Workers' Remittance Inflows in Bangladesh: July, 2025* (specifically Annexure-I, p. 13, and Annexure-II: *Month-wise Workers' Remittance Inflows FY 2014–15 to FY 2025–26*, pp. 14–15)
- **Exact Download URL:** `https://www.bb.org.bd/pub/monthly/remittance/july%202025.pdf`
- **Portal URL:** `https://www.bb.org.bd/en/index.php/econdata/wageremitance`
- **Local Preserved Raw File:** `data/raw/bb_remittance_july_2025.pdf`
- **Exact Extracted Raw Table:** `data/raw/bb_annexure2_extracted_raw.csv`
- **Download Date:** 2 December 2026
- **Study Period Used:** July 2015 – June 2025 (`FY2015–16` through `FY2024–25`; `120` monthly observations)
- **Measurement Unit:** Million US Dollars (`USD million`)
- **Data Sharing & Access Status:** Publicly accessible official central bank statistical publication (`bb.org.bd`). Reproducible download instructions are provided below.

---

## 2. Secondary Cross-Verification Sources (Also Preserved in `data/raw/`)

| Local File | Official Publication Title | Exact URL | Purpose in Verification |
|---|---|---|---|
| `bb_remittance_june_2025.pdf` | *Monthly Report on Workers' Remittance Inflows in Bangladesh: June, 2025* | `https://www.bb.org.bd/pub/monthly/remittance/june%202025.pdf` | Confirmed 100% identical values across all 120 study observations (`FY2015–16` to `FY2024–25`). |
| `bb_remittance_01_compressed.pdf` | *Monthly Report on Workers' Remittance Inflows in Bangladesh: December, 2024* | `https://www.bb.org.bd/pub/monthly/remittance/01_compressed.pdf` | Earlier baseline report covering through December 2024; verified consistent for all prior months. |
| `bb_econtrds_statisticaltable.xlsx` | *Monthly Economic Trends — Statistical Tables* (Table XVIII) | `https://www.bb.org.bd/pub/monthly/econtrds/statisticaltable.xlsx` | Cross-checked 36 overlapping monthly observations (`FY2018–19` to `FY2020–21`); 35/36 match identically, with a single `0.03` million USD revision in March 2020 (`1,276.26` vs. `1,276.29`). |
| `bb_time_series_data1972-2024.xlsx` | *Bangladesh Bank Open Data Time Series (1972–2024)* (Table XX) | `https://www.bb.org.bd/econdata/time_series_data1972-2024.xlsx` | Cross-checked annual fiscal-year totals through `FY2023–24`. |
| `bb_annual_report_2024-2025.pdf` | *Bangladesh Bank Annual Report 2024–2025* | `https://www.bb.org.bd/pub/annual/anreport/ar2024-2025.pdf` | Institutional reference for annual macroeconomic context. |

---

## 3. Source Notes, Compilation Methodology, and Known Revisions

1. **Daily Bank Reporting Mechanism:** As documented in Section 1.3 of Bangladesh Bank's monthly report, Authorized Dealers (ADs) of all scheduled banks submit daily inward remittance disbursements via template `T_ME_D_REMITTANCE` and summary statement `FCS-7` (schedules `FCR-1`, `FCR-2`, and `FCR-3`).
2. **Departmental Transition (May/June 2016):** Prior to mid-2016, remittance statistics were compiled by the **Foreign Exchange Policy Department (FEPD)**; from June/July 2016 onward, compilation moved to the **Statistics Department**.
3. **FY2015–16 Annual Reconciliation Note:** Because of the mid-2016 departmental transition, the sum of the 12 monthly figures published in Annexure-II for `FY2015–16` is **USD 14,806.83 million** (printed as `14,806.81` in Annexure-II due to rounding), whereas Annexure-I (and `Table XVIII`/`Table XX`) prints **USD 14,931.18 million** (a difference of `124.35` million USD, or `0.83%`). For strict internal consistency between monthly sums and annual totals in our pipeline, `FY2015–16` is summed directly from the 12 published monthly observations (`14,806.83` million USD), and the `14,931.18` million USD figure is explicitly documented alongside it.
4. **Access Instructions:** All PDF and Excel source files can be downloaded directly from the URLs above or navigated from Bangladesh Bank's Wage Earners' Remittance portal (`https://www.bb.org.bd/en/index.php/econdata/wageremitance`).

---

## 4. Strictly Isolated Synthetic Demonstration Dataset (`2,500` Rows)

- **File:** `data/synthetic_demo/remittance_synthetic_2500.csv` (generated reproducibly by `scripts/generate_synthetic_demo.py`, NumPy seed `202506`).
- **Purpose:** Fulfills the course instructor's optional `2,500`-row synthetic dataset demonstration for stress-testing interactive dashboard views (`dashboard/streamlit_app.py`).
- **Strict Separation Rule:** Synthetic rows are tagged `data_origin = "SYNTHETIC_DEMO_ONLY"`, stored in `data/synthetic_demo/`, and are **never** mixed into `data/processed/remittance_cleaned.csv` (`N = 120`), `notebooks/remittance_analysis.ipynb`, `figures/*.png`, or the empirical statistics reported in `report/IEEE_Remittance_Research_Paper.pdf`.

