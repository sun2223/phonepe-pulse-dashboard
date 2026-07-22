"""
PhonePe Pulse Insights & Analytics Dashboard — V2 (Premium)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Upgraded with Caching, Tabbed Navigation, Metric Deltas, and enhanced UI.
"""

import os
import sys
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# ---------------------------------------------------------------------------
# Ensure project root is on path so analytics.py & etl.py can be imported
# ---------------------------------------------------------------------------
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from analytics import (
    get_filtered_data,
    get_unique_values,
    top_states_by_gmv,
    yoy_growth_rate,
    transaction_type_breakdown,
)

# ──────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG & CUSTOM STYLING
# ──────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PhonePe Pulse — Insights Dashboard",
    page_icon="💜",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Premium dark-mode CSS with animations and tab styling
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

:root {
    --bg-primary:    #0E0E1A;
    --bg-secondary:  #161625;
    --bg-card:       #1C1C30;
    --accent:        #6C3FE8;
    --accent-light:  #9B72FF;
    --text-primary:  #EAEAEF;
    --text-muted:    #9A9AB0;
    --border-glass:  rgba(255,255,255,0.06);
    --radius:        16px;
}

html, body, .stApp, [data-testid="stAppViewContainer"],
[data-testid="stHeader"], [data-testid="stToolbar"] {
    background-color: var(--bg-primary) !important;
    color: var(--text-primary) !important;
    font-family: 'Inter', sans-serif !important;
}

section[data-testid="stSidebar"] {
    background: var(--bg-secondary) !important;
    border-right: 1px solid var(--border-glass) !important;
}

div[data-testid="stMetric"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border-glass) !important;
    border-radius: var(--radius) !important;
    padding: 22px 26px !important;
    box-shadow: 0 4px 24px rgba(0,0,0,0.3) !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease !important;
}
div[data-testid="stMetric"]:hover {
    transform: translateY(-3px) !important;
    box-shadow: 0 8px 32px rgba(108, 63, 232, 0.25) !important;
}
div[data-testid="stMetric"] label {
    color: var(--text-muted) !important;
    font-weight: 500 !important;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: var(--text-primary) !important;
    font-weight: 700 !important;
}

