"""
data_loader.py
--------------
Handles loading, cleaning, and validating student marks CSV files.

All validation rules are explicit and return structured error messages
so the dashboard never crashes on invalid user input.
"""

from __future__ import annotations

from pathlib import Path
from typing import BinaryIO, Tuple

import pandas as pd

SUBJECT_COLUMNS = [
    "Mathematics",
    "Physics",
    "Chemistry",
    "Biology",
    "Computer_Science",
]

REQUIRED_COLUMNS = ["Student_ID", "Student_Name", *SUBJECT_COLUMNS]

MIN_MARK = 0
MAX_MARK = 100

SAMPLE_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_students.csv"


def load_sample_data() -> Tuple[pd.DataFrame, list[str]]:
    """Load the bundled fictional sample dataset."""
    if not SAMPLE_DATA_PATH.exists():
        return pd.DataFrame(columns=REQUIRED_COLUMNS), [
            f"Sample dataset file not found at {SAMPLE_DATA_PATH}."
        ]
    return load_and_validate_csv(SAMPLE_DATA_PATH)


def load_and_validate_csv(source: Path | str | BinaryIO) -> Tuple[pd.DataFrame, list[str]]:
    """
    Read a CSV file or uploaded file-like object and validate every row.

    Returns:
        (validated_dataframe, list_of_error_messages)
    """
    errors: list[str] = []

    try:
        df = pd.read_csv(source)
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=REQUIRED_COLUMNS), [
            "The uploaded CSV file is empty. Please upload a file with student records."
        ]
    except Exception as exc:
        return pd.DataFrame(columns=REQUIRED_COLUMNS), [
            f"Could not read the CSV file. Ensure it is valid UTF-8 CSV format ({exc})."
        ]

    # Normalize surrounding whitespace in column names.
    df.columns = [str(col).strip() for col in df.columns]

    if df.empty:
        return pd.DataFrame(columns=REQUIRED_COLUMNS), [
            "The CSV file contains headers but no student rows."
        ]

    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_columns:
        return pd.DataFrame(columns=REQUIRED_COLUMNS), [
            "Missing required columns: "
            + ", ".join(missing_columns)
            + ". Expected columns: "
            + ", ".join(REQUIRED_COLUMNS)
            + "."
        ]

    # Keep only expected columns in standard order.
    df = df[REQUIRED_COLUMNS].copy()

    # Validate Student_ID and Student_Name.
    df["Student_ID"] = df["Student_ID"].astype(str).str.strip()
    df["Student_Name"] = df["Student_Name"].astype(str).str.strip()

    empty_id_rows = df.index[df["Student_ID"].isin(["", "nan", "None"])].tolist()
    if empty_id_rows:
        errors.append(
            f"Missing Student_ID in row(s): {', '.join(str(i + 2) for i in empty_id_rows)}."
        )

    empty_name_rows = df.index[df["Student_Name"].isin(["", "nan", "None"])].tolist()
    if empty_name_rows:
        errors.append(
            f"Missing Student_Name in row(s): {', '.join(str(i + 2) for i in empty_name_rows)}."
        )

    duplicates = df[df.duplicated(subset=["Student_ID"], keep=False)]["Student_ID"].unique().tolist()
    if duplicates:
        errors.append(
            f"Duplicate Student_ID(s) found: {', '.join(duplicates)}. Each student ID must be unique."
        )

    # Validate subject marks: must be present, numeric, and within 0-100.
    for subject in SUBJECT_COLUMNS:
        raw_series = df[subject]
        if raw_series.isna().any():
            missing_rows = df.index[raw_series.isna()].tolist()
            errors.append(
                f"Missing marks in {subject} at row(s): "
                + ", ".join(str(i + 2) for i in missing_rows)
                + "."
            )
            continue

        numeric_series = pd.to_numeric(raw_series, errors="coerce")
        invalid_type_rows = df.index[numeric_series.isna()].tolist()
        if invalid_type_rows:
            errors.append(
                f"Non-numeric mark in {subject} at row(s): "
                + ", ".join(str(i + 2) for i in invalid_type_rows)
                + "."
            )
            continue

        out_of_range = df.index[
            (numeric_series < MIN_MARK) | (numeric_series > MAX_MARK)
        ].tolist()
        if out_of_range:
            errors.append(
                f"Marks out of range ({MIN_MARK}-{MAX_MARK}) in {subject} at row(s): "
                + ", ".join(str(i + 2) for i in out_of_range)
                + "."
            )
            continue

        df[subject] = numeric_series.astype(float).round(2)

    if errors:
        return pd.DataFrame(columns=REQUIRED_COLUMNS), errors

    return df.reset_index(drop=True), []


def validate_single_student_record(
    student_id: str,
    student_name: str,
    marks: dict[str, float | int | str],
    existing_ids: set[str] | None = None,
) -> list[str]:
    """Validate one student entry before adding or updating a record."""
    errors: list[str] = []
    clean_id = str(student_id).strip()
    clean_name = str(student_name).strip()

    if not clean_id:
        errors.append("Student ID is required.")
    elif existing_ids and clean_id.lower() in {eid.lower() for eid in existing_ids}:
        errors.append(f"Student ID '{clean_id}' already exists.")

    if not clean_name:
        errors.append("Student Name is required.")

    for subject in SUBJECT_COLUMNS:
        if subject not in marks or marks[subject] is None or str(marks[subject]).strip() == "":
            errors.append(f"{subject.replace('_', ' ')} mark is required.")
            continue
        try:
            value = float(marks[subject])
        except (TypeError, ValueError):
            errors.append(f"{subject.replace('_', ' ')} mark must be a valid number.")
            continue
        if value < MIN_MARK or value > MAX_MARK:
            errors.append(
                f"{subject.replace('_', ' ')} mark must be between {MIN_MARK} and {MAX_MARK}."
            )

    return errors
