"""
student_manager.py
------------------
Helper functions for adding, updating, deleting, searching, and filtering
student records stored inside Streamlit session state.
"""

from __future__ import annotations

import pandas as pd

from modules.data_loader import REQUIRED_COLUMNS, SUBJECT_COLUMNS


def add_student(df: pd.DataFrame, record: dict) -> pd.DataFrame:
    """Append a validated student dictionary to the dataframe."""
    clean_record = {
        "Student_ID": str(record["Student_ID"]).strip(),
        "Student_Name": str(record["Student_Name"]).strip(),
    }
    for subject in SUBJECT_COLUMNS:
        clean_record[subject] = round(float(record[subject]), 2)

    new_row = pd.DataFrame([clean_record], columns=REQUIRED_COLUMNS)
    return pd.concat([df[REQUIRED_COLUMNS], new_row], ignore_index=True)


def update_student(df: pd.DataFrame, original_id: str, updated_record: dict) -> pd.DataFrame:
    """Update an existing student record matched by original_id."""
    updated_df = df[REQUIRED_COLUMNS].copy()
    mask = updated_df["Student_ID"] == original_id
    if not mask.any():
        return updated_df

    updated_df.loc[mask, "Student_ID"] = str(updated_record["Student_ID"]).strip()
    updated_df.loc[mask, "Student_Name"] = str(updated_record["Student_Name"]).strip()
    for subject in SUBJECT_COLUMNS:
        updated_df.loc[mask, subject] = round(float(updated_record[subject]), 2)

    return updated_df.reset_index(drop=True)


def delete_student(df: pd.DataFrame, student_id: str) -> pd.DataFrame:
    """Delete a student record by Student_ID."""
    filtered = df[df["Student_ID"] != student_id][REQUIRED_COLUMNS]
    return filtered.reset_index(drop=True)


def search_and_filter_students(
    enriched_df: pd.DataFrame,
    search_query: str = "",
    subject_filter: str = "All",
    min_mark: float = 0.0,
    status_filter: str = "All",
    sort_by: str = "Percentage",
    ascending: bool = False,
) -> pd.DataFrame:
    """Filter and sort student records cleanly for the Records table."""
    result = enriched_df.copy()
    if result.empty:
        return result

    query = search_query.strip().lower()
    if query:
        mask = result["Student_ID"].str.lower().str.contains(query, na=False) | result[
            "Student_Name"
        ].str.lower().str.contains(query, na=False)
        result = result[mask]

    if subject_filter in SUBJECT_COLUMNS and min_mark > 0:
        result = result[result[subject_filter] >= min_mark]

    if status_filter == "Pass":
        result = result[result["Status"] == "Pass"]
    elif status_filter == "Fail":
        result = result[result["Status"] == "Fail"]
    elif status_filter == "At Risk":
        result = result[result["Is_At_Risk"]]

    if sort_by in result.columns:
        result = result.sort_values(by=sort_by, ascending=ascending, kind="mergesort")

    return result.reset_index(drop=True)