/* Tabs Styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 24px;
    background-color: transparent;
}
.stTabs [data-baseweb="tab"] {
    height: 50px;
    white-space: pre-wrap;
    background-color: transparent;
    border-radius: 8px 8px 0px 0px;
    gap: 8px;
    padding-top: 10px;
    padding-bottom: 10px;
    color: var(--text-muted);
}
.stTabs [aria-selected="true"] {
    background-color: rgba(108, 63, 232, 0.1) !important;
    color: var(--accent-light) !important;
    border-bottom: 3px solid var(--accent) !important;
}

.stPlotlyChart {
    background: var(--bg-card) !important;
    border: 1px solid var(--border-glass) !important;
    border-radius: var(--radius) !important;
    padding: 12px !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# ──────────────────────────────────────────────────────────────────────────────
# HELPER & CACHED FUNCTIONS (Performance Boost)
# ──────────────────────────────────────────────────────────────────────────────
def format_inr(value: float) -> str:
    if value >= 1e12: return f"₹{value / 1e12:,.2f} T"
    if value >= 1e7: return f"₹{value / 1e7:,.2f} Cr"
    if value >= 1e5: return f"₹{value / 1e5:,.2f} L"
    if value >= 1e3: return f"₹{value / 1e3:,.1f} K"
    return f"₹{value:,.0f}"

def format_count(value: int) -> str:
    if value >= 1e9: return f"{value / 1e9:,.2f} B"
    if value >= 1e7: return f"{value / 1e7:,.2f} Cr"
    if value >= 1e5: return f"f{value / 1e5:,.2f} L"
    if value >= 1e3: return f"{value / 1e3:,.1f} K"
    return f"{value:,}"

@st.cache_data(ttl=3600)
def load_filtered_data(years, quarters, states):
    return get_filtered_data(years=years, quarters=quarters, states=states)

@st.cache_data(ttl=3600)
def load_yoy_growth():
    return yoy_growth_rate()

PLOTLY_TEMPLATE = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter", color="#EAEAEF"),
    xaxis=dict(gridcolor="rgba(255,255,255,0.05)", zerolinecolor="rgba(255,255,255,0.05)"),
    yaxis=dict(gridcolor="rgba(255,255,255,0.05)", zerolinecolor="rgba(255,255,255,0.05)"),
    margin=dict(l=40, r=20, t=50, b=40),
)
COLOR_PALETTE = ["#6C3FE8", "#A855F7", "#3B82F6", "#10B981", "#F59E0B", "#EF4444", "#EC4899", "#14B8A6"]

# ──────────────────────────────────────────────────────────────────────────────
# SIDEBAR FILTERS
# ──────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 💜 PhonePe Pulse")
    st.markdown("---")
    
    all_years = get_unique_values("Year")
    selected_years = st.multiselect("📅 Select Year(s)", options=all_years, default=all_years[-1:])
    selected_quarters = st.multiselect("📊 Select Quarter(s)", options=[1, 2, 3, 4], default=[1, 2, 3, 4], format_func=lambda q: f"Q{q}")
    selected_states = st.multiselect("📍 Select State(s)", options=get_unique_values("State"), default=[])
    
    st.markdown("---")
    st.markdown("<div style='text-align:center; color:#9A9AB0; font-size:0.75rem;'>Built for High Performance ⚡</div>", unsafe_allow_html=True)

df = load_filtered_data(selected_years or None, selected_quarters or None, selected_states or None)

if df.empty:
    st.warning("No data found for the selected filters. Adjust the sidebar controls.")
    st.stop()

# ──────────────────────────────────────────────────────────────────────────────
# HEADER & KPIs (With Deltas)
# ──────────────────────────────────────────────────────────────────────────────
st.markdown(
    """
    <div style="text-align:center; padding: 10px 0 20px 0;">
        <h1 style="margin-bottom:0; background: linear-gradient(90deg, #6C3FE8, #A855F7, #3B82F6);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 2.8rem;">
            PhonePe Pulse — Premium Dashboard
        </h1>
    </div>
    """,
    unsafe_allow_html=True,
)

total_gmv = df["Transaction_Amount"].sum()
total_volume = df["Transaction_Count"].sum()
avg_txn = total_gmv / total_volume if total_volume else 0

# Calculate Delta if a single year is selected
delta_gmv = None
if selected_years and len(selected_years) == 1:
    prev_year_df = load_filtered_data([selected_years[0] - 1], selected_quarters or None, selected_states or None)
    if not prev_year_df.empty:
        prev_gmv = prev_year_df["Transaction_Amount"].sum()
        delta_gmv = f"{(total_gmv - prev_gmv) / prev_gmv * 100:.1f}% YoY"

k1, k2, k3, k4 = st.columns(4)
k1.metric("💰 Total GMV", format_inr(total_gmv), delta=delta_gmv)
k2.metric("📦 Total Volume", format_count(total_volume))
k3.metric("📈 Avg Txn Value", format_inr(avg_txn))
k4.metric("🗺️ States Covered", f"{df['State'].nunique()}")

st.markdown("<br>", unsafe_allow_html=True)

# ──────────────────────────────────────────────────────────────────────────────
# TABBED NAVIGATION
# ──────────────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["📊 Executive Summary", "📈 Trend Analysis", "🗺️ State Deep-Dive"])

with tab1:
    st.markdown("### 💳 GMV by Transaction Type")
    type_agg = df.groupby("Transaction_Type", as_index=False).agg(Total_GMV=("Transaction_Amount", "sum")).sort_values("Total_GMV")
    fig_bar = px.bar(type_agg, y="Transaction_Type", x="Total_GMV", orientation="h", color="Transaction_Type", color_discrete_sequence=COLOR_PALETTE)
    fig_bar.update_layout(**PLOTLY_TEMPLATE, showlegend=False, height=400)
    st.plotly_chart(fig_bar, width="stretch")

with tab2:
    col_t1, col_t2 = st.columns(2)
    quarterly = df.groupby(["Year", "Quarter"], as_index=False).agg(Total_GMV=("Transaction_Amount", "sum"), Total_Count=("Transaction_Count", "sum"))
    quarterly["Period"] = quarterly["Year"].astype(str) + "-Q" + quarterly["Quarter"].astype(str)
    
    with col_t1:
        st.markdown("### 📈 GMV Growth Trends")
        fig_line = px.line(quarterly, x="Period", y="Total_GMV", markers=True, color_discrete_sequence=["#A855F7"])
        fig_line.update_traces(line=dict(width=3), fill="tozeroy", fillcolor="rgba(168, 85, 247, 0.1)")
        fig_line.update_layout(**PLOTLY_TEMPLATE, height=400, xaxis_type="category")
        st.plotly_chart(fig_line, width="stretch")
        
    with col_t2:
        st.markdown("### 🧩 Category Breakdown Over Time")
        type_qtr = df.groupby(["Quarter", "Transaction_Type"], as_index=False).agg(Total_Amount=("Transaction_Amount", "sum"))
        fig_stack = px.bar(type_qtr, x="Quarter", y="Total_Amount", color="Transaction_Type", barmode="stack", color_discrete_sequence=COLOR_PALETTE)
        _slayout = {k:v for k,v in PLOTLY_TEMPLATE.items() if k != "xaxis"}
        fig_stack.update_layout(**_slayout, height=400, xaxis=dict(dtick=1, gridcolor="rgba(255,255,255,0.05)"))
        st.plotly_chart(fig_stack, width="stretch")

with tab3:
    col_s1, col_s2 = st.columns([1.5, 1])
    
    with col_s1:
        st.markdown("### 🏆 State GMV Rankings")
        state_rank = df.groupby("State", as_index=False).agg(Total_GMV=("Transaction_Amount", "sum")).sort_values("Total_GMV", ascending=False)
        fig_state = px.bar(state_rank.head(10), x="State", y="Total_GMV", color="Total_GMV", color_continuous_scale="Purp")
        fig_state.update_layout(**PLOTLY_TEMPLATE, height=450)
        st.plotly_chart(fig_state, width="stretch")
        
    with col_s2:
        st.markdown("### 🍩 Top 5 States Share")
        fig_donut = px.pie(state_rank.head(5), names="State", values="Total_GMV", hole=0.6, color_discrete_sequence=COLOR_PALETTE)
        fig_donut.update_layout(**PLOTLY_TEMPLATE, height=450)
        st.plotly_chart(fig_donut, width="stretch")
