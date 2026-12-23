"""
Student Performance Analyzer — Streamlit Application
----------------------------------------------------
A minimalist, dark-themed academic analytics dashboard built with Python,
Streamlit, Pandas, NumPy, and Plotly.

Run locally with:
    pip install -r requirements.txt
    streamlit run app.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from modules.analysis import (
    AT_RISK_PERCENTAGE_THRESHOLD,
    PASS_MARK_PER_SUBJECT,
    compute_class_kpis,
    compute_subject_summary,
    enrich_student_dataframe,
    generate_improvement_suggestions,
)
from modules.data_loader import (
    REQUIRED_COLUMNS,
    SUBJECT_COLUMNS,
    load_and_validate_csv,
    load_sample_data,
    validate_single_student_record,
)
from modules.report_generator import (
    build_class_summary_markdown,
    build_individual_student_report,
    dataframe_to_csv_bytes,
)
from modules.student_manager import (
    add_student,
    delete_student,
    search_and_filter_students,
    update_student,
)
from modules.visualizations import (
    create_grade_donut_chart,
    create_performance_histogram,
    create_student_radar_chart,
    create_subject_average_bar,
    create_subject_comparison_grouped,
    create_top_students_bar,
)

LOGO_PATH = Path(__file__).resolve().parent / "assets" / "logo.png"

st.set_page_config(
    page_title="Student Performance Analyzer",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else None,
    layout="wide",
    initial_sidebar_state="expanded",
)

# Minimalist dark SaaS styling inspired by Linear, Notion, and Vercel
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    .stApp {
        background-color: #0B0C0F;
        color: #F4F5F7;
    }
    section[data-testid="stSidebar"] {
        background-color: #111318;
        border-right: 1px solid #22252E;
    }
    .metric-card {
        background-color: #14161C;
        border: 1px solid #22252E;
        border-radius: 10px;
        padding: 16px 18px;
    }
    .metric-label {
        font-size: 12px;
        color: #9CA3AF;
        margin-bottom: 6px;
    }
    .metric-value {
        font-family: 'JetBrains Mono', monospace;
        font-size: 24px;
        font-weight: 600;
        color: #F4F5F7;
        font-variant-numeric: tabular-nums;
    }
    .metric-sub {
        font-size: 11px;
        color: #6B7280;
        margin-top: 4px;
    }
    .section-card {
        background-color: #14161C;
        border: 1px solid #22252E;
        border-radius: 10px;
        padding: 16px;
        margin-bottom: 16px;
    }
    .page-header {
        border-bottom: 1px solid #22252E;
        padding-bottom: 14px;
        margin-bottom: 20px;
    }
    .header-meta {
        font-size: 12px;
        color: #9CA3AF;
    }
    div.stButton > button[kind="primary"] {
        background-color: #7C8CFF;
        color: #0B0C0F;
        border: none;
        font-weight: 600;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #6B7BF0;
        color: #0B0C0F;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def init_session_state() -> None:
    """Initialize session state with the bundled fictional sample dataset."""
    if "student_df" not in st.session_state:
        sample_df, errors = load_sample_data()
        if not errors:
            st.session_state.student_df = sample_df
            st.session_state.dataset_source = "Sample dataset (fictional)"
        else:
            st.session_state.student_df = pd.DataFrame(columns=REQUIRED_COLUMNS)
            st.session_state.dataset_source = "No dataset loaded"

    if "academic_year" not in st.session_state:
        st.session_state.academic_year = "2025-26"

    if "pending_delete_id" not in st.session_state:
        st.session_state.pending_delete_id = None


def render_kpi_card(label: str, value: str, subtext: str = "", value_color: str = "#F4F5F7") -> None:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value" style="color: {value_color};">{value}</div>
            <div class="metric-sub">{subtext}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_header(enriched_df: pd.DataFrame) -> None:
    col_title, col_year, col_status = st.columns([3.2, 1.1, 1.7])
    with col_title:
        st.markdown(
            "<h3 style='margin:0; font-weight:600; color:#F4F5F7;'>Student Performance Analyzer</h3>"
            "<div class='header-meta'>Academic marks analytics, individual diagnostics, and structured reporting.</div>",
            unsafe_allow_html=True,
        )
    with col_year:
        years = ["2024-25", "2025-26", "2026-27"]
        st.session_state.academic_year = st.selectbox(
            "Academic Year",
            years,
            index=years.index(st.session_state.academic_year),
            label_visibility="collapsed",
        )
    with col_status:
        count = len(enriched_df)
        st.markdown(
            f"<div style='text-align:right; padding-top:8px;' class='header-meta'>"
            f"{count} students · {st.session_state.dataset_source}</div>",
            unsafe_allow_html=True,
        )
    st.markdown("<hr style='border:none; border-top:1px solid #22252E; margin:12px 0 20px 0;'>", unsafe_allow_html=True)


def page_overview(enriched_df: pd.DataFrame) -> None:
    if enriched_df.empty:
        st.info("No student records loaded. Load the sample dataset or upload a CSV from Student Records.")
        return

    kpis = compute_class_kpis(enriched_df)
    subject_summary = compute_subject_summary(enriched_df)

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        render_kpi_card("Total Students", str(kpis["total_students"]), f"{kpis['pass_rate']:.1f}% pass rate")
    with c2:
        render_kpi_card("Class Average", f"{kpis['class_average']:.1f}%", "Across 5 subjects")
    with c3:
        render_kpi_card("Highest Percentage", f"{kpis['highest_percentage']:.1f}%", "Top student score", "#34D399")
    with c4:
        render_kpi_card("Lowest Percentage", f"{kpis['lowest_percentage']:.1f}%", "Minimum score")
    with c5:
        risk_color = "#F87171" if kpis["students_at_risk"] > 0 else "#34D399"
        render_kpi_card(
            "Students At Risk",
            str(kpis["students_at_risk"]),
            f"Below {AT_RISK_PERCENTAGE_THRESHOLD:.0f}% or subject fail",
            risk_color,
        )

    st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)

    col_left, col_right = st.columns([1.45, 1])
    with col_left:
        st.markdown("**Subject-wise Average Marks**")
        st.plotly_chart(create_subject_average_bar(subject_summary), use_container_width=True)
    with col_right:
        st.markdown("**Grade Distribution**")
        st.plotly_chart(create_grade_donut_chart(enriched_df), use_container_width=True)

    col_hist, col_top = st.columns(2)
    with col_hist:
        st.markdown("**Performance Distribution**")
        st.plotly_chart(create_performance_histogram(enriched_df), use_container_width=True)
    with col_top:
        st.markdown("**Top 5 Students**")
        st.plotly_chart(create_top_students_bar(enriched_df, top_n=5), use_container_width=True)

    st.markdown("**Subject Comparison (Highest / Average / Lowest)**")
    st.plotly_chart(create_subject_comparison_grouped(subject_summary), use_container_width=True)


def page_student_records(raw_df: pd.DataFrame, enriched_df: pd.DataFrame) -> None:
    st.subheader("Student Records")

    up_col, sample_col, dl_col = st.columns([2.2, 1, 1])
    with up_col:
        uploaded_file = st.file_uploader(
            "Upload Student Marks CSV",
            type=["csv"],
            help="Required columns: " + ", ".join(REQUIRED_COLUMNS),
        )
        if uploaded_file is not None:
            validated_df, errors = load_and_validate_csv(uploaded_file)
            if errors:
                for err in errors:
                    st.error(err)
            else:
                st.session_state.student_df = validated_df
                st.session_state.dataset_source = f"Uploaded: {uploaded_file.name}"
                st.success(f"Loaded {len(validated_df)} valid student records.")
                st.rerun()

    with sample_col:
        st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
        if st.button("Load Sample Data", use_container_width=True):
            sample_df, errors = load_sample_data()
            if errors:
                for err in errors:
                    st.error(err)
            else:
                st.session_state.student_df = sample_df
                st.session_state.dataset_source = "Sample dataset (fictional)"
                st.success("Loaded 24 fictional sample records.")
                st.rerun()

    with dl_col:
        st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
        sample_df, _ = load_sample_data()
        st.download_button(
            "Download Sample CSV",
            data=dataframe_to_csv_bytes(sample_df),
            file_name="sample_students.csv",
            mime="text/csv",
            use_container_width=True,
        )

    st.markdown("<hr style='border:none; border-top:1px solid #22252E; margin:16px 0;'>", unsafe_allow_html=True)

    f1, f2, f3, f4, f5 = st.columns([1.8, 1.1, 1, 1, 1])
    with f1:
        query = st.text_input("Search by Name or ID", placeholder="e.g. Aarav or STU001")
    with f2:
        subject_filter = st.selectbox("Filter Subject", ["All", *SUBJECT_COLUMNS])
    with f3:
        min_mark = st.number_input("Min Mark", min_value=0, max_value=100, value=0, step=5)
    with f4:
        status_filter = st.selectbox("Status", ["All", "Pass", "Fail", "At Risk"])
    with f5:
        sort_by = st.selectbox("Sort By", ["Percentage", "Total_Marks", "Student_Name", *SUBJECT_COLUMNS])

    filtered_df = search_and_filter_students(
        enriched_df,
        search_query=query,
        subject_filter=subject_filter,
        min_mark=float(min_mark),
        status_filter=status_filter,
        sort_by=sort_by,
        ascending=(sort_by == "Student_Name"),
    )

    display_cols = [
        "Student_ID",
        "Student_Name",
        *SUBJECT_COLUMNS,
        "Total_Marks",
        "Percentage",
        "Grade",
        "Status",
    ]
    st.caption(f"Showing {len(filtered_df)} of {len(enriched_df)} records.")
    st.dataframe(filtered_df[display_cols], use_container_width=True, hide_index=True)

    tab_add, tab_edit, tab_delete = st.tabs(["Add Student", "Edit Student", "Delete Student"])

    with tab_add:
        with st.form("add_student_form", clear_on_submit=True):
            c_id, c_name = st.columns(2)
            new_id = c_id.text_input("Student ID", placeholder="STU025")
            new_name = c_name.text_input("Student Name", placeholder="Maya Nair")

            m_cols = st.columns(5)
            new_marks = {}
            for idx, subject in enumerate(SUBJECT_COLUMNS):
                new_marks[subject] = m_cols[idx].number_input(
                    subject.replace("_", " "),
                    min_value=0.0,
                    max_value=100.0,
                    value=75.0,
                    step=1.0,
                    key=f"add_{subject}",
                )

            if st.form_submit_button("Add Student", type="primary"):
                existing_ids = set(raw_df["Student_ID"].astype(str).tolist())
                validation_errors = validate_single_student_record(new_id, new_name, new_marks, existing_ids)
                if validation_errors:
                    for err in validation_errors:
                        st.error(err)
                else:
                    record = {"Student_ID": new_id, "Student_Name": new_name, **new_marks}
                    st.session_state.student_df = add_student(raw_df, record)
                    st.success(f"Added {new_name} ({new_id}).")
                    st.rerun()

    with tab_edit:
        if raw_df.empty:
            st.info("No students available to edit.")
        else:
            options = [f"{r['Student_ID']} — {r['Student_Name']}" for _, r in raw_df.iterrows()]
            selected_label = st.selectbox("Select Student to Edit", options, key="edit_select")
            selected_id = selected_label.split(" — ")[0]
            current_row = raw_df[raw_df["Student_ID"] == selected_id].iloc[0]

            with st.form("edit_student_form"):
                c_id, c_name = st.columns(2)
                edit_id = c_id.text_input("Student ID", value=str(current_row["Student_ID"]))
                edit_name = c_name.text_input("Student Name", value=str(current_row["Student_Name"]))

                m_cols = st.columns(5)
                edit_marks = {}
                for idx, subject in enumerate(SUBJECT_COLUMNS):
                    edit_marks[subject] = m_cols[idx].number_input(
                        subject.replace("_", " "),
                        min_value=0.0,
                        max_value=100.0,
                        value=float(current_row[subject]),
                        step=1.0,
                        key=f"edit_{subject}_{selected_id}",
                    )

                if st.form_submit_button("Save Changes", type="primary"):
                    other_ids = set(raw_df[raw_df["Student_ID"] != selected_id]["Student_ID"].astype(str))
                    validation_errors = validate_single_student_record(edit_id, edit_name, edit_marks, other_ids)
                    if validation_errors:
                        for err in validation_errors:
                            st.error(err)
                    else:
                        updated = {"Student_ID": edit_id, "Student_Name": edit_name, **edit_marks}
                        st.session_state.student_df = update_student(raw_df, selected_id, updated)
                        st.success(f"Updated {edit_name} ({edit_id}).")
                        st.rerun()

    with tab_delete:
        if raw_df.empty:
            st.info("No students available to delete.")
        else:
            del_options = [f"{r['Student_ID']} — {r['Student_Name']}" for _, r in raw_df.iterrows()]
            del_label = st.selectbox("Select Student to Delete", del_options, key="delete_select")
            del_id = del_label.split(" — ")[0]

            if st.button("Request Deletion", key="request_delete_btn"):
                st.session_state.pending_delete_id = del_id

            if st.session_state.pending_delete_id == del_id:
                st.warning(f"Confirm permanent deletion of **{del_label}** from the current session.")
                confirm_col, cancel_col = st.columns([1, 4])
                if confirm_col.button("Confirm Delete", type="primary"):
                    st.session_state.student_df = delete_student(raw_df, del_id)
                    st.session_state.pending_delete_id = None
                    st.success(f"Deleted {del_id}.")
                    st.rerun()
                if cancel_col.button("Cancel"):
                    st.session_state.pending_delete_id = None
                    st.rerun()


def page_performance_analytics(enriched_df: pd.DataFrame) -> None:
    st.subheader("Performance Analytics")
    if enriched_df.empty:
        st.info("Load a dataset to view performance analytics.")
        return

    subject_summary = compute_subject_summary(enriched_df)
    st.markdown("**Subject-wise Statistical Summary**")
    st.dataframe(subject_summary, use_container_width=True, hide_index=True)

    st.markdown("**Subject Comparison (Highest / Average / Lowest)**")
    st.plotly_chart(create_subject_comparison_grouped(subject_summary), use_container_width=True)

    st.markdown("<hr style='border:none; border-top:1px solid #22252E; margin:20px 0;'>", unsafe_allow_html=True)
    st.subheader("Students At Risk")
    st.caption(
        f"Flagged using transparent rules: overall percentage below {AT_RISK_PERCENTAGE_THRESHOLD:.0f}% "
        f"or any subject mark below {PASS_MARK_PER_SUBJECT}."
    )

    at_risk_df = enriched_df[enriched_df["Is_At_Risk"]].sort_values("Percentage")
    if at_risk_df.empty:
        st.success("No students currently meet the at-risk criteria.")
    else:
        st.dataframe(
            at_risk_df[["Student_ID", "Student_Name", "Percentage", "Grade", "Status", "At_Risk_Reason"]],
            use_container_width=True,
            hide_index=True,
        )


def page_individual_analysis(enriched_df: pd.DataFrame) -> None:
    st.subheader("Individual Student Analysis")
    if enriched_df.empty:
        st.info("Load a dataset to inspect individual students.")
        return

    options = [f"{r['Student_ID']} — {r['Student_Name']}" for _, r in enriched_df.iterrows()]
    selected_label = st.selectbox("Search or Select Student", options)
    student_id = selected_label.split(" — ")[0]
    student_row = enriched_df[enriched_df["Student_ID"] == student_id].iloc[0]

    class_means = {subject: float(enriched_df[subject].mean()) for subject in SUBJECT_COLUMNS}
    suggestions = generate_improvement_suggestions(student_row, class_means)

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Total Marks", f"{student_row['Total_Marks']:.0f} / 500", f"{student_row['Student_ID']}")
    with k2:
        render_kpi_card("Percentage", f"{student_row['Percentage']:.2f}%", f"Strongest: {student_row['Strongest_Subject']}")
    with k3:
        render_kpi_card("Overall Grade", str(student_row["Grade"]), f"Weakest: {student_row['Weakest_Subject']}")
    with k4:
        status_color = "#34D399" if student_row["Status"] == "Pass" else "#F87171"
        render_kpi_card("Pass / Fail Status", str(student_row["Status"]), f"Pass mark: {PASS_MARK_PER_SUBJECT}/subject", status_color)

    col_radar, col_breakdown = st.columns([1.2, 1])
    with col_radar:
        st.markdown("**Performance Radar vs Class Average**")
        st.plotly_chart(create_student_radar_chart(student_row, class_means), use_container_width=True)
    with col_breakdown:
        st.markdown("**Subject-wise Comparison**")
        rows = []
        for subject in SUBJECT_COLUMNS:
            mark = float(student_row[subject])
            avg = class_means[subject]
            diff = mark - avg
            rows.append(
                {
                    "Subject": subject.replace("_", " "),
                    "Student": mark,
                    "Class Avg": round(avg, 1),
                    "Difference": f"{'+' if diff >= 0 else ''}{diff:.1f}",
                }
            )
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

        st.markdown("**Improvement Suggestions (Rule-Based)**")
        for suggestion in suggestions:
            st.markdown(f"- {suggestion}")

    report_md = build_individual_student_report(
        student_row, class_means, suggestions, st.session_state.academic_year
    )
    st.download_button(
        f"Download Report for {student_row['Student_Name']}",
        data=report_md.encode("utf-8"),
        file_name=f"report_{student_row['Student_ID'].lower()}.md",
        mime="text/markdown",
        type="primary",
    )


def page_reports_export(enriched_df: pd.DataFrame) -> None:
    st.subheader("Reports & Export")
    if enriched_df.empty:
        st.info("Load a dataset to generate reports.")
        return

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Complete Student Dataset (CSV)**")
        st.caption("Includes marks, totals, percentages, grades, pass/fail status, and at-risk flags.")
        st.download_button(
            "Download Complete CSV",
            data=dataframe_to_csv_bytes(enriched_df),
            file_name=f"student_performance_{st.session_state.academic_year}.csv",
            mime="text/csv",
            type="primary",
        )
    with c2:
        st.markdown("**Class Performance Summary (Markdown)**")
        st.caption("Formatted summary of KPIs, subject statistics, and flagged at-risk students.")
        summary_md = build_class_summary_markdown(enriched_df, st.session_state.academic_year)
        st.download_button(
            "Download Class Summary",
            data=summary_md.encode("utf-8"),
            file_name=f"class_summary_{st.session_state.academic_year}.md",
            mime="text/markdown",
        )

    st.markdown("<hr style='border:none; border-top:1px solid #22252E; margin:20px 0;'>", unsafe_allow_html=True)
    st.markdown("**Individual Student Report**")
    options = [f"{r['Student_ID']} — {r['Student_Name']}" for _, r in enriched_df.iterrows()]
    selected_label = st.selectbox("Select Student", options, key="export_student_select")
    student_id = selected_label.split(" — ")[0]
    student_row = enriched_df[enriched_df["Student_ID"] == student_id].iloc[0]
    class_means = {subject: float(enriched_df[subject].mean()) for subject in SUBJECT_COLUMNS}
    suggestions = generate_improvement_suggestions(student_row, class_means)
    report_md = build_individual_student_report(
        student_row, class_means, suggestions, st.session_state.academic_year
    )

    st.download_button(
        f"Download {student_row['Student_Name']}'s Report",
        data=report_md.encode("utf-8"),
        file_name=f"student_report_{student_id.lower()}.md",
        mime="text/markdown",
    )
    st.text_area("Preview", value=report_md, height=300)


def page_about() -> None:
    st.subheader("About Project")
    st.markdown(
        """
        **Student Performance Analyzer** is a beginner-friendly Python data analytics dashboard
        designed for students, teachers, and academic coordinators to inspect academic marks,
        spot struggling learners early using transparent rules, and export clean reports.

        **Architecture**
        - `app.py` — Streamlit UI shell, navigation, and session state wiring.
        - `modules/data_loader.py` — CSV parsing and strict validation rules (0–100 marks, unique IDs).
        - `modules/analysis.py` — Pure grading, percentage, pass/fail, at-risk, and suggestion functions.
        - `modules/student_manager.py` — Add, edit, delete, search, filter, and sort helpers.
        - `modules/visualizations.py` — Reusable Plotly charts styled for the dark SaaS interface.
        - `modules/report_generator.py` — CSV and Markdown report generators.
        - `tests/test_analysis.py` — Automated unit tests using Python's `unittest`.

        **Grading Rules**
        - `A+`: 90–100% · `A`: 80–89.99% · `B`: 70–79.99% · `C`: 60–69.99% · `D`: 50–59.99% · `F`: below 50%
        - Pass mark: at least 40 in every subject.
        - At-risk flag: overall percentage below 50% or any subject mark below 40.
        """
    )


def main() -> None:
    init_session_state()

    with st.sidebar:
        if LOGO_PATH.exists():
            st.image(str(LOGO_PATH), width=42)
        st.markdown("**Performance Analyzer**")
        st.caption("Academic Analytics")
        st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

        page = st.radio(
            "Navigation",
            [
                "Overview",
                "Student Records",
                "Performance Analytics",
                "Individual Student Analysis",
                "Reports & Export",
                "About Project",
            ],
            label_visibility="collapsed",
        )

    raw_df = st.session_state.student_df
    enriched_df = enrich_student_dataframe(raw_df)

    render_header(enriched_df)

    if page == "Overview":
        page_overview(enriched_df)
    elif page == "Student Records":
        page_student_records(raw_df, enriched_df)
    elif page == "Performance Analytics":
        page_performance_analytics(enriched_df)
    elif page == "Individual Student Analysis":
        page_individual_analysis(enriched_df)
    elif page == "Reports & Export":
        page_reports_export(enriched_df)
    elif page == "About Project":
        page_about()


if __name__ == "__main__":
    main()
