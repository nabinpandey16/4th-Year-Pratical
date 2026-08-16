# Frequency Response and Cutoff Frequency of an RC High-Pass Filter

Undergraduate physics laboratory practical (Experiment No. 2): measuring
the frequency response of a first-order series RC high-pass filter and
determining its lower cutoff frequency both theoretically and
experimentally, with full error propagation.

> Status: single lab session, one dataset, no repeated trials. This is a
> reproducible lab report, not a publication-scale study -- see
> [Limitations](#limitations) before using it as one.

## Overview

A first-order RC high-pass filter blocks low-frequency signals and
passes high-frequency signals above a characteristic "cutoff"
frequency. This experiment builds such a filter (R, C, and a load
resistor R_L), measures its output voltage across a range of input
frequencies (300 Hz - 10 kHz), and compares the measured cutoff
frequency against the value predicted by circuit theory.

## Research question / objective

1. Measure the gain of a series RC high-pass filter as a function of
   frequency.
2. Determine the lower cutoff (-3 dB) frequency `f_c` both
   experimentally (from the measured response curve) and theoretically
   (from component values).
3. Quantify the uncertainty in the theoretical `f_c` using standard
   error propagation from component tolerances, and compare it against
   the experimental value.

## Scientific background

For a series RC high-pass filter with a resistive load `R_L` (see
[docs/methodology.md](docs/methodology.md) for the full derivation):

```
Av(f) = Vo/Vi = R_L / sqrt((R + R_L)^2 + Xc(f)^2),   Xc(f) = 1/(2*pi*f*C)

f_c = 1 / (2*pi*(R + R_L)*C)
```

At `f_c`, the output voltage falls to `1/sqrt(2) ≈ 0.707` of its
maximum (plateau) value, equivalently a drop of 3 dB in gain, and the
output *power* drops to exactly half its maximum -- hence "-3 dB point"
and "half-power frequency."

## Methodology

1. Build the RC high-pass filter on a breadboard: `R = 1 kΩ` in series
   with `C = 0.01 µF`, output taken across `R_L = 10 kΩ` to ground.
2. Drive the circuit with an AC signal generator, sweeping frequency
   from 300 Hz to 10 kHz (20 points, denser near the expected cutoff).
3. Read input voltage `Vi` and output voltage `Vo` off the oscilloscope
   at each frequency (calibration: 1 small division = 0.2 V).
4. Compute voltage gain `Av = Vo/Vi` and gain in dB
   (`20*log10(Av)`) at each point.
5. Plot gain (dB) vs. frequency (log scale) and read the cutoff
   frequency as the point where gain falls 3 dB below the plateau.
6. Compute the theoretical cutoff frequency from component values, and
   propagate component tolerances to get its uncertainty.
7. Compare theoretical and experimental values.

## Data

- **Source:** manually recorded from an oscilloscope/AC signal
  generator during one lab session. Full documentation and known issues
  in [`data/raw/README.md`](data/raw/README.md).
- **File:** [`data/raw/observations.csv`](data/raw/observations.csv) --
  20 rows, columns `sn, frequency_hz, vin_v, vout_v`.
- **Derived data:** `data/processed/frequency_response.csv` (generated,
  not committed -- see `.gitignore`), adds `av_measured` and
  `gain_db_measured`.
- **Component values:** `R = 1 kΩ`, `R_L = 10 kΩ`, `C = 0.01 µF`
  (marked "103" on the capacitor). No independent verification of
  actual component values (e.g. with a multimeter/LCR meter) was
  recorded -- nominal/marked values were used directly.
- **Licensing:** this is original lab data, not third-party data; no
  external license applies. TODO: decide what license *you* want to
  release this dataset/repo under (see CITATION.cff and LICENSE).

## Analysis

Implemented in [`src/`](src/):

- `rc_filter.py` -- theoretical gain, dB conversion, theoretical
  cutoff frequency, error propagation, and experimental cutoff
  frequency (linear interpolation of the measured dB curve to the
  -3 dB point).
- `data_processing.py` -- loads raw CSV, computes `Av` and gain in dB.
- `analysis.py` -- computes theoretical `f_c` + uncertainty,
  experimental `f_c`, and percent error; writes
  `results/tables/frequency_response_summary.csv`.
- `visualization.py` -- plots measured points against the theoretical
  curve on a log-frequency axis, marking both cutoff frequencies.

## Results

Running the pipeline on the recorded data gives:

| Quantity | Value |
|---|---|
| `f_c` (theoretical) | 1446.9 Hz |
| Uncertainty in theoretical `f_c` (propagated from ±5% R, ±5% R_L, ±10% C) | ±159.1 Hz (≈11%) |
| `f_c` (experimental, interpolated from data) | 1213.0 Hz |
| Percent difference (theoretical vs. experimental) | 16.2% |

**Note on the experimental value:** interpolating the actual measured
dB values (rather than reading the hand-drawn graph by eye) puts the
experimental cutoff frequency at **~1213 Hz**, not the value visually
estimated during the original write-up. The 16.2% discrepancy is
*larger* than the ±11% propagated component-tolerance uncertainty,
meaning the two values do not fully agree within the stated error bars.
This is reported honestly rather than adjusted to "look better" -- see
[Limitations](#limitations) for likely causes (most plausibly: a single
un-repeated measurement per frequency, and/or stray/parasitic
capacitance in the breadboard setup that isn't captured by the R/C
nominal values).

## Visualizations

`results/figures/frequency_response.png` (regenerate with
`python run_all.py`):

- Blue curve: theoretical `Av(f)` in dB.
- Red points: your 20 measured data points.
- Dashed vertical lines: theoretical vs. experimental cutoff frequency.

The measured points sit systematically *below* the theoretical curve
across most of the swept range, not just near cutoff -- worth
investigating (see Limitations) rather than attributing solely to the
cutoff-frequency estimate.

## Reproducibility

```bash
git clone <repo-url>
cd rc-highpass-filter-response
python -m venv .venv && source .venv/bin/activate   # optional but recommended
pip install -r requirements.txt

python run_all.py          # runs the full pipeline: process -> analyze -> plot
python -m pytest tests/    # run unit tests on the physics functions

# or, interactively:
jupyter notebook notebooks/01_frequency_response_analysis.ipynb
```

Outputs land in `data/processed/`, `results/tables/`, and
`results/figures/` (all regenerated, not committed to version control).

## Repository structure

```
rc-highpass-filter-response/
│
├── README.md                    <- you are here
├── LICENSE                      <- TODO: add once you choose one
├── CITATION.cff                 <- citation metadata (needs your details)
├── .gitignore
├── requirements.txt
├── run_all.py                   <- single entry point to reproduce everything
│
├── data/
│   ├── raw/
│   │   ├── observations.csv     <- digitized notebook table (source of truth)
│   │   └── README.md            <- data documentation + known issues
│   └── processed/                <- generated, not committed
│
├── src/
│   ├── config.py                 <- component values, tolerances, file paths
│   ├── rc_filter.py               <- physics: gain, dB, cutoff freq, error propagation
│   ├── data_processing.py         <- raw CSV -> processed CSV
│   ├── analysis.py                <- cutoff frequency comparison
│   └── visualization.py           <- frequency response plot
│
├── notebooks/
│   └── 01_frequency_response_analysis.ipynb   <- interactive walkthrough of the analysis
│
├── results/
│   ├── figures/                   <- generated plots
│   └── tables/                    <- generated summary tables
│
├── docs/
│   └── methodology.md             <- full hand-derivation, typed up
│
└── tests/
    └── test_rc_filter.py          <- unit tests for the physics functions
```

**Why this structure and not the generic template:** there are no
Jupyter notebooks here (the original work was pen-and-paper plus a
single dataset, not exploratory notebook-driven analysis), so
`notebooks/` was dropped in favor of small, testable `.py` modules --
this also makes the whole pipeline runnable and testable, which
notebooks are not by default. A `docs/methodology.md` was kept because
the hand-derivation is genuinely worth preserving in full, not just
summarized in code comments.

## Limitations

- **Single measurement per frequency.** No repeated trials, so there is
  no way to estimate random measurement error directly from the data;
  only *component-tolerance* uncertainty is available for the
  theoretical value. The experimental `f_c` currently has **no
  uncertainty estimate at all.**
- **No independent component verification.** R, R_L, and C are used at
  their nominal/marked values; none were checked with a multimeter or
  LCR meter, so any manufacturing deviation beyond the assumed 5%/5%/10%
  tolerances would not be captured.
- **Oscilloscope reading precision.** Voltages were read manually off
  the screen using a stated calibration (1 division = 0.2 V), which has
  its own reading uncertainty not currently propagated into `Vin`/`Vout`
  (and therefore not into `Av` or the experimental `f_c`).
- **Uneven, sparse sampling near cutoff.** Only 3 points (900, 1000,
  1200 Hz) lie in the steep part of the curve just below the
  interpolated cutoff -- more points there would tighten the
  experimental estimate substantially.
- **Systematic offset between theory and data.** The measured curve
  sits below the theoretical curve across nearly the whole frequency
  range, not just at cutoff, which points to something not accounted
  for in the simple model (stray capacitance, probe loading, or a
  component value that differs from its marked/nominal value) rather
  than pure component tolerance alone.
- **One data transcription ambiguity** (Row 10, 1400 Hz) was resolved
  using the notebook's own computed gain value rather than the
  possibly-misread `Vo` figure -- flagged in `data/raw/README.md`.

## Future work

- Repeat each frequency point 3-5 times to get real (not just
  tolerance-based) uncertainty on `Vin`/`Vout` and hence on the
  experimental `f_c`.
- Measure actual R, R_L, C values with a multimeter/LCR meter instead
  of relying on nominal/marked values.
- Add more frequency points in the 900-1300 Hz window to pin down the
  experimental cutoff more precisely.
- Investigate the systematic below-theory offset (check for stray
  capacitance, oscilloscope probe loading, or a possibly under-value
  capacitor).
- Extend to the complementary low-pass configuration and/or a
  band-pass filter for comparison.

## Citation

See [`CITATION.cff`](CITATION.cff). Fields marked `TODO` need your
name, the repository URL, and a release date before this is usable as
a citable reference.

## References

- RC filter theory and decibel gain: standard undergraduate
  electronics/circuits textbook treatment (e.g. Boylestad,
  *Electronic Devices and Circuit Theory*, or Sedra & Smith,
  *Microelectronic Circuits*). `TODO: verify citation` -- pick the
  specific textbook/edition you actually used, if any, for the course.
- No external datasets were used; all data is original to this
  experiment.
- Software: Python, pandas, NumPy, Matplotlib (see
  [`requirements.txt`](requirements.txt)).
