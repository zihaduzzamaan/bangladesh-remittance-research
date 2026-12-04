"""Generate a strictly isolated 2,500-row synthetic remittance demonstration dataset.

IMPORTANT RESEARCH GUARDRAIL:
This script does NOT alter or supplement `data/processed/remittance_cleaned.csv` (N = 120
verified official Bangladesh Bank observations) or the IEEE/APA research paper statistics.
It exists solely as a separate, clearly labeled synthetic demonstration dataset calibrated
to the empirical calendar-month distributions of the authentic series.
"""

from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CLEANED_CSV = BASE_DIR / "data" / "processed" / "remittance_cleaned.csv"
SYNTHETIC_CSV = BASE_DIR / "data" / "synthetic_demo" / "remittance_synthetic_2500.csv"

N_SYNTHETIC = 2500
RNG_SEED = 202506

FISCAL_MONTHS = [
    "July", "August", "September", "October", "November", "December",
    "January", "February", "March", "April", "May", "June",
]
FISCAL_ORDER = {m: idx + 1 for idx, m in enumerate(FISCAL_MONTHS)}


def generate_synthetic_dataset(n_rows: int = N_SYNTHETIC, seed: int = RNG_SEED) -> pd.DataFrame:
    """Sample n_rows synthetic observations preserving empirical month and regime distributions."""
    df_real = pd.read_csv(CLEANED_CSV)
    rng = np.random.default_rng(seed)

    # Compute empirical calendar-month mean/SD and fiscal-year weights from real N=120 data
    month_stats = (
        df_real.groupby(["month_num", "month", "month_short"], as_index=False)
        .agg(mean_m=("remittance_usd_million", "mean"), std_m=("remittance_usd_million", "std"))
        .sort_values("month_num")
        .reset_index(drop=True)
    )
    fy_list = list(df_real["fiscal_year"].unique())
    overall_mean = float(df_real["remittance_usd_million"].mean())
    fy_scale_map = (
        df_real.groupby("fiscal_year")["remittance_usd_million"].mean() / overall_mean
    ).to_dict()

    # Randomly assign synthetic rows across fiscal years and calendar months with realistic noise
    sampled_fy_idx = rng.integers(0, len(fy_list), size=n_rows)
    sampled_m_idx = rng.integers(0, len(month_stats), size=n_rows)

    records = []
    min_bound = float(df_real["remittance_usd_million"].min()) * 0.85
    for idx in range(n_rows):
        fy = fy_list[int(sampled_fy_idx[idx])]
        m_row = month_stats.iloc[int(sampled_m_idx[idx])]
        base_mu = float(m_row["mean_m"]) * float(fy_scale_map[fy])
        sigma = float(m_row["std_m"]) * 0.55
        sim_val = float(max(min_bound, rng.normal(loc=base_mu, scale=sigma)))

        start_yr = int(fy[2:6])
        end_yr = start_yr + 1
        f_order = FISCAL_ORDER[m_row["month"]]
        cal_yr = start_yr if f_order <= 6 else end_yr
        obs_date = pd.Timestamp(year=cal_yr, month=int(m_row["month_num"]), day=1)

        records.append({
            "synthetic_id": idx + 1,
            "date": obs_date.strftime("%Y-%m-%d"),
            "fiscal_year": fy,
            "fiscal_month_order": f_order,
            "calendar_year": cal_yr,
            "month": m_row["month"],
            "month_short": m_row["month_short"],
            "month_num": int(m_row["month_num"]),
            "remittance_usd_million": round(sim_val, 2),
            "data_origin": "SYNTHETIC_DEMO_ONLY",
            "generator_seed": seed,
        })

    syn_df = pd.DataFrame(records).sort_values(["date", "synthetic_id"]).reset_index(drop=True)
    return syn_df


def main() -> None:
    syn_df = generate_synthetic_dataset()
    SYNTHETIC_CSV.parent.mkdir(parents=True, exist_ok=True)
    syn_df.to_csv(SYNTHETIC_CSV, index=False)
    print(f"Generated {len(syn_df)} isolated synthetic demo rows -> {SYNTHETIC_CSV}")
    print(f"Mean: ${syn_df['remittance_usd_million'].mean():,.2f}M | "
          f"Min: ${syn_df['remittance_usd_million'].min():,.2f}M | "
          f"Max: ${syn_df['remittance_usd_million'].max():,.2f}M")


if __name__ == "__main__":
    main()
