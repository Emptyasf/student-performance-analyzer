"""
report_generator.py
-------------------
Builds clean downloadable CSV and formatted text/Markdown reports
for individual students, full datasets, and class summaries.
"""

from __future__ import annotations

import pandas as pd

from modules.analysis import MAX_MARKS_PER_SUBJECT, compute_class_kpis, compute_subject_summary
from modules.data_loader import SUBJECT_COLUMNS


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Convert any pandas DataFrame to UTF-8 CSV bytes for download."""
    return df.to_csv(index=False).encode("utf-8")


def build_class_summary_markdown(enriched_df: pd.DataFrame, academic_year: str) -> str:
    """Generate a clean Markdown summary report for the entire class."""
    kpis = compute_class_kpis(enriched_df)
    subject_df = compute_subject_summary(enriched_df)
    at_risk_df = enriched_df[enriched_df["Is_At_Risk"]]

    lines = [
        "# Class Performance Summary Report",
        "",
        f"**Academic Year:** {academic_year}",
        f"**Total Students:** {kpis['total_students']}",
        f"**Class Average:** {kpis['class_average']:.2f}%",
        f"**Highest Percentage:** {kpis['highest_percentage']:.2f}%",
        f"**Lowest Percentage:** {kpis['lowest_percentage']:.2f}%",
        f"**Pass Rate:** {kpis['pass_rate']:.2f}%",
        f"**Students At Risk:** {kpis['students_at_risk']}",
        "",
        "## Subject-wise Statistics",
        "",
        "| Subject | Average | Median | Highest | Lowest | Pass Rate |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]

    for _, row in subject_df.iterrows():
        lines.append(
            f"| {row['Subject']} | {row['Average']:.2f} | {row['Median']:.2f} | "
            f"{row['Highest']:.2f} | {row['Lowest']:.2f} | {row['Pass_Rate']:.1f}% |"
        )

    lines.extend(["", "## Students Flagged At Risk", ""])
    if at_risk_df.empty:
        lines.append("No students currently meet the at-risk criteria.")
    else:
        lines.append("| Student ID | Student Name | Percentage | Reason |")
        lines.append("| --- | --- | ---: | --- |")
        for _, row in at_risk_df.iterrows():
            lines.append(
                f"| {row['Student_ID']} | {row['Student_Name']} | "
                f"{row['Percentage']:.2f}% | {row['At_Risk_Reason']} |"
            )

    return "\n".join(lines) + "\n"


def build_individual_student_report(
    student_row: pd.Series,
    class_means: dict[str, float],
    suggestions: list[str],
    academic_year: str,
) -> str:
    """Generate a professionally formatted individual student performance report."""
    max_total = len(SUBJECT_COLUMNS) * MAX_MARKS_PER_SUBJECT

    lines = [
        "# Individual Student Performance Report",
        "",
        f"**Academic Year:** {academic_year}",
        f"**Student ID:** {student_row['Student_ID']}",
        f"**Student Name:** {student_row['Student_Name']}",
        f"**Total Marks:** {student_row['Total_Marks']:.0f} / {max_total}",
        f"**Overall Percentage:** {student_row['Percentage']:.2f}%",
        f"**Grade:** {student_row['Grade']}",
        f"**Status:** {student_row['Status']}",
        f"**Strongest Subject:** {student_row['Strongest_Subject']}",
        f"**Weakest Subject:** {student_row['Weakest_Subject']}",
        "",
        "## Subject-wise Breakdown",
        "",
        "| Subject | Marks | Class Avg | Difference |",
        "| --- | ---: | ---: | ---: |",
    ]

    for subject in SUBJECT_COLUMNS:
        mark = float(student_row[subject])
        avg = float(class_means.get(subject, 0.0))
        diff = mark - avg
        sign = "+" if diff >= 0 else ""
        lines.append(
            f"| {subject.replace('_', ' ')} | {mark:.0f} | {avg:.1f} | {sign}{diff:.1f} |"
        )

    lines.extend(["", "## Performance Comments & Improvement Suggestions", ""])
    lines.append(
        "_Note: Suggestions below are rule-based based on subject marks and class averages._"
    )
    lines.append("")
    for idx, suggestion in enumerate(suggestions, start=1):
        lines.append(f"{idx}. {suggestion}")

    return "\n".join(lines) + "\n"
