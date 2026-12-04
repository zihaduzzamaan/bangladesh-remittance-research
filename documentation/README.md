# Bangladesh Remittance Trends and Seasonal Patterns (2015–2025)

## Project Purpose

This repository contains the complete, reproducible data analysis, visualizations, documentation, and IEEE conference research paper for:

> **Title:** *Remittance Trends and Seasonal Patterns in Bangladesh: An Analysis of Monthly Workers' Remittance Inflows (2015–2025)*  
> **Research Question:** *How have monthly workers' remittance inflows in Bangladesh changed over the period July 2015 to June 2025, and what recurring seasonal patterns can be identified?*

---

## Teacher Review & Deliverable Alignment Map

| Course / Faculty Requirement | Implemented Deliverable | Exact Location & Notes |
|---|---|---|
| **IEEE Conference Research Report (PDF)** | 4-page A4 two-column paper (`conference-template-a4.docx`) | `report/IEEE_Remittance_Research_Paper.pdf` (12 sections; 5-point Related Work synthesis; 1 main RQ + 4 supporting questions `SQ1`–`SQ4`; 4-stage incremental methodology; full **APA 7th Edition** in-text citations & alphabetical References) |
| **Step-by-Step Colab Notebook (6 Stages)** | Executed 28-cell Jupyter Notebook (`Data Load` → `Overview` → `Cleaning` → `EDA` → `Preprocessing` → `Visualization`) | `notebooks/remittance_analysis.ipynb` (runs locally against `data/raw/` PDF and on Google Colab free tier with `remittance_cleaned.csv`) |
| **Standalone Python Pipeline** | Reproducible CLI script regenerating dataset & all 5 charts | `scripts/remittance_analysis.py` |
| **Interactive Analytics Dashboard** | Plotly + Streamlit observatory (`Official N=120` vs `Synthetic N=2,500` toggle) | `dashboard/streamlit_app.py` (`https://github.com/zihaduzzamaan/bangladesh-remittance-research`, ready for Streamlit Community Cloud) |
| **Official & Synthetic Datasets** | Verified official data (`N = 120`) strictly separated from synthetic demo (`N = 2,500`) | `data/raw/`, `data/processed/remittance_cleaned.csv` (`N = 120`), and isolated `data/synthetic_demo/remittance_synthetic_2500.csv` (`N = 2,500` via `scripts/generate_synthetic_demo.py`) |
| **Supporting Documentation** | Provenance, schema dictionary, methodology, dependencies, QA checklist | `documentation/` (`DATA_SOURCES.md`, `DATA_DICTIONARY.md`, `METHODOLOGY.md`, `README.md`) & `SUBMISSION_CHECKLIST.md` |

---

## Folder Structure

```text
Bangladesh_Remittance_Research/
├── dashboard/
│   ├── .streamlit/config.toml                   # Light theme palette configuration for Streamlit
│   ├── streamlit_app.py                         # Interactive Plotly + Streamlit dashboard
│   └── requirements.txt                         # Cloud-safe dependencies for Streamlit Community Cloud
├── data/
│   ├── raw/
│   │   ├── bb_remittance_july_2025.pdf          # Primary official Bangladesh Bank report (July 2025)
│   │   ├── bb_remittance_june_2025.pdf          # Cross-check official report (June 2025)
│   │   ├── bb_remittance_01_compressed.pdf      # Baseline report (December 2024)
│   │   ├── bb_econtrds_statisticaltable.xlsx    # Statistical Tables (Table XVIII cross-check)
│   │   ├── bb_time_series_data1972-2024.xlsx    # Open Data time series (Table XX cross-check)
│   │   ├── bb_annual_report_2024-2025.pdf       # Bangladesh Bank Annual Report 2024–25
│   │   └── bb_annexure2_extracted_raw.csv       # Unmodified extracted Annexure-II table
│   ├── processed/
│   │   └── remittance_cleaned.csv               # Validated 120-month official analytical dataset
│   └── synthetic_demo/
│       └── remittance_synthetic_2500.csv        # Strictly isolated 2,500-row synthetic stress-test CSV
├── documentation/
│   ├── DATA_DICTIONARY.md
│   ├── DATA_SOURCES.md
│   ├── METHODOLOGY.md
│   └── README.md
├── figures/
│   ├── monthly_trend.png
│   ├── annual_comparison.png
│   ├── monthly_seasonality.png
│   ├── seasonal_heatmap.png
│   └── annual_growth.png
├── notebooks/
│   └── remittance_analysis.ipynb                # Executed end-to-end Jupyter Notebook
├── report/
│   ├── IEEE_Remittance_Research_Paper.pdf       # Final IEEE A4 two-column PDF
│   └── IEEE_Source_Files/                       # Source .docx and build assets
├── scripts/
│   ├── remittance_analysis.py                   # Standalone reproducible official analysis script
│   └── generate_synthetic_demo.py               # Reproducible isolated 2,500-row synthetic CSV generator
├── requirements.txt
└── SUBMISSION_CHECKLIST.md
```

---

## Installation and Reproduction

### 1. Create and Activate Virtual Environment (from workspace root)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r Bangladesh_Remittance_Research\requirements.txt
```

### 2. Run the Standalone Python Script

```powershell
.\.venv\Scripts\python.exe Bangladesh_Remittance_Research\scripts\remittance_analysis.py
```

This script reads `data/raw/bb_remittance_july_2025.pdf`, writes `data/raw/bb_annexure2_extracted_raw.csv` and `data/processed/remittance_cleaned.csv`, runs validation assertions, prints all statistical tables, and saves all five 300 DPI PNG charts to `figures/`.

### 3. Execute the Jupyter Notebook (Local or Google Colab)

```powershell
.\.venv\Scripts\jupyter.exe nbconvert --to notebook --execute --inplace Bangladesh_Remittance_Research\notebooks\remittance_analysis.ipynb
```

Or open interactively via JupyterLab / Notebook:

```powershell
.\.venv\Scripts\jupyter.exe notebook Bangladesh_Remittance_Research\notebooks\remittance_analysis.ipynb
```

**To run in Google Colab (Free Tier):**
1. Upload `notebooks/remittance_analysis.ipynb` to [Google Colab](https://colab.research.google.com/).
2. Upload `data/processed/remittance_cleaned.csv` into Colab's left **Files** sidebar (`/content/`).
3. Run cells step by step (`1. Data Load` → `2. Data Overview` → `3. Data Cleaning` → `4. EDA` → `5. Data Preprocessing` → `6. Data Visualization`).

### 4. Run or Deploy the Interactive Plotly + Streamlit Dashboard

Run locally from the repository root:

```powershell
.\.venv\Scripts\streamlit.exe run Bangladesh_Remittance_Research\dashboard\streamlit_app.py
```

**To deploy for free on Streamlit Community Cloud:**
1. The repository is hosted at **`https://github.com/zihaduzzamaan/bangladesh-remittance-research`** (`main` branch).
2. Open [share.streamlit.io](https://share.streamlit.io/), click **New app**, and select `zihaduzzamaan/bangladesh-remittance-research`.
3. Set **Main file path** to `dashboard/streamlit_app.py` (`dashboard/requirements.txt` takes precedence automatically) and click **Deploy**.

