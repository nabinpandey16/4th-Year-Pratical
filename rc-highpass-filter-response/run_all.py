"""
Run the full analysis pipeline end to end:
raw data -> processed data -> results table -> figure.

Usage:
    python run_all.py
"""

from src import data_processing, analysis, visualization


def main() -> None:
    print("Step 1/3: processing raw observations...")
    df_raw = data_processing.load_raw_observations()
    df_processed = data_processing.compute_derived_quantities(df_raw)
    data_processing.save_processed(df_processed)

    print("Step 2/3: running cutoff-frequency analysis...")
    results = analysis.run_analysis()
    analysis.save_results_table(results)
    for key, value in results.items():
        print(f"  {key}: {value}")

    print("Step 3/3: generating figure...")
    visualization.make_plot()

    print("Done. See results/figures/ and results/tables/.")


if __name__ == "__main__":
    main()
