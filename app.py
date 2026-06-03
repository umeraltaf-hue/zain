"""
app.py
------
Main Streamlit application for the Bank Marketing Campaign Analytics Dashboard.

Run with:
    python3 -m streamlit run app.py --server.port 8503
"""

import streamlit as st
import pandas as pd
import os

from filters import load_data, get_filter_defaults, apply_filters, compute_kpis
from charts import (
    plot_subscription_pie,
    plot_age_histogram,
    plot_duration_trend_by_month,
    plot_subscription_rate_by_job,
    plot_age_vs_duration,
    plot_duration_boxplot_by_marital,
    plot_economic_correlation,
    plot_contacts_area_by_month,
    plot_day_of_week_counts,
    plot_euribor_violin_by_outcome,
)

# ── Page Configuration ────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Bank Telemarketing Analytics Dashboard",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "Bank Telemarketing Campaign Dashboard | EDA Course Project",
    },
)

# ── Custom CSS: Warm Gold & Autumn Premium Dark Theme ──────────────────────────
st.markdown("""
<style>
    /* ── Base Fonts & Styling ── */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
        background-color: #130d07;
        color: #fcf1e3;
    }

    /* ── Main App background ── */
    .stApp {
        background: linear-gradient(135deg, #130d07 0%, #1c1109 60%, #100a05 100%);
    }

    /* ── Sidebar styling ── */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1f150e 0%, #150d08 100%);
        border-right: 1px solid #3a281d;
    }
    [data-testid="stSidebar"] * {
        color: #ebd9c8 !important;
    }

    /* ── Dashboard Header ── */
    .dashboard-header {
        background: linear-gradient(135deg, #381a00 0%, #1a0f00 50%, #381a00 100%);
        border: 1px solid #e9c46a;
        border-radius: 16px;
        padding: 26px 32px;
        margin-bottom: 24px;
        text-align: center;
        box-shadow: 0 8px 32px rgba(233, 196, 110, 0.15);
    }
    .dashboard-header h1 {
        font-size: 2.2rem;
        font-weight: 700;
        color: #e9c46a;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .dashboard-header p {
        color: #f4a261;
        font-size: 0.95rem;
        margin-top: 5px;
    }

    /* ── KPI Cards ── */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(6, 1fr);
        gap: 14px;
        margin-bottom: 24px;
    }
    .kpi-card {
        background: linear-gradient(145deg, #251a12, #1b120c);
        border: 1px solid #3a281d;
        border-radius: 12px;
        padding: 18px 12px;
        text-align: center;
        transition: transform 0.2s, box-shadow 0.2s;
        box-shadow: 0 4px 16px rgba(0,0,0,0.3);
    }
    .kpi-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 24px rgba(233, 196, 110, 0.18);
    }
    .kpi-icon  { font-size: 1.6rem; margin-bottom: 3px; }
    .kpi-label { font-size: 0.72rem; color: #a88e7a; text-transform: uppercase; letter-spacing: 0.8px; }
    .kpi-value { font-size: 1.6rem; font-weight: 700; color: #e9c46a; margin: 3px 0; }
    .kpi-sub   { font-size: 0.75rem; color: #bca089; }

    /* ── Section Titles ── */
    .section-title {
        font-size: 1.05rem;
        font-weight: 600;
        color: #f4a261;
        border-left: 3px solid #e9c46a;
        padding-left: 8px;
        margin: 26px 0 14px 0;
        letter-spacing: 0.3px;
    }

    /* ── Chart Cards ── */
    .chart-card {
        background: #251a12;
        border: 1px solid #3a281d;
        border-radius: 12px;
        padding: 12px;
        margin-bottom: 16px;
        box-shadow: 0 4px 16px rgba(0,0,0,0.25);
    }

    /* ── Sidebar Filters Title ── */
    .filter-title {
        font-size: 0.95rem;
        font-weight: 700;
        color: #e9c46a !important;
        margin-bottom: 4px;
    }

    /* ── Streamlit Widget Overrides ── */
    .stSlider > div[data-baseweb="slider"] > div {
        background: #3a281d;
    }
    div[data-testid="stMetric"] {
        background: #251a12;
        border-radius: 10px;
        padding: 10px;
        border: 1px solid #3a281d;
    }

    /* ── Reset Button styling ── */
    .stButton > button {
        background: linear-gradient(90deg, #381a00, #251a12);
        color: #e9c46a !important;
        border: 1px solid #e9c46a;
        border-radius: 8px;
        font-weight: 600;
        width: 100%;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        background: #e9c46a !important;
        color: #130d07 !important;
        border-color: #e9c46a;
    }

    /* ── Chart Badges ── */
    .chart-badge {
        display: inline-block;
        background: linear-gradient(90deg, #381a00, #251a12);
        color: #e9c46a;
        border: 1px solid #e9c46a;
        border-radius: 5px;
        padding: 2px 10px;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.4px;
        text-transform: uppercase;
        margin-bottom: 6px;
    }

    /* ── Footer ── */
    .footer {
        text-align: center;
        color: #705b4c;
        font-size: 0.75rem;
        margin-top: 40px;
        padding-top: 14px;
        border-top: 1px solid #3a281d;
    }

    /* Hide standard headers and menus */
    #MainMenu  { visibility: hidden; }
    footer     { visibility: hidden; }

    /* Make header transparent but keep toggle button accessible */
    header[data-testid="stHeader"] {
        background: transparent !important;
        box-shadow: none !important;
    }

    /* Hide standard Streamlit toolbar options */
    [data-testid="stToolbar"]          { display: none !important; }
    [data-testid="stDecoration"]       { display: none !important; }
    [data-testid="stStatusWidget"]     { display: none !important; }

    /* ── Force sidebar ALWAYS visible ── */
    [data-testid="stSidebar"] {
        transform: none !important;
        min-width: 21rem !important;
        width: 21rem !important;
        display: flex !important;
        visibility: visible !important;
        left: 0 !important;
        position: relative !important;
    }
    [data-testid="stSidebar"] > div:first-child {
        width: 21rem !important;
        min-width: 21rem !important;
    }
    /* Hide the collapse/expand arrows to prevent locking/closing */
    [data-testid="stSidebarCollapseButton"] { display: none !important; }
    [data-testid="collapsedControl"]        { display: none !important; }
</style>
""", unsafe_allow_html=True)


