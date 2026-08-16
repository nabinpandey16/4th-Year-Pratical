"""
Compute theoretical and experimental cutoff frequencies, compare them,
and write a one-row results table.

Usage:
    python -m src.analysis
"""

import pandas as pd

from src import config
from src.rc_filter import (
    theoretical_cutoff_frequency,
    cutoff_frequency_uncertainty,
    experimental_cutoff_frequency,
)


def run_analysis(cfg: config.CircuitConfig = config.DEFAULT_CONFIG) -> dict:
    df = pd.read_csv(config.PROCESSED_DATA_PATH)

    f_theory = theoretical_cutoff_frequency(cfg.R, cfg.R_L, cfg.C)
    f_theory_uncertainty = cutoff_frequency_uncertainty(
        cfg.R, cfg.R_L, cfg.C, cfg.R_tolerance, cfg.R_L_tolerance, cfg.C_tolerance
    )

    f_exp = experimental_cutoff_frequency(
        df["frequency_hz"].tolist(), df["gain_db_measured"].tolist()
    )

    percent_error = None
    if f_exp is not None:
        percent_error = abs(f_theory - f_exp) / f_theory * 100.0

    results = {
        "f_c_theoretical_hz": f_theory,
        "f_c_theoretical_uncertainty_hz": f_theory_uncertainty,
        "f_c_experimental_hz": f_exp,
        "percent_error": percent_error,
    }
    return results


def save_results_table(results: dict, path: str = config.TABLE_PATH) -> None:
    pd.DataFrame([results]).to_csv(path, index=False)


def main() -> None:
    results = run_analysis()
    save_results_table(results)
    for key, value in results.items():
        if value is None:
            print(f"{key}: N/A (target -3 dB point not bracketed by data)")
        else:
            print(f"{key}: {value:.4f}")


if __name__ == "__main__":
    main()
