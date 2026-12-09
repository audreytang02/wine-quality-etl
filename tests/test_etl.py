"""Automated tests for the Wine Quality ETL pipeline."""

import pandas as pd

from etl import extract, transform, load, run_pipeline


def create_sample_files(tmp_path):
    """Create small, repeatable input CSV files."""
    (tmp_path / "winequality-red.csv").write_text(
        "alcohol;quality\n"
        "10;5\n"
        "12;5\n"
    )

    (tmp_path / "winequality-white.csv").write_text(
        "alcohol;quality\n"
        "9;6\n"
        "11;6\n"
    )


def test_extract(tmp_path):
    """Verify that both CSV files are extracted correctly."""
    create_sample_files(tmp_path)

    red, white = extract(tmp_path)

    assert len(red) == 2
    assert len(white) == 2
    assert list(red.columns) == ["alcohol", "quality"]
    assert red.iloc[0]["alcohol"] == 10
    assert white.iloc[0]["quality"] == 6


def test_transform():
    """Verify grouped averages, wine types, and counts."""
    red = pd.DataFrame({
        "Alcohol": [10, 12],
        "Quality": [5, 5],
    })

    white = pd.DataFrame({
        "Alcohol": [9, 11],
        "Quality": [6, 6],
    })

    summary, rejected = transform(red, white)

    expected = pd.DataFrame({
        "wine_type": ["red", "white"],
        "quality": [5, 6],
        "average_alcohol": [11.0, 10.0],
        "wine_count": [2, 2],
    })

    pd.testing.assert_frame_equal(
        summary, expected, check_dtype=False
    )
    assert rejected == 0


def test_invalid_or_missing_data():
    """Verify rejection of missing and invalid values."""
    red = pd.DataFrame({
        "alcohol": [10, None, "invalid", -1, 101, 12, 11],
        "quality": [5, 5, 5, 5, 5, 11, 5.5],
    })

    white = pd.DataFrame({
        "alcohol": [9],
        "quality": [6],
    })

    summary, rejected = transform(red, white)

    assert rejected == 6
    assert summary["wine_count"].sum() == 2
    assert summary["average_alcohol"].tolist() == [10.0, 9.0]


def test_load(tmp_path):
    """Verify that the saved CSV contains expected values."""
    summary = pd.DataFrame({
        "wine_type": ["red"],
        "quality": [5],
        "average_alcohol": [11.0],
        "wine_count": [2],
    })

    output_path = tmp_path / "output" / "summary.csv"
    load(summary, output_path)

    assert output_path.exists()

    saved = pd.read_csv(output_path)

    pd.testing.assert_frame_equal(
        saved, summary, check_dtype=False
    )


def test_complete_pipeline(tmp_path):
    """Verify extraction through loading on fixed inputs."""
    create_sample_files(tmp_path)

    output_path = tmp_path / "output" / "wine_summary.csv"

    run_pipeline(tmp_path, output_path)

    assert output_path.exists()

    result = pd.read_csv(output_path)

    expected = pd.DataFrame({
        "wine_type": ["red", "white"],
        "quality": [5, 6],
        "average_alcohol": [11.0, 10.0],
        "wine_count": [2, 2],
    })

    pd.testing.assert_frame_equal(
        result, expected, check_dtype=False
    )
