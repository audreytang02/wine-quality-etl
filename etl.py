"""ETL pipeline for the UCI Wine Quality dataset."""

from pathlib import Path
from time import perf_counter

import pandas as pd


def extract(data_dir):
    """Read the red and white wine CSV files."""
    data_dir = Path(data_dir)

    red = pd.read_csv(
        data_dir / "winequality-red.csv", sep=";"
    )
    white = pd.read_csv(
        data_dir / "winequality-white.csv", sep=";"
    )

    return red, white


def transform(red, white):
    """Clean, combine, and summarize wine records."""
    red = red.copy()
    white = white.copy()

    # Standardize column names.
    for df in (red, white):
        df.columns = (
            df.columns.str.strip()
            .str.lower()
            .str.replace(" ", "_")
        )

    # Identify wine types and combine datasets.
    red["wine_type"] = "red"
    white["wine_type"] = "white"
    wines = pd.concat([red, white], ignore_index=True)

    records_read = len(wines)

    # Convert required fields to numeric values.
    wines["alcohol"] = pd.to_numeric(
        wines["alcohol"], errors="coerce"
    )
    wines["quality"] = pd.to_numeric(
        wines["quality"], errors="coerce"
    )

    # Reject missing or invalid alcohol and quality values.
    valid = (
        wines["alcohol"].between(0, 100, inclusive="right")
        & wines["quality"].between(0, 10)
        & (wines["quality"] % 1 == 0)
    )

    wines = wines.loc[valid].copy()
    records_rejected = records_read - len(wines)
    wines["quality"] = wines["quality"].astype(int)

    # Calculate average alcohol and counts by type and quality.
    summary = (
        wines.groupby(["wine_type", "quality"])
        .agg(
            average_alcohol=("alcohol", "mean"),
            wine_count=("alcohol", "size"),
        )
        .reset_index()
    )

    summary["average_alcohol"] = (
        summary["average_alcohol"].round(2)
    )

    return summary, records_rejected


def load(summary, output_path):
    """Save the transformed summary as a CSV file."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    summary.to_csv(output_path, index=False)


def run_pipeline(data_dir, output_path):
    """Execute all ETL stages and report run metrics."""
    start = perf_counter()

    red, white = extract(data_dir)
    records_read = len(red) + len(white)

    summary, records_rejected = transform(red, white)

    load(summary, output_path)

    elapsed = perf_counter() - start

    print("ETL pipeline completed successfully.")
    print(f"Records read: {records_read}")
    print(f"Records rejected: {records_rejected}")
    print(f"Records accepted: {records_read - records_rejected}")
    print(f"Summary records written: {len(summary)}")
    print(f"Elapsed time: {elapsed:.4f} seconds")
    print(f"Output saved to: {output_path}")

    return summary


if __name__ == "__main__":
    run_pipeline("data", "output/wine_summary.csv")
