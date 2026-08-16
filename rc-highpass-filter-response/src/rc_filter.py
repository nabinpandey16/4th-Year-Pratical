"""
Physics of the series RC high-pass filter with a resistive load.

Circuit: Vi -- R -- C -- Vo, with load resistor R_L from the Vo node to
ground. This is the exact topology drawn in the lab notebook (Fig. "Low
frequency response").

Derivation summary (see docs/methodology.md for the full derivation as
originally worked out by hand):

    Z_total = (R + R_L) - j*Xc,  where Xc = 1 / (2*pi*f*C)

    Av(f) = Vo/Vi = R_L / sqrt((R + R_L)^2 + Xc^2)

    Lower cutoff frequency (where Av falls to 1/sqrt(2) of its maximum):

        f_c = 1 / (2*pi*(R + R_L)*C)

All functions below are direct translations of these equations. Nothing
here reinterprets or "corrects" the physics -- only the presentation is
new (see README "Improvements applied" for the one place a genuine
transcription discrepancy in the original notebook was resolved).
"""

import math


def reactance(frequency_hz: float, capacitance_f: float) -> float:
    """Capacitive reactance Xc = 1 / (2*pi*f*C)."""
    if frequency_hz <= 0:
        raise ValueError("frequency_hz must be positive")
    return 1.0 / (2.0 * math.pi * frequency_hz * capacitance_f)


def voltage_gain(frequency_hz: float, R: float, R_L: float, C: float) -> float:
    """Theoretical voltage gain Av = Vo/Vi at a given frequency."""
    xc = reactance(frequency_hz, C)
    return R_L / math.sqrt((R + R_L) ** 2 + xc ** 2)


def gain_db(av: float) -> float:
    """Convert a linear voltage gain to decibels: 20*log10(Av)."""
    return 20.0 * math.log10(av)


def theoretical_cutoff_frequency(R: float, R_L: float, C: float) -> float:
    """Lower -3 dB cutoff frequency f_c = 1 / (2*pi*(R+R_L)*C)."""
    return 1.0 / (2.0 * math.pi * (R + R_L) * C)


def cutoff_frequency_uncertainty(
    R: float,
    R_L: float,
    C: float,
    R_tolerance: float,
    R_L_tolerance: float,
    C_tolerance: float,
) -> float:
    """
    Propagate component tolerances through f_c = 1 / (2*pi*(R+R_L)*C)
    using standard error propagation for products/quotients in quadrature,
    exactly as derived by hand in the notebook:

        (df_c/f_c)^2 = ( d(R+R_L) / (R+R_L) )^2 + (dC/C)^2

    where d(R+R_L) = sqrt(dR^2 + dR_L^2).

    Returns the absolute uncertainty in f_c (Hz), not the fractional value.
    """
    d_R = R * R_tolerance
    d_R_L = R_L * R_L_tolerance
    d_C = C * C_tolerance

    d_sum = math.sqrt(d_R ** 2 + d_R_L ** 2)
    fractional_error = math.sqrt((d_sum / (R + R_L)) ** 2 + (d_C / C) ** 2)

    f_c = theoretical_cutoff_frequency(R, R_L, C)
    return fractional_error * f_c


def experimental_cutoff_frequency(frequencies, gains_db):
    """
    Estimate the -3 dB cutoff frequency from measured data by linear
    interpolation on the (frequency, gain_dB) curve.

    The reference gain is taken as the maximum (plateau) gain observed in
    the data, and the cutoff is where gain = plateau_gain - 3 dB.

    Parameters
    ----------
    frequencies : sequence of float, Hz, ascending order
    gains_db : sequence of float, dB, same length as frequencies

    Returns
    -------
    float : interpolated cutoff frequency in Hz, or None if the -3 dB
    point is not bracketed by the data (i.e. the data never crosses it).

    Note: linear interpolation in dB vs. linear frequency is a simple,
    transparent estimate. It is NOT the same as fitting the theoretical
    curve, and will disagree somewhat with a curve fit. This is stated
    explicitly rather than silently choosing a fancier method.
    """
    plateau_gain_db = max(gains_db)
    target_db = plateau_gain_db - 3.0

    for i in range(len(frequencies) - 1):
        g1, g2 = gains_db[i], gains_db[i + 1]
        if g1 <= target_db <= g2:
            f1, f2 = frequencies[i], frequencies[i + 1]
            # linear interpolation
            frac = (target_db - g1) / (g2 - g1)
            return f1 + frac * (f2 - f1)
    return None
