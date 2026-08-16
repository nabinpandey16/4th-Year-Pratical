"""
Circuit and experiment configuration for the RC high-pass filter study.

All values are taken directly from the lab notebook (Experiment No. 2,
Group 2, Roll No. 078127x). Edit this file if you repeat the experiment
with different component values.

TODO: confirm exact roll number / date for CITATION.cff and lab report
cover page (partially obscured in the scanned notebook image).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class CircuitConfig:
    # Series resistor, ohms
    R: float = 1_000.0
    # Load resistor, ohms
    R_L: float = 10_000.0
    # Coupling capacitor, farads (marked "103" on the component -> 10 x 10^3 pF = 10,000 pF = 0.01 uF)
    C: float = 0.01e-6

    # Component tolerances (NOT measured -- standard manufacturer values assumed).
    # TODO: replace with tolerances printed on your actual components / datasheet
    # if you have them, rather than the generic 5%% / 10%% assumption used here.
    R_tolerance: float = 0.05
    R_L_tolerance: float = 0.05
    C_tolerance: float = 0.10

    # Oscilloscope calibration used to read Vin/Vout off the screen
    volts_per_small_division: float = 0.2


DEFAULT_CONFIG = CircuitConfig()

RAW_DATA_PATH = "data/raw/observations.csv"
PROCESSED_DATA_PATH = "data/processed/frequency_response.csv"
FIGURE_PATH = "results/figures/frequency_response.png"
TABLE_PATH = "results/tables/frequency_response_summary.csv"
