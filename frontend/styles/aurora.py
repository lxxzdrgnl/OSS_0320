# frontend/styles/aurora.py
import streamlit as st


def inject_aurora_css():
    st.markdown("""
<style>
/* ═══════════════════════════════════════════════
   AURORA MESH GRADIENT BACKGROUND (animated)
═══════════════════════════════════════════════ */
@keyframes aurora-shift {
    0%   { background-position: 0% 50%; }
    25%  { background-position: 50% 0%; }
    50%  { background-position: 100% 50%; }
    75%  { background-position: 50% 100%; }
    100% { background-position: 0% 50%; }
}

.stApp {
    background: linear-gradient(
        -45deg,
        #0d1117,
        #0a192f,
        #0d2137,
        #11104a,
        #1a0a3d,
        #0a2240,
        #0d1117
    ) !important;
    background-size: 400% 400% !important;
    animation: aurora-shift 20s ease infinite !important;
}

/* Transparent default backgrounds */
.stApp > header { background: transparent !important; }
.block-container { background: transparent !important; }

/* ═══════════════════════════════════════════════
   SIDEBAR — Glassmorphism
═══════════════════════════════════════════════ */
section[data-testid="stSidebar"] {
    background: rgba(10, 15, 30, 0.65) !important;
    backdrop-filter: blur(20px) !important;
    -webkit-backdrop-filter: blur(20px) !important;
    border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
}

/* ═══════════════════════════════════════════════
   GLASSMORPHISM CARDS
═══════════════════════════════════════════════ */
.glass-card {
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 16px;
    padding: 20px 24px;
    margin-bottom: 12px;
}

/* KPI cards */
.kpi-card {
    background: rgba(255, 255, 255, 0.06);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 14px;
    padding: 18px 20px;
    text-align: center;
    transition: border-color 0.3s ease;
}
.kpi-card:hover {
    border-color: rgba(255, 255, 255, 0.2);
}
.kpi-label {
    font-size: 11px;
    color: rgba(255, 255, 255, 0.45);
    text-transform: uppercase;
    letter-spacing: 1.4px;
    margin-bottom: 8px;
}
.kpi-value {
    font-size: 24px;
    font-weight: 700;
    color: #ffffff;
    line-height: 1.2;
}
.kpi-sub {
    font-size: 11px;
    color: rgba(255, 255, 255, 0.35);
    margin-top: 4px;
}
.kpi-positive { color: #68d391 !important; }
.kpi-negative { color: #fc8181 !important; }
.kpi-neutral  { color: #f6e05e !important; }

/* ═══════════════════════════════════════════════
   STREAMLIT WIDGET OVERRIDES
═══════════════════════════════════════════════ */
/* Buttons */
.stButton > button {
    background: rgba(99, 179, 237, 0.12) !important;
    border: 1px solid rgba(99, 179, 237, 0.35) !important;
    color: #90cdf4 !important;
    border-radius: 8px !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover {
    background: rgba(99, 179, 237, 0.25) !important;
    border-color: rgba(99, 179, 237, 0.6) !important;
}

/* DataFrames */
.stDataFrame {
    border-radius: 12px !important;
    overflow: hidden !important;
}

/* Inputs and selects */
.stSelectbox > div > div,
.stNumberInput > div > div > input,
.stTextInput > div > div > input {
    background: rgba(255, 255, 255, 0.06) !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 8px !important;
    color: white !important;
}

/* Typography */
h1, h2, h3 { color: rgba(255, 255, 255, 0.92) !important; }
p, li, .stMarkdown { color: rgba(255, 255, 255, 0.80) !important; }
label, .stRadio label { color: rgba(255, 255, 255, 0.65) !important; }

/* Expander */
.streamlit-expanderHeader {
    background: rgba(255, 255, 255, 0.05) !important;
    border-radius: 8px !important;
    color: rgba(255, 255, 255, 0.8) !important;
}

/* Divider */
hr { border-color: rgba(255, 255, 255, 0.1) !important; }
</style>
""", unsafe_allow_html=True)
