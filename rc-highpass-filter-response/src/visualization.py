"""
Plot the measured frequency response (gain in dB vs. frequency, log scale)
alongside the theoretical curve, marking both cutoff frequencies.

Usage:
    python -m src.visualization
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator, NullFormatter

from src import config
from src.rc_filter import voltage_gain, gain_db, theoretical_cutoff_frequency
from src.analysis import run_analysis


def make_plot(cfg: config.CircuitConfig = config.DEFAULT_CONFIG) -> None:
    df = pd.read_csv(config.PROCESSED_DATA_PATH)
    results = run_analysis(cfg)

    # smooth theoretical curve
    f_smooth = np.logspace(
        np.log10(df["frequency_hz"].min() * 0.5),
        np.log10(df["frequency_hz"].max() * 1.2),
        400,
    )
    gain_theory_db = [gain_db(voltage_gain(f, cfg.R, cfg.R_L, cfg.C)) for f in f_smooth]

    fig, ax = plt.subplots(figsize=(8, 5), dpi=150)

    ax.plot(f_smooth, gain_theory_db, label="Theoretical response", color="#1f77b4", linewidth=1.5)
    ax.plot(
        df["frequency_hz"], df["gain_db_measured"],
        "o", label="Measured data", color="#d62728", markersize=5,
    )

    f_theory = results["f_c_theoretical_hz"]
    ax.axvline(f_theory, color="#1f77b4", linestyle="--", linewidth=1,
               label=f"$f_c$ theoretical = {f_theory:.0f} Hz")

    if results["f_c_experimental_hz"] is not None:
        f_exp = results["f_c_experimental_hz"]
        ax.axvline(f_exp, color="#d62728", linestyle="--", linewidth=1,
                   label=f"$f_c$ experimental = {f_exp:.0f} Hz")

    ax.set_xscale("log")

    # Show actual measured frequency values on the x-axis (instead of the
    # default 10^2, 10^3... decade ticks), so every data point's frequency
    # is directly readable.
    tick_freqs = sorted(df["frequency_hz"].unique().tolist())
    ax.xaxis.set_major_locator(FixedLocator(tick_freqs))
    ax.xaxis.set_major_formatter(FixedFormatter([str(int(f)) for f in tick_freqs]))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.tick_params(axis="x", rotation=60, labelsize=8)

    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Gain (dB)")
    ax.set_title("RC High-Pass Filter: Frequency Response")
    ax.grid(True, which="both", linestyle=":", linewidth=0.5)
    ax.legend(loc="lower right", fontsize=9)

    fig.tight_layout()
    fig.savefig(config.FIGURE_PATH)
    print(f"Saved figure -> {config.FIGURE_PATH}")


if __name__ == "__main__":
    make_plot()
