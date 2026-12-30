# Experiment 03 — Temperature dependence of resistance of a semiconductor

**Nabin Pandey | B.Sc. Fourth Year Physics | Tri-Chandra Multiple Campus, Tribhuvan University**

The aim is to study the temperature dependence of resistance, estimate the effective energy gap of an NTC thermistor, and perform uncertainty analysis by the best-fit method. This folder contains a computational reanalysis of the original practical report, with all recorded readings retained.

## Practical report and reproducible analysis

- [Rewritten practical report (PDF)](report/thermistor_report.pdf) — objective, apparatus, theory, setup schematic, procedure, all readings and calculation tables, figures, error analysis, interpretation, conclusion and precautions.
- [Executed Jupyter notebook](notebooks/experiment_03_thermistor.ipynb) — Python analysis, actual outputs, plots and interpretation.
- [Raw heating and cooling readings](data/thermistor_observations.csv) — 24 paired observations from 21°C to 90°C.
- [Derived observations](data/derived_observations.csv), [heating calculations](data/heating_calculations.csv), [cooling calculations](data/cooling_calculations.csv), [mean calculations](data/mean_calculations.csv) and [fit summary](data/fit_summary.csv).
- [Analysis code](analysis.py), [report generator](build_report.py), [notebook generator](build_notebook.py), [requirements](requirements.txt).

## Results

| Data set | Slope ± SE (K) | Effective gap ± fit SE (eV) | R² |
|---|---:|---:|---:|
| Heating | −3114.06 ± 82.94 | 0.5367 ± 0.0143 | 0.9846 |
| Cooling | −2529.52 ± 62.10 | 0.4359 ± 0.0107 | 0.9869 |
| Mean resistance | −2844.91 ± 39.42 | 0.4903 ± 0.0068 | 0.9958 |

![Resistance versus temperature](figures/01_resistance_temperature.svg)

The resistance decreases as temperature increases, confirming NTC behavior. The endpoint temperature coefficient is −0.01210 per °C. With the simplified activated-conduction relation, the mean-resistance fit gives **0.4903 ± 0.0068 eV** (one regression standard error).

![Mean resistance fit and residuals](figures/04_mean_fit.svg)

The heating/cooling estimates differ by 0.1007 eV, with a half-difference of 0.0504 eV. This is a cycle-to-cycle sensitivity measure, not a calibrated standard uncertainty. The effective gap is model-dependent; it is not necessarily the intrinsic optical band gap. The data suggest thermal lag, but do not independently establish its cause. Instrument accuracy and repeat-cycle data are unavailable.

Other figures: [setup](figures/00_setup.svg), [heating fit](figures/02_heating_fit.svg), [cooling fit](figures/03_cooling_fit.svg), [cycle difference](figures/05_cycle_difference.svg). Vector PDF versions are also in the figures directory.

## Reproduce

From this folder:

    python -m pip install -r requirements.txt
    python analysis.py
    python build_report.py
    jupyter notebook notebooks/experiment_03_thermistor.ipynb

Run the notebook cells in order. Alternatively, `python build_notebook.py` regenerates the notebook with actual sequentially executed code outputs, with no Jupyter server needed. For the report, use DejaVu Sans (installed on most Linux distributions); ReportLab's bundled Vera is the fallback.

Validated with Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, matplotlib 3.10.8 and ReportLab 4.4.10. The independent SciPy linear regression agrees with the calculated least-squares slope and slope SE for all three datasets.

## Data provenance

All observations were transcribed from the Experiment 03 practical report (`DOC-20261207-WA0001.pdf`, page 3) and each calculated mean was independently checked against the source. No observation is changed or excluded. The report notes heating up to 96°C but no observed resistances were provided at 93°C and 96°C. Resistance units are preserved as reported (Ω).

- Input PDF SHA-256: `c3da4cee3e434c1ab210047d199d21aae81dda4e2b4de37e4907e0650611fd2b`.
- Raw CSV SHA-256: `08b33d7541ac4ff68246c738c19cfb13b29c2fdc38e5be7856e17a2fe01e74fc`.

I used ChatGPT to help prepare the analysis, figures and report. The observations are taken from the original practical report; this work focuses on computational reanalysis rather than collecting new measurements.
