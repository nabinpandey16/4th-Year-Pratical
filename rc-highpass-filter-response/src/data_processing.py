"""
Load the raw notebook observations and compute derived quantities
(voltage gain Av and gain in dB) for every row.

Usage:
    python -m src.data_processing
"""

import pandas as pd

from src import config
from src.rc_filter import gain_db


def load_raw_observations(path: str = config.RAW_DATA_PATH) -> pd.DataFrame:
    """Load the raw Vin/Vout observation table exactly as recorded."""
    df = pd.read_csv(path)
    required_cols = {"sn", "frequency_hz", "vin_v", "vout_v"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Raw data is missing expected columns: {missing}")
    return df


def compute_derived_quantities(df: pd.DataFrame) -> pd.DataFrame:
    """Add measured voltage gain (Av) and gain in dB columns."""
    df = df.copy()
    df["av_measured"] = df["vout_v"] / df["vin_v"]
    df["gain_db_measured"] = df["av_measured"].apply(gain_db)
    return df


def save_processed(df: pd.DataFrame, path: str = config.PROCESSED_DATA_PATH) -> None:
    df.to_csv(path, index=False)


def main() -> None:
    df_raw = load_raw_observations()
    df_processed = compute_derived_quantities(df_raw)
    save_processed(df_processed)
    print(f"Processed {len(df_processed)} rows -> {config.PROCESSED_DATA_PATH}")


if __name__ == "__main__":
    main()
