
from __future__ import annotations
import pandas as pd
import streamlit as st

def apply_app_css() -> None:
    st.markdown(
        """
        <style>
        :root {
            --brand-900: #0f3d91;
            --brand-700: #1f70ff;
            --brand-600: #4589ff;
            --brand-100: #edf5ff;
            --brand-050: #f7fbff;
            --ink-900: #161616;
            --ink-700: #525252;
            --ink-500: #6f6f6f;
            --line-200: #dde1e6;
            --line-100: #e8edf3;
            --bg-page: #f4f7fb;
            --bg-card: #ffffff;
        }

        html, body, [class*="css"] {
            font-size: 1.1rem;
        }

        .stApp {
            background: linear-gradient(180deg, #f4f7fb 0%, #fbfdff 100%);
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #f7fbff 0%, #eef4fb 100%);
            border-right: 1px solid var(--line-200);
        }

        .block-container {
            padding-top: 1.25rem;
            padding-bottom: 2rem;
        }

        h1, h2, h3 {
            color: var(--ink-900);
            letter-spacing: -0.01em;
        }

        div[data-baseweb="tab-list"] {
            gap: 0.5rem;
            margin-bottom: 1rem;
            padding: 0.15rem;
            background: rgba(255,255,255,0.70);
            border: 1px solid var(--line-100);
            border-radius: 16px;
        }

        button[data-baseweb="tab"] {
            border-radius: 12px !important;
            padding: 0.65rem 1rem !important;
            color: #5b6570 !important;
            font-weight: 600 !important;
            background: transparent !important;
        }

        button[data-baseweb="tab"][aria-selected="true"] {
            background: linear-gradient(180deg, #1f70ff 0%, #0f62fe 100%) !important;
            color: #ffffff !important;
            box-shadow: 0 10px 20px rgba(15,98,254,0.18);
        }

        div[data-testid="stMetric"] {
            background: linear-gradient(180deg, #ffffff 0%, #f9fbff 100%);
            border: 1px solid var(--line-100);
            border-radius: 18px;
            padding: 1rem 1rem 0.8rem 1rem;
            box-shadow: 0 8px 18px rgba(14, 30, 62, 0.06);
        }

        .kpi-card {
            background: linear-gradient(180deg, #ffffff 0%, #f9fbff 100%);
            border: 1px solid var(--line-100);
            border-radius: 18px;
            padding: 1rem 1rem 0.9rem 1rem;
            box-shadow: 0 8px 18px rgba(14, 30, 62, 0.06);
            min-height: 94px;
        }

        .kpi-label {
            font-size: 0.86rem;
            color: var(--ink-500);
            margin-bottom: 0.35rem;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            font-weight: 700;
        }

        .kpi-value {
            font-size: 1.65rem;
            color: var(--brand-900);
            font-weight: 750;
            line-height: 1.15;
        }

        .small-note {
            color: var(--ink-500);
            font-size: 0.92rem;
        }

        .section-card {
            background: linear-gradient(180deg, #ffffff 0%, #fbfdff 100%);
            border: 1px solid var(--line-100);
            border-radius: 20px;
            padding: 1rem 1rem 0.75rem 1rem;
            box-shadow: 0 10px 22px rgba(14, 30, 62, 0.06);
            margin-bottom: 0.95rem;
        }

        .section-label {
            font-size: 0.98rem;
            color: var(--ink-900);
            font-weight: 700;
            margin-bottom: 0.2rem;
        }

        .descriptor-pill {
            display: inline-block;
            margin-top: 0.35rem;
            padding: 0.45rem 0.7rem;
            background: var(--brand-100);
            border: 1px solid #c7dcff;
            color: var(--brand-900);
            border-radius: 12px;
            font-size: 0.95rem;
            line-height: 1.35;
        }

        /* Modern score selector styling for st.radio */
        div[role="radiogroup"] {
            flex-direction: row !important;
            gap: 0.65rem;
            flex-wrap: nowrap !important;
            align-items: center;
            margin-top: 0.2rem;
            margin-bottom: 0.2rem;
        }

        div[role="radiogroup"] > label {
            background: linear-gradient(180deg, #ffffff 0%, #f7f9fc 100%);
            border: 1px solid #d6dde8;
            border-radius: 999px;
            padding: 0.55rem 1.05rem !important;
            min-width: 64px;
            justify-content: center;
            transition: all 0.18s ease-in-out;
            box-shadow: 0 2px 6px rgba(14, 30, 62, 0.04);
        }

        div[role="radiogroup"] > label:hover {
            border-color: var(--brand-600);
            box-shadow: 0 6px 16px rgba(15,98,254,0.10);
            transform: translateY(-1px);
        }

        div[role="radiogroup"] > label > div:first-child {
            display: none !important;
        }

        div[role="radiogroup"] > label p {
            font-weight: 700 !important;
            color: #4d5358 !important;
            font-size: 1rem !important;
            line-height: 1 !important;
        }

        div[role="radiogroup"] > label:has(input:checked) {
            border-color: var(--brand-700) !important;
            background: linear-gradient(180deg, #edf5ff 0%, #dbe9ff 100%) !important;
            box-shadow: 0 0 0 1px rgba(31,112,255,0.18), 0 10px 20px rgba(15,98,254,0.14);
            transform: translateY(-1px);
        }

        div[role="radiogroup"] > label:has(input:checked) p {
            color: var(--brand-900) !important;
        }

        .guide-card {
            background: #f8fbff;
            border: 1px solid #d7e6ff;
            border-radius: 16px;
            padding: 0.9rem 1rem 0.55rem 1rem;
            line-height: 1.45;
        }

        .guide-title {
            color: var(--brand-900);
            font-weight: 700;
            margin-bottom: 0.25rem;
        }

        .guide-def {
            color: #4d5358;
            margin-bottom: 0.7rem;
        }

        .guide-scale {
            color: var(--ink-900);
            font-weight: 700;
            margin-top: 0.2rem;
            margin-bottom: 0.35rem;
        }

        .guide-row {
            margin-bottom: 0.42rem;
            color: #30363c;
        }

        .guide-row strong {
            color: var(--brand-900);
        }

        div[data-testid="stDataFrame"], div[data-testid="stDataEditor"] {
            border: 1px solid var(--line-100);
            border-radius: 18px;
            overflow: hidden;
            box-shadow: 0 8px 18px rgba(14, 30, 62, 0.05);
        }

        button[kind="primary"] {
            border-radius: 12px !important;
            background: linear-gradient(180deg, #1f70ff 0%, #0f62fe 100%) !important;
            border: none !important;
            box-shadow: 0 10px 20px rgba(15,98,254,0.18);
        }

        .sidebar-card {
            background: rgba(255,255,255,0.82);
            border: 1px solid var(--line-100);
            border-radius: 18px;
            padding: 0.8rem 0.9rem;
            box-shadow: 0 8px 16px rgba(14, 30, 62, 0.05);
            margin-bottom: 0.8rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

def safe_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    return df.loc[:, ~df.columns.duplicated()].copy()

def show_validation_messages(issues: list[str]) -> None:
    for msg in issues:
        st.warning(msg)

def metric_row(*items):
    cols = st.columns(len(items)//2)
    for i, col in enumerate(cols):
        label = items[i*2]
        value = items[i*2+1]
        with col:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-label">{label}</div>
                    <div class="kpi-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

def render_dimension_guide(title: str, definition: str, ratings: dict[int, str]) -> None:
    rows = "".join(
        [f'<div class="guide-row"><strong>{score}</strong> — {desc}</div>' for score, desc in ratings.items()]
    )
    st.markdown(
        f"""
        <div class="guide-card">
            <div class="guide-title">{title}</div>
            <div class="guide-def">{definition}</div>
            <div class="guide-scale">Rating guide</div>
            {rows}
        </div>
        """,
        unsafe_allow_html=True,
    )
