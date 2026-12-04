# Final Submission Checklist

All items below were verified only after independent execution and visual inspection on **2 December 2026**.

- [x] Research title selected from the faculty list (*"Remittance Trends and Their Seasonal Patterns"* → *"Remittance Trends and Seasonal Patterns in Bangladesh: An Analysis of Monthly Workers' Remittance Inflows (2015–2025)"*).
- [x] Research question clearly stated (*"How have monthly workers' remittance inflows in Bangladesh changed over the period July 2015 to June 2025, and what recurring seasonal patterns can be identified?"*).
- [x] Official data source verified (Bangladesh Bank Statistics Department *Monthly Report on Workers' Remittance Inflows in Bangladesh: July, 2025* and *June, 2025*, cross-checked against *Monthly Economic Trends* Table XVIII).
- [x] Study period verified (July 2015 – June 2025; 10 complete Bangladesh fiscal years `FY2015–16` to `FY2024–25`).
- [x] Observation count verified (`N = 120` monthly observations with 100% monthly continuity and 0 duplicates).
- [x] Raw dataset preserved (`data/raw/bb_remittance_july_2025.pdf`, supporting official PDFs/XLSX, and `data/raw/bb_annexure2_extracted_raw.csv`).
- [x] Cleaned dataset prepared (`data/processed/remittance_cleaned.csv`).
- [x] Missing-data treatment documented (`0` missing core remittance values; boundary lag `NaN`s preserved without interpolation; FY2015–16 FEPD/Statistics Department reconciliation documented).
- [x] Pandas analysis completed (chronological parsing, fiscal-year aggregation, rolling 12-month mean, MoM/YoY growth, skewness).
- [x] NumPy calculations completed (mean, median, sample SD `ddof=1`, percentiles Q1/Q3, IQR, CV, seasonal indices).
- [x] Charts generated and interpreted (5 publication-grade 300 DPI PNGs in `figures/`, visually inspected and interpreted in both notebook and IEEE paper).
- [x] Related work verified and cited (9 real sources verified via CrossRef/OpenAlex/official PDFs, citations `[1]`–`[9]` matched in text and References).
- [x] IEEE conference paper completed (`report/IEEE_Remittance_Research_Paper.pdf`, built directly from `conference-template-a4.docx` with all 3 DIU authors, teacher-aligned Related Work / Supporting RQs / Incremental Methods, and full APA 7th Edition citations).
- [x] References & in-text citations checked (all 9 entries verified against CrossRef/official URLs and formatted in full APA 7th Edition author–date in-text citations + alphabetical unnumbered References).
- [x] Original vs. synthetic data separated (`data/processed/remittance_cleaned.csv` with `N = 120` authentic rows strictly separated from `data/synthetic_demo/remittance_synthetic_2500.csv` with `N = 2,500` simulated rows).
- [x] Notebook executed successfully (`notebooks/remittance_analysis.ipynb`: 29 cells executed end-to-end via `nbconvert --execute`, 0 errors; labeled for Colab 6-stage workflow).
- [x] Interactive dashboard verified (`dashboard/streamlit_app.py` with Official `N = 120` vs Synthetic `N = 2,500` toggle tested cleanly via Streamlit `AppTest` and Impeccable detector).
- [x] Python script verified (`scripts/remittance_analysis.py` exited with code 0; `scripts/generate_synthetic_demo.py` exited with code 0).
- [x] PDF visually inspected (all 4 A4 two-column pages rendered to PNG via PyMuPDF and inspected for APA citations, tables, figures, captions, and layout).
- [x] All deliverables cross-checked (`run_qa.py` passed all file inventory, resolution, statistical, APA citation, and synthetic-separation checks).

---

## BLC Submission Quick Reference

Upload these items (plus URLs) to BLC (deadline: **12 December 2026, 11:59 PM**):
1. **Report PDF:** `report/IEEE_Remittance_Research_Paper.pdf`
2. **Python Work:** `notebooks/remittance_analysis.ipynb` (and `scripts/remittance_analysis.py`, `scripts/generate_synthetic_demo.py`)
3. **Datasets (Strictly Separated):**
   - Official Data (`N = 120`): `data/processed/remittance_cleaned.csv` (with `data/raw/bb_remittance_july_2025.pdf` & `documentation/DATA_SOURCES.md`)
   - Isolated Synthetic Demo (`N = 2,500`): `data/synthetic_demo/remittance_synthetic_2500.csv`
4. **GitHub Repository Link:** `https://github.com/zihaduzzamaan/bangladesh-remittance-research`
5. **Live Dashboard Link:** Deploy `dashboard/streamlit_app.py` from the GitHub repo above on `https://share.streamlit.io/` and submit the resulting `https://<app-name>.streamlit.app/` URL.

