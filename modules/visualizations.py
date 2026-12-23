"""
visualizations.py
-----------------
Interactive Plotly charts styled with a minimalist dark SaaS palette
inspired by Linear, Notion, and Vercel.
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from modules.analysis import GRADE_ORDER
from modules.data_loader import SUBJECT_COLUMNS

# Palette constants matching the dark SaaS theme
BG_SURFACE = "#14161C"
BORDER_COLOR = "#22252E"
TEXT_PRIMARY = "#F4F5F7"
TEXT_MUTED = "#9CA3AF"
ACCENT_PRIMARY = "#7C8CFF"
ACCENT_SECONDARY = "#5B6AD0"
COLOR_SUCCESS = "#34D399"
COLOR_WARNING = "#FBBF24"
COLOR_DANGER = "#F87171"

GRADE_COLORS = {
    "A+": "#7C8CFF",
    "A": "#60A5FA",
    "B": "#34D399",
    "C": "#FBBF24",
    "D": "#FB923C",
    "F": "#F87171",
}


def _apply_base_layout(fig: go.Figure, height: int = 320, title: str = "") -> go.Figure:
    """Apply consistent minimalist dark styling to every Plotly figure."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color=TEXT_PRIMARY), x=0.02, y=0.95)
        if title
        else None,
        height=height,
        paper_bgcolor=BG_SURFACE,
        plot_bgcolor=BG_SURFACE,
        font=dict(family="Plus Jakarta Sans, sans-serif", color=TEXT_MUTED, size=12),
        margin=dict(l=40, r=24, t=44 if title else 24, b=40),
        xaxis=dict(
            gridcolor=BORDER_COLOR,
            zerolinecolor=BORDER_COLOR,
            linecolor=BORDER_COLOR,
            tickfont=dict(color=TEXT_MUTED),
        ),
        yaxis=dict(
            gridcolor=BORDER_COLOR,
            zerolinecolor=BORDER_COLOR,
            linecolor=BORDER_COLOR,
            tickfont=dict(color=TEXT_MUTED),
        ),
        hoverlabel=dict(
            bgcolor="#1B1E27",
            bordercolor=BORDER_COLOR,
            font=dict(color=TEXT_PRIMARY, size=12),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=11, color=TEXT_MUTED),
        ),
    )
    return fig


def create_subject_average_bar(subject_summary_df: pd.DataFrame) -> go.Figure:
    """Bar chart showing average marks across each subject."""
    fig = go.Figure(
        data=[
            go.Bar(
                x=subject_summary_df["Subject"],
                y=subject_summary_df["Average"],
                marker_color=ACCENT_PRIMARY,
                text=subject_summary_df["Average"].map(lambda v: f"{v:.1f}"),
                textposition="outside",
                textfont=dict(color=TEXT_PRIMARY, size=11),
                hovertemplate="<b>%{x}</b><br>Class Avg: %{y:.2f}<extra></extra>",
            )
        ]
    )
    fig.update_yaxes(range=[0, 108], title="Average Marks")
    return _apply_base_layout(fig, height=320)


def create_grade_donut_chart(enriched_df: pd.DataFrame) -> go.Figure:
    """Donut chart showing distribution of letter grades."""
    counts = enriched_df["Grade"].value_counts().to_dict()
    labels = [g for g in GRADE_ORDER if counts.get(g, 0) > 0]
    values = [counts[g] for g in labels]
    colors = [GRADE_COLORS[g] for g in labels]

    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.64,
                marker=dict(colors=colors, line=dict(color=BG_SURFACE, width=2)),
                textinfo="label+percent",
                textfont=dict(color=TEXT_PRIMARY, size=11),
                hovertemplate="<b>Grade %{label}</b><br>Students: %{value} (%{percent})<extra></extra>",
            )
        ]
    )
    return _apply_base_layout(fig, height=320)


