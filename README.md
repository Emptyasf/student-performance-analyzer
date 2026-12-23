# Student Performance Analyzer

A minimalist, dark-themed academic analytics dashboard built with **Python**, **Streamlit**, **Pandas**, **NumPy**, and **Plotly**.

Upload student marks CSV files, validate records safely, track class KPIs, inspect individual student radar profiles, identify at-risk learners with transparent rule-based logic, and export structured reports.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.38%2B-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Interactive-3F4F75?logo=plotly&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-7C8CFF)

## Problem Statement

Teachers, students, and academic coordinators often manage marks inside raw spreadsheets that make it difficult to spot class-wide trends, compare subjects fairly, or identify students who need early academic support. Manual calculations are also prone to formatting errors and missed subject failures.

## Features

- **Dashboard Overview**: Live KPIs (Total Students, Class Average, Highest/Lowest Percentage, Students At Risk) and 5 interactive Plotly charts.
- **Student Data Management**: CSV upload with strict validation, downloadable sample dataset, live search, subject/status filters, sorting, and add/edit/delete workflows with deletion confirmation.
- **Performance Calculations**: Configurable total marks, percentage, letter grades (`A+` through `F`), and subject-level pass/fail status (`>= 40` in every subject).
- **At-Risk Identification**: Separate table flagging students scoring below 50% overall or below 40 in any subject, showing explicit rule-based reasons.
- **Individual Student Analysis**: Radar chart comparing each student against the class average, strongest/weakest subjects, and transparent rule-based study suggestions.
- **Reports & Export**: Download complete processed CSVs, class summary Markdown reports, and individual student performance reports.

## Technologies Used

- Python 3.11+
- Streamlit
- Pandas & NumPy
- Plotly
- CSV storage & export
- Python `unittest`

## Application Screenshots

Add screenshots captured from your local run into `assets/` and link them here:

- `Overview` dashboard view
- `Student Records` management view
- `Individual Student Analysis` radar view

## Folder Structure

```text
student-performance-analyzer/
├── app.py
├── data/
│   └── sample_students.csv
├── modules/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── analysis.py
│   ├── visualizations.py
│   ├── student_manager.py
│   └── report_generator.py
├── assets/
│   └── logo.png
├── tests/
│   └── test_analysis.py
├── requirements.txt
├── README.md
├── .gitignore
└── LICENSE
```

## Installation

```bash
git clone https://github.com/your-username/student-performance-analyzer.git
cd student-performance-analyzer
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Running the Application

```bash
streamlit run app.py
```

## Running Unit Tests

```bash
python -m unittest discover -s tests -v
```

## Sample Dataset Details

`data/sample_students.csv` contains **24 fictional student records** (`STU001`–`STU024`) across five subjects:
`Mathematics`, `Physics`, `Chemistry`, `Biology`, and `Computer_Science`.

The dataset intentionally includes:
- High-performing students (`A+` / `A`)
- Average-performing students (`B` / `C`)
- Borderline students failing a single subject despite scoring above 50% overall
- Students scoring below 50% overall

## Example Output

Exported individual reports include student details, total marks out of 500, percentage, letter grade, pass/fail status, subject comparison against the class average, and rule-based study suggestions.

## What I Learned

- Structuring a multi-module Python project cleanly around Streamlit session state.
- Designing strict CSV and form validation so invalid inputs fail gracefully.
- Separating pure calculation logic from UI code to make unit testing straightforward.
- Styling interactive Plotly visualizations for a cohesive dark SaaS layout.

## Future Improvements

- Multi-semester trend comparison across academic years.
- PDF report export using a lightweight Python report library.
- Optional custom subject weighting and configurable maximum marks per subject.

## Author

First-Year B.Tech Artificial Intelligence & Data Science student portfolio project.
