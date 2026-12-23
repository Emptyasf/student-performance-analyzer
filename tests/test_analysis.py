"""
test_analysis.py
----------------
Unit tests for core calculation, grading, pass/fail, at-risk rules,
and validation helpers.

Run with:
    python -m unittest discover -s tests -v
"""

import unittest

from modules.analysis import (
    calculate_percentage,
    calculate_total_marks,
    classify_grade,
    determine_pass_status,
    get_at_risk_reasons,
)
from modules.data_loader import validate_single_student_record


class TestStudentPerformanceAnalysis(unittest.TestCase):
    def test_total_marks_calculation(self):
        marks = {
            "Mathematics": 80,
            "Physics": 75,
            "Chemistry": 85,
            "Biology": 90,
            "Computer_Science": 95,
        }
        self.assertEqual(calculate_total_marks(marks), 425.0)

    def test_percentage_calculation(self):
        self.assertEqual(calculate_percentage(425.0, 5), 85.0)
        self.assertEqual(calculate_percentage(0.0, 5), 0.0)
        self.assertEqual(calculate_percentage(500.0, 5), 100.0)

    def test_grade_classification(self):
        self.assertEqual(classify_grade(95.0), "A+")
        self.assertEqual(classify_grade(90.0), "A+")
        self.assertEqual(classify_grade(89.99), "A")
        self.assertEqual(classify_grade(80.0), "A")
        self.assertEqual(classify_grade(74.5), "B")
        self.assertEqual(classify_grade(65.0), "C")
        self.assertEqual(classify_grade(50.0), "D")
        self.assertEqual(classify_grade(49.99), "F")

    def test_pass_fail_calculation(self):
        passing_marks = {
            "Mathematics": 40,
            "Physics": 55,
            "Chemistry": 60,
            "Biology": 42,
            "Computer_Science": 70,
        }
        failing_marks = {
            "Mathematics": 85,
            "Physics": 39,
            "Chemistry": 80,
            "Biology": 78,
            "Computer_Science": 92,
        }
        self.assertTrue(determine_pass_status(passing_marks))
        self.assertFalse(determine_pass_status(failing_marks))

    def test_at_risk_identification(self):
        low_pct_marks = {
            "Mathematics": 45,
            "Physics": 42,
            "Chemistry": 48,
            "Biology": 44,
            "Computer_Science": 49,
        }
        reasons_low = get_at_risk_reasons(low_pct_marks, 45.6)
        self.assertTrue(any("below 50%" in r for r in reasons_low))

        single_fail_marks = {
            "Mathematics": 75,
            "Physics": 34,
            "Chemistry": 72,
            "Biology": 68,
            "Computer_Science": 80,
        }
        reasons_fail = get_at_risk_reasons(single_fail_marks, 65.8)
        self.assertTrue(any("Physics" in r for r in reasons_fail))

        safe_marks = {
            "Mathematics": 70,
            "Physics": 72,
            "Chemistry": 68,
            "Biology": 74,
            "Computer_Science": 76,
        }
        self.assertEqual(get_at_risk_reasons(safe_marks, 72.0), [])

    def test_invalid_marks_validation(self):
        errors = validate_single_student_record(
            "STU999",
            "Test Student",
            {
                "Mathematics": 105,
                "Physics": -5,
                "Chemistry": "abc",
                "Biology": 70,
                "Computer_Science": 80,
            },
            existing_ids={"STU001"},
        )
        self.assertEqual(len(errors), 3)

        dup_errors = validate_single_student_record(
            "STU001",
            "Duplicate ID Student",
            {
                "Mathematics": 70,
                "Physics": 70,
                "Chemistry": 70,
                "Biology": 70,
                "Computer_Science": 70,
            },
            existing_ids={"STU001"},
        )
        self.assertTrue(any("already exists" in e for e in dup_errors))


if __name__ == "__main__":
    unittest.main()