def create_performance_histogram(enriched_df: pd.DataFrame) -> go.Figure:
    """Histogram of overall student percentages."""
    fig = go.Figure(
        data=[
            go.Histogram(
                x=enriched_df["Percentage"],
                xbins=dict(start=0, end=100, size=10),
                marker=dict(color=ACCENT_SECONDARY, line=dict(color=BG_SURFACE, width=1.5)),
                hovertemplate="Range: %{x}%<br>Students: %{y}<extra></extra>",
            )
        ]
    )
    fig.update_xaxes(range=[0, 100], title="Percentage (%)")
    fig.update_yaxes(title="Student Count", dtick=1)
    return _apply_base_layout(fig, height=310)


def create_top_students_bar(enriched_df: pd.DataFrame, top_n: int = 5) -> go.Figure:
    """Horizontal bar chart of top performing students."""
    top_df = enriched_df.sort_values("Percentage", ascending=False).head(top_n)
    top_df = top_df.iloc[::-1]

    fig = go.Figure(
        data=[
            go.Bar(
                x=top_df["Percentage"],
                y=top_df["Student_Name"],
                orientation="h",
                marker_color=ACCENT_PRIMARY,
                text=top_df["Percentage"].map(lambda v: f"{v:.1f}%"),
                textposition="outside",
                textfont=dict(color=TEXT_PRIMARY, size=11),
                hovertemplate="<b>%{y}</b><br>Percentage: %{x:.2f}%<extra></extra>",
            )
        ]
    )
    fig.update_xaxes(range=[0, 108], title="Percentage (%)")
    return _apply_base_layout(fig, height=310)


def create_subject_comparison_grouped(subject_summary_df: pd.DataFrame) -> go.Figure:
    """Grouped bar chart comparing Highest, Average, and Lowest mark per subject."""
    fig = go.Figure(
        data=[
            go.Bar(
                name="Highest",
                x=subject_summary_df["Subject"],
                y=subject_summary_df["Highest"],
                marker_color=COLOR_SUCCESS,
            ),
            go.Bar(
                name="Average",
                x=subject_summary_df["Subject"],
                y=subject_summary_df["Average"],
                marker_color=ACCENT_PRIMARY,
            ),
            go.Bar(
                name="Lowest",
                x=subject_summary_df["Subject"],
                y=subject_summary_df["Lowest"],
                marker_color=COLOR_DANGER,
            ),
        ]
    )
    fig.update_layout(barmode="group")
    fig.update_yaxes(range=[0, 108], title="Marks")
    return _apply_base_layout(fig, height=340)


def create_student_radar_chart(student_row: pd.Series, class_means: dict[str, float]) -> go.Figure:
    """Radar chart comparing an individual student against the class average."""
    categories = [s.replace("_", " ") for s in SUBJECT_COLUMNS]
    student_scores = [float(student_row[s]) for s in SUBJECT_COLUMNS]
    avg_scores = [float(class_means.get(s, 0.0)) for s in SUBJECT_COLUMNS]

    categories_closed = [*categories, categories[0]]
    student_closed = [*student_scores, student_scores[0]]
    avg_closed = [*avg_scores, avg_scores[0]]

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=avg_closed,
            theta=categories_closed,
            fill="toself",
            fillcolor="rgba(156, 163, 175, 0.12)",
            line=dict(color=TEXT_MUTED, width=1.5, dash="dot"),
            name="Class Average",
        )
    )
    fig.add_trace(
        go.Scatterpolar(
            r=student_closed,
            theta=categories_closed,
            fill="toself",
            fillcolor="rgba(124, 140, 255, 0.22)",
            line=dict(color=ACCENT_PRIMARY, width=2),
            name=student_row["Student_Name"],
        )
    )
    fig.update_layout(
        polar=dict(
            bgcolor=BG_SURFACE,
            radialaxis=dict(visible=True, range=[0, 100], gridcolor=BORDER_COLOR, color=TEXT_MUTED),
            angularaxis=dict(gridcolor=BORDER_COLOR, color=TEXT_PRIMARY),
        ),
    )
    return _apply_base_layout(fig, height=360)
