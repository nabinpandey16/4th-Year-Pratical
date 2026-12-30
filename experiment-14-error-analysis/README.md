# Experiment 14 — Error Analysis

B.Sc. Fourth Year Physics practical, Tri-Chandra Multiple Campus, Tribhuvan University.

This experiment analyzes refractive-index readings from Experiment 5 (sugar solution, hollow prism and spectrometer).

## Files

- [Notebook](notebooks/experiment_14_error_analysis.ipynb): calculations, statistical diagnostics, plots and interpretation.
- [Raw observations](data/refractive_index_observations.csv): 20 reported measurements (five for each of four concentrations); no observations dropped or changed.
- [Requirements](requirements.txt): Python packages.

## Reproduce

From this directory, using Python 3.12:

```bash
python -m pip install -r requirements.txt
jupyter notebook notebooks/experiment_14_error_analysis.ipynb
```

Run all cells. The notebook resolves the CSV relative to the experiment directory. All six Python code cells were executed sequentially in a fresh Python process (Python 3.12.16); their actual text outputs and plot are embedded in the notebook.

## Data provenance

Transcribed from the original report, `Lab_Report_Experiment_14_Error_Analysis.pdf`, Section 3 (pages 5–6).

- `concentration_fraction`: concentration as a fraction, e.g. 0.20 = 20%.
- `reading`: within-concentration reading number (1–5).
- `refractive_index`: dimensionless measured refractive index.

Input PDF SHA-256: `2de7250e8a121ad560743a5c3b939808fa6c4eb207468fcbb99d722c13528671`.
CSV SHA-256: `24bbbadcc9771b5f7c19e39fe6f8f92d7d929738008d5b33173fe92ccb21a6b6`.

## Results

The unweighted least-squares fit of the four group means is **μ = 0.238017x + 1.334921**, with R² = 0.991129. The report's standardized residual sum is 4.155999. The notebook also includes weighted-fit sensitivity and a two-way additive ANOVA, including the significant nominal reading-number effect.

These are in-sample empirical fit diagnostics, not independent theoretical validation. The reading-number pattern suggests possible systematic drift; instrument uncertainty, temperature and concentration-preparation uncertainty are not available.

ChatGPT assisted with preparing the notebook. All raw values come from the original experiment report.
