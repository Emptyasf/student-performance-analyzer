"""
analysis.py
-----------
Pure calculation functions for student marks, grades, pass/fail status,
at-risk identification, class summaries, and rule-based suggestions.

Grade boundaries and pass criteria are defined as top-level constants
so they are easy to customize.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from modules.data_loader import SUBJECT_COLUMNS

# Easy-to-modify grading configuration
MAX_MARKS_PER_SUBJECT = 100
PASS_MARK_PER_SUBJECT = 40
AT_RISK_PERCENTAGE_THRESHOLD = 50.0

GRADE_BOUNDARIES = [
    (90.0, "A+"),
    (80.0, "A"),
    (70.0, "B"),
    (60.0, "C"),
    (50.0, "D"),
    (0.0, "F"),
]

GRADE_ORDER = ["A+", "A", "B", "C", "D", "F"]


def calculate_total_marks(marks: dict[str, float]) -> float:
    """Return the sum of marks across all subjects."""
    return round(float(sum(marks[subject] for subject in SUBJECT_COLUMNS)), 2)


def calculate_percentage(total_marks: float, num_subjects: int = len(SUBJECT_COLUMNS)) -> float:
    """Return percentage rounded to two decimals."""
    max_possible = num_subjects * MAX_MARKS_PER_SUBJECT
    if max_possible <= 0:
        return 0.0
    return round((float(total_marks) / max_possible) * 100.0, 2)


def classify_grade(percentage: float) -> str:
    """Classify a percentage into a letter grade using GRADE_BOUNDARIES."""
    for threshold, grade in GRADE_BOUNDARIES:
        if percentage >= threshold:
            return grade
    return "F"


def determine_pass_status(marks: dict[str, float]) -> bool:
    """Return True only if the student scores at least PASS_MARK_PER_SUBJECT in every subject."""
    return all(float(marks[subject]) >= PASS_MARK_PER_SUBJECT for subject in SUBJECT_COLUMNS)


def get_failed_subjects(marks: dict[str, float]) -> list[str]:
    """Return list of subject names where mark is below PASS_MARK_PER_SUBJECT."""
    return [
        subject for subject in SUBJECT_COLUMNS if float(marks[subject]) < PASS_MARK_PER_SUBJECT
    ]


def get_at_risk_reasons(marks: dict[str, float], percentage: float) -> list[str]:
    """
    Identify transparent, rule-based reasons why a student is flagged at risk.

    Rules:
    - Overall percentage below 50%.
    - Failed in one or more subjects (marks below 40).
    """
    reasons: list[str] = []
    if percentage < AT_RISK_PERCENTAGE_THRESHOLD:
        reasons.append(f"Overall percentage below {AT_RISK_PERCENTAGE_THRESHOLD:.0f}%")

    failed_subjects = get_failed_subjects(marks)
    if failed_subjects:
        readable = ", ".join(s.replace("_", " ") for s in failed_subjects)
        reasons.append(f"Below {PASS_MARK_PER_SUBJECT} in: {readable}")

    return reasons


def enrich_student_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute derived performance columns for every student record.

    Adds: Total_Marks, Percentage, Grade, Status, Failed_Subjects,
    Is_At_Risk, At_Risk_Reason, Strongest_Subject, Weakest_Subject.
    """
    if df.empty:
        return df.copy()

    enriched = df.copy()
    totals = []
    percentages = []
    grades = []
    statuses = []
    failed_lists = []
    at_risk_flags = []
    at_risk_reasons = []
    strongest_subjects = []
    weakest_subjects = []

    for _, row in enriched.iterrows():
        marks = {subject: float(row[subject]) for subject in SUBJECT_COLUMNS}
        total = calculate_total_marks(marks)
        pct = calculate_percentage(total)
        grade = classify_grade(pct)
        passed = determine_pass_status(marks)
        failed = get_failed_subjects(marks)
        reasons = get_at_risk_reasons(marks, pct)

        strongest = max(marks, key=marks.get)
        weakest = min(marks, key=marks.get)

        totals.append(total)
        percentages.append(pct)
        grades.append(grade)
        statuses.append("Pass" if passed else "Fail")
        failed_lists.append(", ".join(s.replace("_", " ") for s in failed) if failed else "None")
        at_risk_flags.append(len(reasons) > 0)
        at_risk_reasons.append("; ".join(reasons) if reasons else "None")
        strongest_subjects.append(strongest.replace("_", " "))
        weakest_subjects.append(weakest.replace("_", " "))

    enriched["Total_Marks"] = totals
    enriched["Percentage"] = percentages
    enriched["Grade"] = grades
    enriched["Status"] = statuses
    enriched["Failed_Subjects"] = failed_lists
    enriched["Is_At_Risk"] = at_risk_flags
    enriched["At_Risk_Reason"] = at_risk_reasons
    enriched["Strongest_Subject"] = strongest_subjects
    enriched["Weakest_Subject"] = weakest_subjects

    return enriched


