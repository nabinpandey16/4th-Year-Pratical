"""
Basic sanity tests for src/rc_filter.py.

Run with:
    python -m pytest tests/
"""

import math
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.rc_filter import (
    reactance,
    voltage_gain,
    gain_db,
    theoretical_cutoff_frequency,
    cutoff_frequency_uncertainty,
    experimental_cutoff_frequency,
)

R = 1_000.0
R_L = 10_000.0
C = 0.01e-6


def test_reactance_decreases_with_frequency():
    assert reactance(100, C) > reactance(10_000, C)


def test_voltage_gain_approaches_max_at_high_frequency():
    av_low = voltage_gain(10, R, R_L, C)
    av_high = voltage_gain(1_000_000, R, R_L, C)
    theoretical_max = R_L / (R + R_L)
    assert av_low < 0.05
    assert math.isclose(av_high, theoretical_max, rel_tol=1e-3)


def test_gain_db_at_unity_gain_is_zero():
    assert math.isclose(gain_db(1.0), 0.0, abs_tol=1e-9)


def test_gain_at_cutoff_is_minus_3db_of_max():
    f_c = theoretical_cutoff_frequency(R, R_L, C)
    av_at_cutoff = voltage_gain(f_c, R, R_L, C)
    av_max = R_L / (R + R_L)
    expected_ratio = 1 / math.sqrt(2)
    assert math.isclose(av_at_cutoff / av_max, expected_ratio, rel_tol=1e-6)


def test_cutoff_frequency_matches_hand_calculation():
    f_c = theoretical_cutoff_frequency(R, R_L, C)
    assert math.isclose(f_c, 1446.86, rel_tol=1e-3)


def test_uncertainty_is_positive_and_reasonable():
    unc = cutoff_frequency_uncertainty(R, R_L, C, 0.05, 0.05, 0.10)
    assert unc > 0
    f_c = theoretical_cutoff_frequency(R, R_L, C)
    assert unc < f_c  # sanity: uncertainty shouldn't exceed the value itself


def test_experimental_cutoff_interpolation():
    # plateau (max) gain here is 0.0 dB, so the target is plateau - 3 = -3.0 dB,
    # which falls exactly at 200 Hz.
    freqs = [100, 200, 300]
    gains = [-6.0, -3.0, 0.0]
    f_c = experimental_cutoff_frequency(freqs, gains)
    assert math.isclose(f_c, 200.0, rel_tol=1e-6)


def test_experimental_cutoff_returns_none_if_not_bracketed():
    freqs = [100, 200, 300]
    gains = [-1.0, -0.5, -0.2]  # never reaches plateau - 3 dB from below
    f_c = experimental_cutoff_frequency(freqs, gains)
    assert f_c is None