# ── Loading Data with Streamlit Caching ───────────────────────────────────────
DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "bank-additional-full.csv")

@st.cache_data(show_spinner=False)
def get_data():
    return load_data(DATA_PATH)

df_full = get_data()
defaults = get_filter_defaults(df_full)

# Session State for tracking resets
if "filters_reset" not in st.session_state:
    st.session_state.filters_reset = False


# ── Sidebar: Interactive Filters Panel ────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="filter-title">🏦 Campaign Filters</div>', unsafe_allow_html=True)
    st.markdown("---")

    # ── Reset All Filters Button
    if st.button("🔄 Reset All Filters"):
        # Clear widget values explicitly from session state
        for k in ["job_filter", "marital_filter", "age_filter", "campaign_filter", "contact_filter", "keyword_filter"]:
            if k in st.session_state:
                del st.session_state[k]
        st.session_state.filters_reset = True
        st.rerun()

    if st.session_state.filters_reset:
        st.session_state.filters_reset = False

    st.markdown("**💼 Job (Multi-Select)**")
    sel_jobs = st.multiselect(
        label="Job Filter",
        options=defaults["job_options"],
        default=defaults["job_options"],
        label_visibility="collapsed",
        key="job_filter",
    )

    st.markdown("**💍 Marital Status**")
    sel_marital = st.multiselect(
        label="Marital Filter",
        options=defaults["marital_options"],
        default=defaults["marital_options"],
        label_visibility="collapsed",
        key="marital_filter",
    )

    st.markdown("**🎂 Client Age Range**")
    sel_age = st.slider(
        "Age Range",
        min_value=defaults["age_range"][0],
        max_value=defaults["age_range"][1],
        value=defaults["age_range"],
        step=1,
        key="age_filter",
        label_visibility="collapsed",
    )

    st.markdown("**📞 Campaign Contacts Range**")
    sel_campaign = st.slider(
        "Campaign Range",
        min_value=defaults["campaign_range"][0],
        max_value=defaults["campaign_range"][1],
        value=defaults["campaign_range"],
        step=1,
        key="campaign_filter",
        label_visibility="collapsed",
    )

    st.markdown("**📡 Last Contact Type**")
    sel_contact = st.multiselect(
        label="Contact Type Filter",
        options=defaults["contact_options"],
        default=defaults["contact_options"],
        label_visibility="collapsed",
        key="contact_filter",
    )

    st.markdown("**🔍 Keyword Search (Job/Education)**")
    sel_keyword = st.text_input(
        "Keyword Search",
        value="",
        placeholder="e.g. Admin, University …",
        key="keyword_filter",
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown(
        f'<div style="color:#a88e7a;font-size:0.75rem;">Dataset: bank-additional-full.csv<br>'
        f'Total Records: {len(df_full):,}</div>',
        unsafe_allow_html=True
    )


# ── Applying Sidebar Filters to Dataset ──────────────────────────────────────
df = apply_filters(
    df_full,
    job_options     = sel_jobs,
    marital_options = sel_marital,
    age_range       = sel_age,
    campaign_range  = sel_campaign,
    contact_options = sel_contact,
    keyword         = sel_keyword,
)


# ── Dashboard Header Banner ───────────────────────────────────────────────────
st.markdown("""
<div class="dashboard-header">
    <h1>🏦 Bank Telemarketing Campaign Dashboard</h1>
    <p>Exploratory Data Analysis and Subscription Outcomes with Social/Economic Indicators (May 2008 – Nov 2010)</p>
</div>
""", unsafe_allow_html=True)


# ── KPI Cards Section ─────────────────────────────────────────────────────────
kpis = compute_kpis(df)

k1, k2, k3, k4, k5, k6 = st.columns(6)

with k1:
    st.metric("📋 Total Contacts", f"{kpis['total_records']:,}")
with k2:
    st.metric("📈 Success Rate", f"{kpis['subscription_rate']:.2f}%")
with k3:
    st.metric("📞 Avg Duration", f"{kpis['avg_duration']:.1f}s")
with k4:
    st.metric("🎯 Yes Count", f"{kpis['yes_count']:,}")
with k5:
    st.metric("🔌 Avg Euribor 3M", f"{kpis['avg_euribor']:.3f}")
with k6:
    st.metric("👑 Dominant Job", kpis["dominant_job"])

st.markdown("")  # spacer

# Informational notification bar showing filter stats
total_pct = (kpis["total_records"] / len(df_full) * 100) if len(df_full) > 0 else 0.0
st.info(
    f"🔍 **{kpis['total_records']:,}** contacts matches active filters "
    f"({total_pct:.1f}% of {len(df_full):,} total records) — "
    f"Subscribed (Yes): **{kpis['yes_count']:,}** | "
    f"Not Subscribed (No): **{kpis['no_count']:,}**",
    icon=None,
)


# ── Section 1: Campaign Outcomes & Demographics ────────────────────────────────
st.markdown('<div class="section-title">📊 Campaign Outcomes & Demographics</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2, gap="medium")
with col1:
    with st.container():
        st.markdown('<div class="chart-badge">Chart 1 — Pie Chart</div>', unsafe_allow_html=True)
        st.pyplot(plot_subscription_pie(df), use_container_width=True)  # noqa
with col2:
    with st.container():
        st.markdown('<div class="chart-badge">Chart 2 — Histogram</div>', unsafe_allow_html=True)
        st.pyplot(plot_age_histogram(df), use_container_width=True)  # noqa


# ── Section 2: Contact Timing & Trends ─────────────────────────────────────────
st.markdown('<div class="section-title">📈 Contact Timing & Volume Trends</div>', unsafe_allow_html=True)

col3, col4 = st.columns(2, gap="medium")
with col3:
    with st.container():
        st.markdown('<div class="chart-badge">Chart 3 — Line Chart</div>', unsafe_allow_html=True)
        st.pyplot(plot_duration_trend_by_month(df), use_container_width=True)  # noqa
with col4:
    with st.container():
        st.markdown('<div class="chart-badge">Chart 8 — Area Chart</div>', unsafe_allow_html=True)
        st.pyplot(plot_contacts_area_by_month(df), use_container_width=True)  # noqa


# ── Section 3: Demographic & Call Behavior Comparisons ─────────────────────────
st.markdown('<div class="section-title">⚖️ Demographic & Call Behavior Comparisons</div>', unsafe_allow_html=True)

col5, col6 = st.columns(2, gap="medium")
with col5:
    with st.container():
        st.markdown('<div class="chart-badge">Chart 4 — Bar Chart</div>', unsafe_allow_html=True)
        st.pyplot(plot_subscription_rate_by_job(df), use_container_width=True)  # noqa
with col6:
    with st.container():
        st.markdown('<div class="chart-badge">Chart 6 — Box Plot</div>', unsafe_allow_html=True)
        st.pyplot(plot_duration_boxplot_by_marital(df), use_container_width=True)  # noqa


# ── Section 4: Variable Relationships & Contacts ───────────────────────────────
st.markdown('<div class="section-title">🔵 Call Characteristics & Weekly Distribution</div>', unsafe_allow_html=True)

col7, col8 = st.columns(2, gap="medium")
with col7:
    with st.container():
        st.markdown('<div class="chart-badge">Chart 5 — Scatter Plot</div>', unsafe_allow_html=True)
        st.pyplot(plot_age_vs_duration(df), use_container_width=True)  # noqa
with col8:
    with st.container():
        st.markdown('<div class="chart-badge">Chart 9 — Count Plot</div>', unsafe_allow_html=True)
        st.pyplot(plot_day_of_week_counts(df), use_container_width=True)  # noqa


# ── Section 5: Economic Factors & Data Preview ─────────────────────────────────
st.markdown('<div class="section-title">🎻 Social & Economic Context Indicators</div>', unsafe_allow_html=True)

col9, col10 = st.columns(2, gap="medium")
with col9:
    with st.container():
        st.markdown('<div class="chart-badge">Chart 10 — Violin Plot</div>', unsafe_allow_html=True)
        st.pyplot(plot_euribor_violin_by_outcome(df), use_container_width=True)  # noqa
with col10:
    st.markdown(
        '<div style="color:#f4a261;font-weight:600;margin-bottom:8px;">📋 Filtered Campaign Records (First 20)</div>',
        unsafe_allow_html=True
    )
    # Subset clean columns for display
    st.dataframe(
        df[["age", "job_label", "marital_label", "education_label",
            "contact_label", "duration", "campaign", "euribor3m", "y_label"]].head(20).rename(
            columns={
                "job_label": "Job",
                "marital_label": "Marital",
                "education_label": "Education",
                "contact_label": "Contact",
                "y_label": "Subscribed"
            }
        ),
        use_container_width=True, height=335,
        hide_index=True,
    )


# ── Section 6: Feature Correlation Heatmap (Full Width) ────────────────────────
st.markdown('<div class="section-title">🌡️ Correlation Structure of Campaign Variables</div>', unsafe_allow_html=True)
st.markdown('<div class="chart-badge">Chart 7 — Heatmap</div>', unsafe_allow_html=True)
st.pyplot(plot_economic_correlation(df), use_container_width=True)  # noqa


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="footer">
    🏦 Bank Telemarketing Campaign Analytics Dashboard &nbsp;|&nbsp;
    Citation: Moro et al., 2014 &nbsp;|&nbsp;
    Built with Python · Pandas · Matplotlib · Seaborn · Streamlit
</div>
""", unsafe_allow_html=True)