def compute_class_kpis(enriched_df: pd.DataFrame) -> dict[str, float | int]:
    """Calculate dynamic overview KPIs for the current dataset."""
    if enriched_df.empty:
        return {
            "total_students": 0,
            "class_average": 0.0,
            "highest_percentage": 0.0,
            "lowest_percentage": 0.0,
            "students_at_risk": 0,
            "pass_rate": 0.0,
        }

    percentages = enriched_df["Percentage"].to_numpy(dtype=float)
    pass_count = int((enriched_df["Status"] == "Pass").sum())

    return {
        "total_students": int(len(enriched_df)),
        "class_average": round(float(np.mean(percentages)), 2),
        "highest_percentage": round(float(np.max(percentages)), 2),
        "lowest_percentage": round(float(np.min(percentages)), 2),
        "students_at_risk": int(enriched_df["Is_At_Risk"].sum()),
        "pass_rate": round((pass_count / len(enriched_df)) * 100.0, 2),
    }


def compute_subject_summary(enriched_df: pd.DataFrame) -> pd.DataFrame:
    """Compute average, median, min, max, and pass rate for every subject."""
    rows = []
    for subject in SUBJECT_COLUMNS:
        if enriched_df.empty:
            rows.append(
                {
                    "Subject": subject.replace("_", " "),
                    "Average": 0.0,
                    "Median": 0.0,
                    "Highest": 0.0,
                    "Lowest": 0.0,
                    "Pass_Rate": 0.0,
                }
            )
            continue

        values = enriched_df[subject].to_numpy(dtype=float)
        pass_rate = (np.sum(values >= PASS_MARK_PER_SUBJECT) / len(values)) * 100.0
        rows.append(
            {
                "Subject": subject.replace("_", " "),
                "Average": round(float(np.mean(values)), 2),
                "Median": round(float(np.median(values)), 2),
                "Highest": round(float(np.max(values)), 2),
                "Lowest": round(float(np.min(values)), 2),
                "Pass_Rate": round(float(pass_rate), 2),
            }
        )
    return pd.DataFrame(rows)


def generate_improvement_suggestions(student_row: pd.Series, class_subject_means: dict[str, float]) -> list[str]:
    """
    Generate transparent, rule-based study suggestions based on the student's
    weakest subjects and pass criteria. Not an AI prediction.
    """
    suggestions: list[str] = []
    marks = {subject: float(student_row[subject]) for subject in SUBJECT_COLUMNS}
    sorted_subjects = sorted(marks.items(), key=lambda item: item[1])

    failed = [s for s, m in sorted_subjects if m < PASS_MARK_PER_SUBJECT]
    if failed:
        for subject in failed:
            label = subject.replace("_", " ")
            gap = PASS_MARK_PER_SUBJECT - marks[subject]
            suggestions.append(
                f"{label} is below the pass mark ({marks[subject]:.0f}/{PASS_MARK_PER_SUBJECT}). "
                f"Prioritize foundational topics to gain at least {gap:.0f} marks."
            )

    for subject, mark in sorted_subjects[:2]:
        label = subject.replace("_", " ")
        class_avg = class_subject_means.get(subject, 0.0)
        if mark < PASS_MARK_PER_SUBJECT:
            continue
        if mark < class_avg - 5:
            suggestions.append(
                f"{label} ({mark:.0f}) is {class_avg - mark:.1f} marks below the class average "
                f"({class_avg:.1f}). Schedule targeted practice sets on weak chapters."
            )
        elif mark < 70:
            suggestions.append(
                f"{label} ({mark:.0f}) has clear room for growth. Review past exam mistakes "
                "and complete timed weekly drills."
            )

    if not suggestions:
        strongest = sorted_subjects[-1][0].replace("_", " ")
        suggestions.append(
            f"Consistent performance across all subjects, led by {strongest} "
            f"({sorted_subjects[-1][1]:.0f}). Maintain regular revision and explore advanced problems."
        )

    return suggestions
