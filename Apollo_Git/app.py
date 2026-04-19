import streamlit as st
import os
import json
import openai
import chromadb
import plotly.graph_objects as go
import pandas as pd
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
from dotenv import load_dotenv

load_dotenv()
openai_api_key = os.getenv("OPENAI_API_KEY", "")

st.set_page_config(
    page_title="Apollo SEVA Care Intelligence",
    page_icon="⚕️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

*, *::before, *::after {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    box-sizing: border-box;
}

/* ── GLOBAL BACKGROUND ── */
.stApp { background: #f5f3ef !important; }
.main .block-container { padding: 2rem 2.5rem !important; max-width: 100% !important; }

/* ── SIDEBAR ── */
[data-testid="stSidebar"] {
    background: #ffffff !important;
    border-right: 1px solid #e8e5e0 !important;
}
/* Only zero padding on the content area — NOT on the collapse button wrapper */
[data-testid="stSidebarContent"] { padding: 0 !important; }

/* hide streamlit default nav chrome */
[data-testid="stSidebarNav"] { display: none !important; }

/* ── HIDE STREAMLIT CHROME (safe — does not touch sidebar controls) ── */
#MainMenu { display: none !important; }
footer    { display: none !important; }
[data-testid="stToolbar"] { display: none !important; }
.stDeployButton { display: none !important; }

/* ── SIDEBAR — always open, never collapsible ── */
[data-testid="stSidebarCollapseButton"] { display: none !important; }
[data-testid="collapsedControl"]        { display: none !important; }
/* Force sidebar on-screen even if browser localStorage cached a collapsed state */
section[data-testid="stSidebar"] {
    transform: translateX(0) !important;
    min-width: 240px !important;
    width: 240px !important;
    visibility: visible !important;
}

/* ── SIDEBAR NAV OVERLAY BUTTONS (doctor nav items only) ── */
[data-testid="stSidebar"] div[data-testid="element-container"]:has(.nav-item-html) + div[data-testid="element-container"] .stButton > button {
    opacity: 0 !important;
    position: relative !important;
    top: -40px !important;
    height: 40px !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    cursor: pointer !important;
    width: 100% !important;
    margin: 0 !important;
    padding: 0 !important;
    z-index: 10 !important;
}
[data-testid="stSidebar"] div[data-testid="element-container"]:has(.nav-item-html) + div[data-testid="element-container"] {
    height: 0 !important;
    overflow: visible !important;
    margin: 0 !important;
    padding: 0 !important;
}
[data-testid="stSidebar"] div[data-testid="element-container"]:has(.nav-item-html) {
    margin-bottom: 0 !important;
}

/* ── NURSE SIDEBAR PATIENT BUTTONS ── */
[data-testid="stSidebar"] .patient-nav-btn > button {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    text-align: left !important;
    justify-content: flex-start !important;
    padding: 8px 12px !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    color: #6b7280 !important;
    border-radius: 8px !important;
    transition: background 0.15s !important;
}
[data-testid="stSidebar"] .patient-nav-btn > button:hover {
    background: #f5f3ef !important;
}
[data-testid="stSidebar"] .patient-nav-btn-active > button {
    background: #f5f3ef !important;
    color: #0f172a !important;
    font-weight: 700 !important;
    border: none !important;
    box-shadow: none !important;
}

/* ── TOP BAR ── */
.top-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 0 20px 0;
    margin-bottom: 12px;
    border-bottom: 1px solid #e8e5e0;
    gap: 16px;
}
.top-bar-search {
    flex: 1;
    max-width: 420px;
    display: flex;
    align-items: center;
    gap: 8px;
    background: #ffffff;
    border: 1px solid #e8e5e0;
    border-radius: 10px;
    padding: 8px 14px;
    color: #9ca3af;
    font-size: 13px;
}
.top-bar-right {
    display: flex;
    align-items: center;
    gap: 16px;
}
.top-bar-bell {
    width: 36px; height: 36px;
    border-radius: 50%;
    background: #fff;
    border: 1px solid #e8e5e0;
    display: flex; align-items: center; justify-content: center;
    cursor: pointer;
    position: relative;
}
.top-bar-bell-dot {
    position: absolute;
    top: 7px; right: 7px;
    width: 7px; height: 7px;
    border-radius: 50%;
    background: #ef4444;
    border: 1.5px solid #fff;
}
.top-bar-user {
    display: flex;
    align-items: center;
    gap: 8px;
}
.top-bar-user-text-name  { font-size: 13px; font-weight: 600; color: #0f172a; line-height: 1.2; text-align: right; }
.top-bar-user-text-role  { font-size: 11px; color: #9ca3af; text-align: right; }

/* ── SIDEBAR NAV ITEMS ── */
.sidebar-logo-wrap {
    padding: 22px 20px 18px 20px;
    border-bottom: 1px solid #f0ede8;
    display: flex; align-items: center; gap: 10px;
}
.sidebar-logo-icon {
    width: 34px; height: 34px;
    border-radius: 9px;
    background: #0f172a;
    display: flex; align-items: center; justify-content: center;
    color: #fff; font-size: 16px;
}
.sidebar-logo-name { font-size: 15px; font-weight: 700; color: #0f172a; line-height: 1.2; }
.sidebar-logo-sub  { font-size: 11px; color: #9ca3af; margin-top: 1px; }

.sidebar-section-label {
    font-size: 10px; font-weight: 700;
    letter-spacing: 0.08em; text-transform: uppercase;
    color: #c4bfb8; padding: 16px 20px 6px 20px;
}
.nav-item-html {
    display: flex; align-items: center; gap: 10px;
    padding: 9px 12px 9px 16px;
    margin: 2px 8px;
    border-radius: 8px;
    font-size: 14px; font-weight: 500;
    color: #6b7280;
    cursor: pointer;
    transition: background 0.15s, color 0.15s;
}
.nav-item-html:hover { background: #f5f3ef; color: #0f172a; }
.nav-item-html.active { background: #eff6ff; color: #2563eb; font-weight: 600; }
.nav-item-html svg { flex-shrink: 0; }

.sidebar-user-wrap {
    padding: 14px 20px;
    border-top: 1px solid #f0ede8;
    display: flex; align-items: center; gap: 10px;
    margin-top: auto;
}
.sidebar-user-avatar {
    width: 32px; height: 32px; border-radius: 50%;
    background: #e8e5e0;
    display: flex; align-items: center; justify-content: center;
    font-size: 12px; font-weight: 700; color: #374151;
    flex-shrink: 0;
}
.sidebar-user-name { font-size: 13px; font-weight: 600; color: #0f172a; line-height: 1.2; }
.sidebar-user-role { font-size: 11px; color: #9ca3af; }

/* ── STAT CARDS ── */
.stat-card {
    background: #ffffff;
    border: 1px solid #e8e5e0;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05);
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    transition: box-shadow 0.2s;
}
.stat-card:hover { box-shadow: 0 4px 12px rgba(0,0,0,0.08); }
.stat-label {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #9ca3af;
    margin-bottom: 8px;
}
.stat-value {
    font-size: 30px;
    font-weight: 700;
    color: #0f172a;
    line-height: 1;
}
.stat-icon {
    width: 40px; height: 40px;
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 18px;
    flex-shrink: 0;
}
.icon-blue   { background: #eff6ff; }
.icon-red    { background: #fef2f2; }
.icon-amber  { background: #fffbeb; }
.icon-purple { background: #f5f3ff; }

/* ── ROSTER TABLE ── */
.roster-header-wrap {
    background: #ffffff;
    border: 1px solid #e8e5e0;
    border-radius: 16px 16px 0 0;
    overflow: hidden;
}
.roster-header {
    display: grid;
    grid-template-columns: 2.2fr 2fr 1fr 1.4fr 0.6fr 2.8fr 0.8fr;
    gap: 12px;
    padding: 10px 20px;
    background: #fafaf9;
    border-bottom: 1px solid #e8e5e0;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #9ca3af;
}
.roster-row {
    display: grid;
    grid-template-columns: 2.2fr 2fr 1fr 1.4fr 0.6fr 2.8fr 0.8fr;
    gap: 12px;
    padding: 12px 20px;
    border-bottom: 1px solid #f3f2f0;
    border-left: 1px solid #e8e5e0;
    border-right: 1px solid #e8e5e0;
    background: #ffffff;
    align-items: center;
    transition: background 0.15s;
    cursor: pointer;
}
.roster-row-last {
    border-bottom: 1px solid #e8e5e0;
    border-radius: 0 0 16px 16px;
}
.roster-row:hover { background: #f9f8f7; }
.roster-row:hover .roster-arrow { color: #0f172a; background: #e8e5e0; }

/* Arrow cell inside the row */
.roster-arrow {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 32px; height: 32px;
    border-radius: 8px;
    background: #f5f3ef;
    color: #6b7280;
    font-size: 14px;
    font-weight: 600;
    transition: background 0.15s, color 0.15s;
}

/* Remove element-container spacing between rows */
div[data-testid="element-container"]:has(.roster-header-wrap),
div[data-testid="element-container"]:has(.roster-row-wrap) {
    margin-bottom: 0 !important;
    padding-bottom: 0 !important;
}

/* Invisible overlay button — covers the roster card, transparent, captures click */
.roster-row-wrap { position: relative; }
.roster-row-wrap > div[data-testid="element-container"]:last-child button {
    position: absolute !important;
    inset: 0 !important;
    width: 100% !important;
    height: 100% !important;
    opacity: 0 !important;
    cursor: pointer !important;
    border: none !important;
    background: transparent !important;
    z-index: 10 !important;
}

/* ── PATIENT AVATAR ── */
.avatar {
    width: 36px; height: 36px;
    border-radius: 50%;
    display: inline-flex; align-items: center; justify-content: center;
    font-size: 13px; font-weight: 600;
    color: #fff;
    flex-shrink: 0;
}
.av-blue   { background: #3b82f6; }
.av-teal   { background: #14b8a6; }
.av-violet { background: #8b5cf6; }
.av-rose   { background: #f43f5e; }
.av-amber  { background: #f59e0b; }

.patient-cell { display: flex; align-items: center; gap: 10px; }
.patient-cell-name { font-weight: 600; font-size: 14px; color: #0f172a; }
.patient-cell-meta { font-size: 12px; color: #9ca3af; margin-top: 1px; }

/* ── RISK BADGES ── */
.badge {
    display: inline-flex; align-items: center; gap: 5px;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 12px; font-weight: 600;
    white-space: nowrap;
}
.badge-dot { width: 6px; height: 6px; border-radius: 50%; }
.badge-high   { background: #fef2f2; color: #dc2626; }
.badge-high .badge-dot   { background: #dc2626; }
.badge-medium { background: #fffbeb; color: #d97706; }
.badge-medium .badge-dot { background: #d97706; }
.badge-low    { background: #f0fdf4; color: #16a34a; }
.badge-low .badge-dot    { background: #16a34a; }

/* ── AI SUMMARY CELL ── */
.ai-cell { font-size: 13px; color: #6b7280; line-height: 1.45; }

/* ── MISSED BADGE ── */
.missed-badge {
    display: inline-flex; align-items: center; justify-content: center;
    width: 24px; height: 24px;
    border-radius: 50%;
    background: #fffbeb;
    color: #d97706;
    font-size: 12px; font-weight: 700;
}

/* ── FILTER PILLS ── */
.filter-row { display: flex; gap: 6px; flex-wrap: wrap; }
.filter-pill {
    padding: 6px 16px;
    border-radius: 20px;
    font-size: 13px; font-weight: 500;
    cursor: pointer;
    border: 1px solid #e8e5e0;
    background: #fff;
    color: #6b7280;
    transition: all 0.15s;
}
.filter-pill.active {
    background: #0f172a; color: #fff; border-color: #0f172a;
}

/* ── SECTION HEADER ── */
.section-title { font-size: 20px; font-weight: 700; color: #0f172a; }
.section-sub   { font-size: 13px; color: #9ca3af; margin-top: 2px; }

/* ── PAGE GREETING ── */
.greeting-date { font-size: 13px; color: #9ca3af; }
.greeting-h1 {
    font-size: 32px; font-weight: 800;
    color: #0f172a; margin: 4px 0 8px 0; line-height: 1.2;
}
.greeting-sub { font-size: 14px; color: #6b7280; max-width: 600px; }

/* ── PATIENT DETAIL HEADER ── */
.detail-header {
    background: #fff;
    border: 1px solid #e8e5e0;
    border-radius: 16px;
    padding: 24px 28px;
    margin-bottom: 24px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05);
}
.detail-name {
    font-size: 28px; font-weight: 800; color: #0f172a;
    display: flex; align-items: center; gap: 12px;
    flex-wrap: wrap;
}
.detail-meta { font-size: 14px; color: #6b7280; margin-top: 6px; }

/* ── VITALS ROW ── */
.vitals-row {
    display: flex; gap: 32px; flex-wrap: wrap;
    margin-top: 16px; padding-top: 16px;
    border-top: 1px solid #f3f2f0;
}
.vital-item { text-align: right; }
.vital-label { font-size: 11px; color: #9ca3af; font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase; }
.vital-value { font-size: 20px; font-weight: 700; color: #0f172a; margin-top: 2px; }
.vital-value .trend-up   { color: #dc2626; }
.vital-value .trend-down { color: #16a34a; }

/* ── AI SUMMARY CARD ── */
.ai-card {
    background: linear-gradient(135deg, #eff6ff 0%, #f8faff 100%);
    border: 1px solid #bfdbfe;
    border-radius: 12px;
    padding: 18px 20px;
    margin-bottom: 24px;
}
.ai-card-header {
    display: flex; align-items: center; gap: 8px;
    font-size: 12px; font-weight: 700; letter-spacing: 0.06em;
    text-transform: uppercase; color: #2563eb; margin-bottom: 10px;
}
.ai-card-body { font-size: 14px; color: #374151; line-height: 1.6; }
.ai-card-rationale {
    margin-top: 10px;
    font-size: 12px; color: #6b7280;
    padding: 8px 12px;
    background: rgba(255,255,255,0.7);
    border-radius: 8px;
}

/* ── SUGGESTED ACTION CARD ── */
.action-card {
    background: #fff;
    border: 1px solid #e8e5e0;
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 10px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}
.action-title { font-size: 14px; font-weight: 600; color: #0f172a; }
.action-reason { font-size: 12px; color: #9ca3af; margin-top: 4px; }

/* ── BACK LINK ── */
.back-link {
    font-size: 13px; color: #6b7280; font-weight: 500;
    display: inline-flex; align-items: center; gap: 6px;
    margin-bottom: 16px; cursor: pointer;
}
.back-link:hover { color: #0f172a; }

/* ── DIVIDER ── */
hr { border: none; border-top: 1px solid #e8e5e0 !important; margin: 20px 0 !important; }

/* ── STREAMLIT OVERRIDES ── */
.stTabs [data-baseweb="tab-list"] {
    background: transparent !important;
    gap: 4px !important;
    border-bottom: 1px solid #e8e5e0 !important;
    padding-bottom: 0 !important;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: #6b7280 !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    padding: 8px 16px !important;
    border-radius: 6px 6px 0 0 !important;
    border: none !important;
}
.stTabs [aria-selected="true"] {
    color: #0f172a !important;
    font-weight: 600 !important;
    border-bottom: 2px solid #0f172a !important;
}
.stTabs [data-baseweb="tab-panel"] {
    padding-top: 20px !important;
    background: transparent !important;
}
.stMetric { background: #fff; border: 1px solid #e8e5e0; border-radius: 12px; padding: 14px 16px !important; }
.stButton > button {
    border-radius: 8px !important;
    font-weight: 500 !important;
    font-size: 13px !important;
    border: 1px solid #e8e5e0 !important;
    background: #fff !important;
    color: #374151 !important;
}
.stButton > button:hover {
    background: #f5f3ef !important;
    border-color: #d1d5db !important;
}

/* ── LINE CHART ── */
[data-testid="stVegaLiteChart"] canvas,
[data-testid="stArrowVegaLiteChart"] { border-radius: 12px; }

/* ── ROLE SWITCHER ── */
.role-switcher {
    display: flex;
    margin: 16px 12px 4px 12px;
    background: #f5f3ef;
    border-radius: 10px;
    padding: 3px;
    gap: 2px;
}
.role-btn {
    flex: 1;
    text-align: center;
    padding: 7px 8px;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 500;
    color: #6b7280;
    cursor: pointer;
    transition: all 0.15s;
}
.role-btn.active {
    background: #fff;
    color: #0f172a;
    font-weight: 600;
    box-shadow: 0 1px 4px rgba(0,0,0,0.08);
}

/* ── NURSE FORM CARD ── */
.nurse-form-card {
    background: #fff;
    border: 1px solid #e8e5e0;
    border-radius: 16px;
    padding: 24px 24px 20px 24px;
    margin-bottom: 20px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05);
}
.nurse-form-title {
    font-size: 15px; font-weight: 700; color: #0f172a;
    margin-bottom: 16px;
    display: flex; align-items: center; gap: 8px;
}
.nurse-submit-note {
    font-size: 12px; color: #9ca3af; margin-top: 12px;
}

/* ── SUBMITTED BANNER ── */
.submitted-banner {
    background: #f0fdf4;
    border: 1px solid #bbf7d0;
    border-radius: 10px;
    padding: 12px 16px;
    font-size: 13px;
    color: #16a34a;
    font-weight: 500;
    margin-bottom: 16px;
    display: flex; align-items: center; gap: 8px;
}

/* ── NURSE GREETING ── */
.nurse-greeting-h1 {
    font-size: 26px; font-weight: 800;
    color: #0f172a; margin: 4px 0 6px 0; line-height: 1.2;
}
.nurse-greeting-sub { font-size: 14px; color: #6b7280; }

</style>
""", unsafe_allow_html=True)

# ─── SESSION STATE ────────────────────────────────────────────────────
if "role" not in st.session_state:
    st.session_state.role = "doctor"          # "doctor" | "nurse"
if "page" not in st.session_state:
    st.session_state.page = "dashboard"
if "selected_patient" not in st.session_state:
    st.session_state.selected_patient = None
if "risk_filter" not in st.session_state:
    st.session_state.risk_filter = "all"
if "ai_cache" not in st.session_state:
    st.session_state.ai_cache = {}            # {patient_name: ai_result_dict}
if "nurse_patient" not in st.session_state:
    st.session_state.nurse_patient = None     # patient selected in nurse view
if "nurse_ai_result" not in st.session_state:
    st.session_state.nurse_ai_result = None   # last AI run in nurse view
if "patient_data" not in st.session_state:
    st.session_state.patient_data = {}        # overrides for vitals submitted by nurse
if "doctor_responses" not in st.session_state:
    st.session_state.doctor_responses = {}    # {patient_name: {prescription, instructions, urgency}}
if "nurse_feedback" not in st.session_state:
    st.session_state.nurse_feedback = {}      # {patient_name: "confirmed"|"adjusted"|"false_positive"}

# ─── PATIENT DATA ────────────────────────────────────────────────────
TEST_PATIENTS = {
    "Ramesh Sharma": {
        "initials": "RS", "avatar": "av-rose",
        "age": 72, "gender": "M",
        "condition": "Chronic Diabetes, Hypertension",
        "care_plan_week": 5,
        "heart_rate": 102, "bp_systolic": 155, "bp_diastolic": 95,
        "oxygen_saturation": 93, "temperature": 99.4, "meds_taken": 1,
        "risk_level": "high",
        "last_vital": "155/95 BP", "last_vital_trend": "up",
        "missed_events": 3,
        "ai_summary": "Ramesh's vitals have been trending up over 5 days — rising BP and HR with SpO2 dip. Missed 3 medication windows this week.",
        "nurse_notes": "Patient appeared fatigued and confused during visit. Complained of chest tightness. Refused to eat breakfast. Wife mentioned he woke up twice in the night feeling dizzy. Mobility has declined compared to last week.",
        "vitals_trend": [
            {"day": "Day -4", "heart_rate": 78, "bp_systolic": 132},
            {"day": "Day -3", "heart_rate": 85, "bp_systolic": 138},
            {"day": "Day -2", "heart_rate": 91, "bp_systolic": 145},
            {"day": "Day -1", "heart_rate": 98, "bp_systolic": 150},
            {"day": "Today",  "heart_rate": 102,"bp_systolic": 155},
        ],
    },
    "Sunita Patel": {
        "initials": "SP", "avatar": "av-teal",
        "age": 65, "gender": "F",
        "condition": "Post-surgical Recovery",
        "care_plan_week": 3,
        "heart_rate": 88, "bp_systolic": 138, "bp_diastolic": 85,
        "oxygen_saturation": 96, "temperature": 98.6, "meds_taken": 3,
        "risk_level": "medium",
        "last_vital": "138/85 BP", "last_vital_trend": "up",
        "missed_events": 1,
        "ai_summary": "Sunita is recovering well but missed an evening dose yesterday. Mild pain at incision site. Caregiver not present during today's visit.",
        "nurse_notes": "Patient is recovering well but mentioned mild pain at incision site. Mobility improving slowly. Missed evening dose yesterday — said she forgot. Appetite is moderate. Caregiver not present during visit today.",
        "vitals_trend": [
            {"day": "Day -4", "heart_rate": 82, "bp_systolic": 130},
            {"day": "Day -3", "heart_rate": 84, "bp_systolic": 133},
            {"day": "Day -2", "heart_rate": 85, "bp_systolic": 135},
            {"day": "Day -1", "heart_rate": 87, "bp_systolic": 136},
            {"day": "Today",  "heart_rate": 88, "bp_systolic": 138},
        ],
    },
    "Arjun Mehta": {
        "initials": "AM", "avatar": "av-blue",
        "age": 58, "gender": "M",
        "condition": "Hypertension Management",
        "care_plan_week": 7,
        "heart_rate": 74, "bp_systolic": 126, "bp_diastolic": 80,
        "oxygen_saturation": 98, "temperature": 98.2, "meds_taken": 4,
        "risk_level": "low",
        "last_vital": "126/80 BP", "last_vital_trend": "stable",
        "missed_events": 0,
        "ai_summary": "Arjun is doing exceptionally well — strong medication adherence, stable vitals, and consistent daily exercise. No concerns.",
        "nurse_notes": "Patient in good spirits and fully cooperative. Following diet plan consistently. All medications taken on time. Walked 20 minutes today. Family is engaged and attentive. No complaints. Vitals stable across last three visits.",
        "vitals_trend": [
            {"day": "Day -4", "heart_rate": 77, "bp_systolic": 130},
            {"day": "Day -3", "heart_rate": 76, "bp_systolic": 128},
            {"day": "Day -2", "heart_rate": 75, "bp_systolic": 127},
            {"day": "Day -1", "heart_rate": 75, "bp_systolic": 126},
            {"day": "Today",  "heart_rate": 74, "bp_systolic": 126},
        ],
    },
    "Maria Santos": {
        "initials": "MS", "avatar": "av-amber",
        "age": 68, "gender": "F",
        "condition": "COPD Management",
        "care_plan_week": 4,
        "heart_rate": 96, "bp_systolic": 142, "bp_diastolic": 88,
        "oxygen_saturation": 91, "temperature": 98.4, "meds_taken": 2,
        "risk_level": "high",
        "last_vital": "91% SpO₂", "last_vital_trend": "down",
        "missed_events": 2,
        "ai_summary": "Maria's SpO₂ readings have been trending down this week. Inhalers not used correctly. Lives alone — recommend nurse check-in within 24h.",
        "nurse_notes": "Patient experiencing increased shortness of breath. Cough more frequent. SpO2 readings trending down. Inhalers not being used properly. Lives alone, caregiver visits twice weekly.",
        "vitals_trend": [
            {"day": "Day -4", "heart_rate": 88, "bp_systolic": 130},
            {"day": "Day -3", "heart_rate": 90, "bp_systolic": 135},
            {"day": "Day -2", "heart_rate": 93, "bp_systolic": 138},
            {"day": "Day -1", "heart_rate": 95, "bp_systolic": 140},
            {"day": "Today",  "heart_rate": 96, "bp_systolic": 142},
        ],
    },
    "James Chen": {
        "initials": "JC", "avatar": "av-violet",
        "age": 62, "gender": "M",
        "condition": "Cardiac Recovery",
        "care_plan_week": 2,
        "heart_rate": 72, "bp_systolic": 128, "bp_diastolic": 82,
        "oxygen_saturation": 97, "temperature": 98.5, "meds_taken": 4,
        "risk_level": "low",
        "last_vital": "128/82 BP", "last_vital_trend": "down",
        "missed_events": 0,
        "ai_summary": "Post-cardiac recovery is progressing well. Tolerating rehab program, no chest pain or dyspnea. Fully compliant with medications.",
        "nurse_notes": "Post-cardiac event recovery progressing well. Tolerating cardiac rehab program. No chest pain or dyspnea reported. Compliant with medications and activity restrictions.",
        "vitals_trend": [
            {"day": "Day -4", "heart_rate": 76, "bp_systolic": 132},
            {"day": "Day -3", "heart_rate": 75, "bp_systolic": 130},
            {"day": "Day -2", "heart_rate": 74, "bp_systolic": 129},
            {"day": "Day -1", "heart_rate": 73, "bp_systolic": 128},
            {"day": "Today",  "heart_rate": 72, "bp_systolic": 128},
        ],
    },
}

def get_patient(name):
    """Returns patient data merged with any live nurse-submitted updates."""
    base = TEST_PATIENTS.get(name, {})
    overrides = st.session_state.patient_data.get(name, {})
    return {**base, **overrides}

def get_stats():
    """Compute stats from live patient data (nurse updates included)."""
    live_patients = [get_patient(n) for n in TEST_PATIENTS]
    return {
        "total":        len(live_patients),
        "high_risk":    sum(1 for p in live_patients if p["risk_level"] == "high"),
        "missed_today": sum(p["missed_events"] for p in live_patients),
        "ai_suggestions": len(live_patients) * 3,   # 3 actions per patient
    }

# ─── RAG SETUP ───────────────────────────────────────────────────────
@st.cache_resource
def init_rag():
    client = chromadb.Client()
    ef = OpenAIEmbeddingFunction(api_key=openai_api_key, model_name="text-embedding-3-small")
    collection = client.get_or_create_collection(name="patient_history", embedding_function=ef)
    if collection.count() == 0:
        docs = [
            # Ramesh Sharma — Chronic Diabetes + Hypertension
            "Ramesh Sharma visit Day -4: Vitals stable. HR 78, BP 132/82, SpO2 96%. Patient cooperative. Took all medications on time.",
            "Ramesh Sharma visit Day -3: HR 85, BP 138/86. Mild fatigue. Missed evening dose. Wife reported restlessness overnight.",
            "Ramesh Sharma visit Day -2: HR 91, BP 145/90. SpO2 94%. Patient tired. Complained of mild chest heaviness. Not sleeping well.",
            # Sunita Patel — Post-surgical Recovery
            "Sunita Patel visit Day -4: Post-surgical recovery progressing. Incision clean. HR 82, BP 130/82. Mild discomfort 2/10.",
            "Sunita Patel visit Day -3: Mild swelling around incision. HR 85, BP 135/84. Pain 3/10. Caregiver absent.",
            "Sunita Patel visit Day -2: HR 86, BP 136/84. Evening dose missed again. Appetite reduced. Otherwise cooperative.",
            # Arjun Mehta — Hypertension Management
            "Arjun Mehta visit Day -4: Hypertension controlled. HR 77, BP 130/84. All meds on time. Walked 30 min.",
            "Arjun Mehta visit Day -3: HR 76, BP 128/82. Excellent diet adherence. Family engaged. No concerns.",
            "Arjun Mehta visit Day -2: HR 75, BP 127/80. Vitals improving. Patient in very good spirits. Fully compliant.",
            # Maria Santos — COPD Management
            "Maria Santos visit Day -4: COPD stable. HR 88, BP 130/82. SpO2 95%. Inhaler technique adequate. Lives alone.",
            "Maria Santos visit Day -3: HR 90, BP 135/84. SpO2 93%. Mild shortness of breath in the morning. Cough increased.",
            "Maria Santos visit Day -2: HR 93, BP 138/86. SpO2 92%. Inhaler not used correctly. Reported difficulty breathing at rest. Caregiver not present.",
            # James Chen — Cardiac Recovery
            "James Chen visit Day -4: Post-cardiac recovery. HR 76, BP 132/84. No chest pain. Tolerating cardiac rehab well.",
            "James Chen visit Day -3: HR 75, BP 130/82. Medications fully compliant. Mild fatigue after rehab session — expected.",
            "James Chen visit Day -2: HR 74, BP 129/82. SpO2 97%. Positive mood. No dyspnea or palpitations reported.",
        ]
        metas = [
            {"patient": "Ramesh Sharma"}, {"patient": "Ramesh Sharma"}, {"patient": "Ramesh Sharma"},
            {"patient": "Sunita Patel"},  {"patient": "Sunita Patel"},  {"patient": "Sunita Patel"},
            {"patient": "Arjun Mehta"},   {"patient": "Arjun Mehta"},   {"patient": "Arjun Mehta"},
            {"patient": "Maria Santos"},  {"patient": "Maria Santos"},  {"patient": "Maria Santos"},
            {"patient": "James Chen"},    {"patient": "James Chen"},    {"patient": "James Chen"},
        ]
        ids = [f"v{i}" for i in range(len(docs))]
        collection.add(documents=docs, ids=ids, metadatas=metas)
    return collection


def retrieve_history(collection, name, query, n=3):
    results = collection.query(query_texts=[f"{name}: {query}"], n_results=n, where={"patient": name})
    return results["documents"][0] if results["documents"] else []


# ─── CONFIDENCE SCORER (deterministic — not LLM) ─────────────────────
def calculate_confidence_score(p):
    """
    Returns an integer 0–100 representing clinical risk confidence.
    Based on vitals, medication adherence, and keyword signals.
    No LLM involved — reproducible and auditable.
    """
    score = 0

    # Vitals scoring
    hr = p["heart_rate"]
    sys_bp = p["bp_systolic"]
    spo2 = p["oxygen_saturation"]
    temp = p["temperature"]

    if hr > 100:   score += 25
    elif hr > 90:  score += 15
    elif hr < 50:  score += 20

    if sys_bp > 150:  score += 25
    elif sys_bp > 140: score += 15
    elif sys_bp < 90:  score += 20

    if spo2 < 92:   score += 25
    elif spo2 < 95: score += 15

    if temp > 100.4: score += 10
    elif temp < 96:  score += 10

    # Medication adherence
    meds = p["meds_taken"]
    if meds == 0:   score += 20
    elif meds == 1: score += 15
    elif meds == 2: score += 8

    # Missed events
    missed = p["missed_events"]
    if missed >= 3: score += 10
    elif missed >= 1: score += 5

    # Keyword signals in nurse notes
    notes = p["nurse_notes"].lower()
    HIGH_KEYWORDS = ["chest tightness", "confusion", "dizzy", "shortness of breath",
                     "breathing", "can't breathe", "palpitation", "fatigued", "not sleeping"]
    for kw in HIGH_KEYWORDS:
        if kw in notes:
            score += 5
            break  # cap at one keyword bonus to avoid double-counting

    # Vitals trend — penalise consistent upward trajectory
    trend = p["vitals_trend"]
    if len(trend) >= 3:
        recent_hr = [t["heart_rate"] for t in trend[-3:]]
        if recent_hr[0] < recent_hr[1] < recent_hr[2]:  # strictly increasing
            score += 10

    return min(score, 100)


# ─── AI ASSESSMENT (LLM + RAG) ───────────────────────────────────────
def run_ai_assessment(name, p):
    """
    Full pipeline: RAG retrieval → confidence scorer → GPT-4o clinical reasoning.
    Returns a dict with: summary, risk_level, confidence_score, rationale, actions[]
    Falls back to graceful error dict if OpenAI unavailable.
    """
    if not openai_api_key:
        return _fallback_assessment(p)

    try:
        # 1. Retrieve relevant past visit notes via RAG
        collection = init_rag()
        symptom_query = p["nurse_notes"][:200]
        past_visits = retrieve_history(collection, name, symptom_query, n=3)
        history_text = "\n".join([f"- {v}" for v in past_visits]) if past_visits else "No prior visit history available."

        # 2. Deterministic confidence score
        confidence = calculate_confidence_score(p)

        # 3. Build vitals trend summary
        trend_summary = " → ".join(
            [f"HR {t['heart_rate']}, BP {t['bp_systolic']}" for t in p["vitals_trend"]]
        )

        # 4. Call GPT-4o
        client = openai.OpenAI(api_key=openai_api_key)
        prompt = f"""You are an AI clinical decision support system for home healthcare.
Analyse this patient and produce a structured JSON assessment.

PATIENT: {name}
Age: {p['age']} | Gender: {p['gender']} | Condition: {p['condition']}
Care week: {p['care_plan_week']}

CURRENT VITALS:
- Heart Rate: {p['heart_rate']} bpm
- Blood Pressure: {p['bp_systolic']}/{p['bp_diastolic']} mmHg
- SpO2: {p['oxygen_saturation']}%
- Temperature: {p['temperature']}°F
- Medications taken today: {p['meds_taken']}/4
- Missed events this week: {p['missed_events']}

5-DAY VITALS TREND (oldest → today):
{trend_summary}

NURSE NOTES (today):
{p['nurse_notes']}

RETRIEVED PATIENT HISTORY (RAG):
{history_text}

DETERMINISTIC CONFIDENCE SCORE: {confidence}/100
(0-29 = Low risk, 30-59 = Medium risk, 60-100 = High risk)

Produce a JSON object with exactly these fields:
{{
  "summary": "2-3 sentence clinical narrative for a care coordinator — what is happening and why it matters. Plain English, no jargon.",
  "risk_level": "high" | "medium" | "low",
  "confidence_score": {confidence},
  "rationale": "1-2 sentences: the 2-3 most important signals driving this risk level. Be specific — cite actual values.",
  "actions": [
    {{
      "title": "Short action title (max 8 words)",
      "urgency": "high" | "medium" | "low",
      "clinical_reason": "2-3 sentences explaining WHY this action is needed right now, referencing the patient's specific vitals, trends, or nurse note observations. Be clinical and specific.",
      "steps": [
        "Step 1: Concrete, specific instruction the nurse should do first",
        "Step 2: Follow-up action with specific detail",
        "Step 3: What to document or communicate after"
      ],
      "escalate_if": "One clear sentence: the specific sign or reading that should trigger an immediate call to the doctor."
    }},
    {{
      "title": "...",
      "urgency": "...",
      "clinical_reason": "...",
      "steps": ["...", "...", "..."],
      "escalate_if": "..."
    }},
    {{
      "title": "...",
      "urgency": "...",
      "clinical_reason": "...",
      "steps": ["...", "...", "..."],
      "escalate_if": "..."
    }}
  ]
}}

Rules:
- actions must have exactly 3 items
- Each action must have exactly 3 steps — specific, actionable, written for a field nurse
- clinical_reason must cite actual values from this patient's data (e.g. "HR has risen from 78 to 102 over 5 days")
- escalate_if must be a concrete threshold or observation, not generic advice
- risk_level must match the confidence score bands above
- confidence_score must equal {confidence} exactly
- Return only valid JSON — no markdown, no explanation outside the JSON
"""
        resp = client.chat.completions.create(
            model="gpt-4o",
            response_format={"type": "json_object"},
            temperature=0,
            messages=[
                {"role": "system", "content": "You are a clinical AI assistant. Return only valid JSON."},
                {"role": "user",   "content": prompt}
            ]
        )
        result = json.loads(resp.choices[0].message.content)
        result["confidence_score"] = confidence   # enforce deterministic score
        result["ai_powered"] = True
        return result

    except Exception as e:
        return _fallback_assessment(p, error=str(e))


def _fallback_assessment(p, error=None):
    """Graceful fallback when OpenAI is unavailable."""
    confidence = calculate_confidence_score(p)
    risk = "high" if confidence >= 60 else ("medium" if confidence >= 30 else "low")
    actions_map = {
        "high": [
            {
                "title": "Immediate vitals check and doctor alert",
                "urgency": "high",
                "clinical_reason": "Multiple high-risk signals detected: elevated heart rate and blood pressure trending upward over 5 days, low SpO₂, and missed medication doses. Combined, these indicate potential decompensation requiring urgent medical review.",
                "steps": [
                    "Re-check BP, HR, and SpO₂ now and record exact readings with timestamp",
                    "Call the attending doctor immediately and report current vitals, 5-day trend, and missed medication count",
                    "Document call outcome in patient record and stay with patient until doctor's instructions are received",
                ],
                "escalate_if": "HR exceeds 110 bpm, SpO₂ drops below 90%, or patient reports chest pain, severe dizziness, or difficulty breathing."
            },
            {
                "title": "Medication reconciliation and adherence support",
                "urgency": "high",
                "clinical_reason": "Missed medication doses are directly contributing to unstable vitals. Without addressing the adherence gap, clinical interventions will have limited effect. Root cause of non-adherence must be identified today.",
                "steps": [
                    "Physically locate and count remaining medications to confirm actual doses missed vs patient-reported",
                    "Ask the patient directly: 'What made it hard to take your medication?' — listen for side effects, confusion, cost, or caregiver absence",
                    "Administer or supervise today's missed dose if clinically appropriate and document; flag caregiver if patient cannot self-administer",
                ],
                "escalate_if": "Patient has missed 3 or more consecutive doses of a cardiac or blood pressure medication — escalate immediately regardless of current vitals."
            },
            {
                "title": "Schedule daily nurse visit for next 3 days",
                "urgency": "medium",
                "clinical_reason": "The current visit cadence is insufficient given the worsening 5-day trend. Daily in-person monitoring is needed to catch further deterioration early and provide hands-on medication support until vitals stabilise.",
                "steps": [
                    "Confirm next visit time with patient and caregiver before leaving — schedule for same time tomorrow",
                    "Set a shared reminder with the care coordinator for daily vitals logging for the next 3 days",
                    "Brief the family caregiver on warning signs to watch overnight: unusual confusion, difficulty breathing, or inability to stand",
                ],
                "escalate_if": "Vitals worsen between scheduled visits — instruct caregiver to call emergency services and notify the care team immediately."
            },
        ],
        "medium": [
            {
                "title": "Follow-up call within 48 hours",
                "urgency": "medium",
                "clinical_reason": "A missed medication window and mildly elevated vitals suggest early adherence issues that, if uncorrected, can escalate to high-risk status within days. A timely check-in can catch the drift before it becomes a crisis.",
                "steps": [
                    "Schedule a 10-minute check-in call within 48 hours to confirm medication adherence and ask about any new symptoms",
                    "During the call, ask the patient to read their BP monitor if available and record the value",
                    "If patient does not answer, escalate to caregiver contact and log the missed check-in",
                ],
                "escalate_if": "Patient reports new symptoms (dizziness, shortness of breath, chest discomfort) or BP reading is above 150/90 during the call."
            },
            {
                "title": "Caregiver briefing and medication reminder setup",
                "urgency": "medium",
                "clinical_reason": "Medication adherence is slipping and a caregiver may not be aware of the pattern. Engaging the caregiver as an active partner in adherence — rather than just a presence — is the highest-leverage intervention for medium-risk patients.",
                "steps": [
                    "Call or meet the patient's primary caregiver today and share the missed dose history — be specific about timing and count",
                    "Set up a daily medication alarm on the patient's phone or a physical pill organiser if not already in place",
                    "Ask the caregiver to send a WhatsApp confirmation each morning once the patient takes their first dose this week",
                ],
                "escalate_if": "Caregiver is unavailable or unable to provide supervision, and patient lives alone — escalate to care coordinator to arrange a nurse visit."
            },
            {
                "title": "Daily vitals self-monitoring for 5 days",
                "urgency": "low",
                "clinical_reason": "The upward trend in vitals is mild but consistent. Without a monitoring structure, the trend may go unnoticed until it reaches high-risk territory. Structured self-monitoring creates an early warning system.",
                "steps": [
                    "Show the patient how to correctly use their BP cuff and oximeter — observe one reading before leaving",
                    "Ask them to log readings each morning in a notebook or WhatsApp message to the care coordinator",
                    "Review the 5-day log at the next visit and compare against today's baseline",
                ],
                "escalate_if": "Any single reading shows systolic BP above 155 mmHg, HR above 100 bpm, or SpO₂ below 93%."
            },
        ],
        "low": [
            {
                "title": "Confirm care plan is on track",
                "urgency": "low",
                "clinical_reason": "Vitals are stable and medication adherence is strong. This visit is an opportunity to reinforce positive behaviour and identify any early concerns before they become issues.",
                "steps": [
                    "Review the care plan with the patient — confirm diet, exercise, and medication schedule are being followed as prescribed",
                    "Ask one open-ended question: 'Is there anything feeling different or uncomfortable lately?' — listen for subtle early signals",
                    "Update the care plan log and note any patient-reported changes, even if minor",
                ],
                "escalate_if": "Patient reports any new symptom not present in the last visit — even if vitals appear stable."
            },
            {
                "title": "Positive reinforcement and family update",
                "urgency": "low",
                "clinical_reason": "Patients with strong adherence are more likely to maintain it when their progress is acknowledged. Sharing positive updates with the family caregiver also sustains their engagement and vigilance.",
                "steps": [
                    "Tell the patient explicitly: 'Your vitals look great and your adherence has been excellent — keep it up'",
                    "Send a brief update to the family caregiver via WhatsApp or phone: 'Today's visit went well, [Patient] is on track'",
                    "Log the positive outcome in the patient record to build the trend history",
                ],
                "escalate_if": "Family caregiver raises concerns about behaviour changes or night-time symptoms not visible during daytime visits."
            },
            {
                "title": "Schedule next routine visit",
                "urgency": "low",
                "clinical_reason": "Low-risk patients still benefit from scheduled regular visits to maintain continuity of care and catch any gradual changes early. A consistent cadence builds trust and compliance.",
                "steps": [
                    "Confirm the next scheduled visit date with the patient before leaving — write it down for them",
                    "Ensure the care coordinator has the next visit on their calendar and there are no scheduling gaps",
                    "Remind the patient to call the helpline number if anything changes before the next visit",
                ],
                "escalate_if": "Patient or caregiver is unavailable at the next scheduled visit — do not leave without rescheduling within 48 hours."
            },
        ],
    }
    return {
        "summary": p["ai_summary"],
        "risk_level": risk,
        "confidence_score": confidence,
        "rationale": f"Confidence score: {confidence}/100 based on vitals, medication adherence, and nurse note signals.",
        "actions": actions_map[risk],
        "ai_powered": False,
        "error": error,
    }


# ─── HELPERS ─────────────────────────────────────────────────────────
def risk_badge(level):
    label = {"high": "High risk", "medium": "Medium", "low": "Low"}[level]
    return f'<span class="badge badge-{level}"><span class="badge-dot"></span>{label}</span>'

def trend_arrow(t):
    return {"up": "↑", "down": "↓", "stable": "—"}.get(t, "—")


# ─── SIDEBAR ─────────────────────────────────────────────────────────
ICON_PATIENTS = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>'
ICON_BELL    = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>'
ICON_HEART   = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>'
ICON_ACTIVITY= '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>'

NAV_ITEMS = [
    ("Patients",    "dashboard",  ICON_PATIENTS),
    ("Alert Inbox", "alerts",     ICON_BELL),
    ("Care Plans",  "care_plans", ICON_HEART),
    ("Activity",    "activity",   ICON_ACTIVITY),
]

with st.sidebar:
    # ── Logo
    st.markdown("""
    <div class="sidebar-logo-wrap">
        <div class="sidebar-logo-icon">✦</div>
        <div>
            <div class="sidebar-logo-name">Apollo SEVA</div>
            <div class="sidebar-logo-sub">AI Care Intelligence</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Role switcher — single set of styled Streamlit buttons, no HTML overlay trick
    st.markdown('<div class="sidebar-section-label">Viewing as</div>', unsafe_allow_html=True)
    rc1, rc2 = st.columns(2)
    with rc1:
        nurse_type = "primary" if st.session_state.role == "nurse" else "secondary"
        if st.button("🩺 Nurse", key="role_nurse", use_container_width=True,
                     type=nurse_type):
            st.session_state.role = "nurse"
            st.session_state.nurse_ai_result = None
            if not st.session_state.nurse_patient:
                st.session_state.nurse_patient = list(TEST_PATIENTS.keys())[0]
            st.rerun()
    with rc2:
        doc_type = "primary" if st.session_state.role == "doctor" else "secondary"
        if st.button("👨‍⚕️ Doctor", key="role_doctor", use_container_width=True,
                     type=doc_type):
            st.session_state.role = "doctor"
            st.session_state.page = "dashboard"
            st.rerun()

    st.markdown("<hr style='margin:12px 0 4px 0;'>", unsafe_allow_html=True)

    # ── Role-specific nav
    if st.session_state.role == "doctor":
        st.markdown('<div class="sidebar-section-label">Workspace</div>', unsafe_allow_html=True)
        for label, pg, icon in NAV_ITEMS:
            active_cls = "active" if st.session_state.page == pg else ""
            st.markdown(f"""
            <div class="nav-item-html {active_cls}">
                {icon}
                <span>{label}</span>
            </div>
            """, unsafe_allow_html=True)
            if st.button(label, key=f"nav_{pg}", use_container_width=True):
                st.session_state.page = pg
                st.session_state.selected_patient = None
                st.rerun()

    else:
        # Nurse nav — one button per patient, no radio tricks
        st.markdown('<div class="sidebar-section-label">My Patients</div>', unsafe_allow_html=True)
        patient_names = list(TEST_PATIENTS.keys())
        for pname in patient_names:
            rl  = get_patient(pname)["risk_level"]
            dot = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(rl, "⚪")
            tick = " ✓" if pname in st.session_state.patient_data else ""
            label = f"{dot}  {pname}{tick}"
            active = (pname == st.session_state.nurse_patient)
            css_cls = "patient-nav-btn-active" if active else "patient-nav-btn"
            st.markdown(f'<div class="{css_cls}">', unsafe_allow_html=True)
            if st.button(label, key=f"pnav_{pname}", use_container_width=True):
                st.session_state.nurse_patient = pname
                st.session_state.nurse_ai_result = None
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    # ── User chip at bottom — changes by role
    if st.session_state.role == "nurse":
        user_initials, user_name, user_role = "NP", "Nurse Priya", "Field Nurse"
    else:
        user_initials, user_name, user_role = "DR", "Dr. Rivera", "Care Coordinator"

    st.markdown(
        f'<div style="height:40px;"></div>'
        f'<div class="sidebar-user-wrap">'
        f'<div class="sidebar-user-avatar">{user_initials}</div>'
        f'<div><div class="sidebar-user-name">{user_name}</div>'
        f'<div class="sidebar-user-role">{user_role}</div></div>'
        f'</div>',
        unsafe_allow_html=True
    )


# ─── TOP BAR (rendered at top of each page) ──────────────────────────
def render_topbar():
    role = st.session_state.role
    user_name = "Nurse Priya" if role == "nurse" else "Dr. Rivera"
    user_role = "Field Nurse"  if role == "nurse" else "Care Coordinator"
    user_init = "NP"           if role == "nurse" else "DR"

    # Top bar HTML (purely visual)
    st.markdown(f"""
    <div class="top-bar">
        <div class="top-bar-search">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#9ca3af" stroke-width="2"
                 stroke-linecap="round" stroke-linejoin="round">
                <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
            </svg>
            <span>Search patients, notes, transcripts...</span>
        </div>
        <div class="top-bar-right">
            <div class="top-bar-bell">
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#6b7280" stroke-width="2"
                     stroke-linecap="round" stroke-linejoin="round">
                    <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/>
                    <path d="M13.73 21a2 2 0 0 1-3.46 0"/>
                </svg>
                <div class="top-bar-bell-dot"></div>
            </div>
            <div class="top-bar-user">
                <div>
                    <div class="top-bar-user-text-name">{user_name}</div>
                    <div class="top-bar-user-text-role">{user_role}</div>
                </div>
                <div class="sidebar-user-avatar" style="width:34px;height:34px;">{user_init}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Role switcher in top bar — always reachable
    tb1, tb2, tb_spacer = st.columns([0.8, 0.8, 8])
    with tb1:
        t = "primary" if role == "nurse" else "secondary"
        if st.button("🩺 Nurse", key="tb_nurse", use_container_width=True, type=t):
            st.session_state.role = "nurse"
            st.session_state.nurse_ai_result = None
            if not st.session_state.nurse_patient:
                st.session_state.nurse_patient = list(TEST_PATIENTS.keys())[0]
            st.rerun()
    with tb2:
        t = "primary" if role == "doctor" else "secondary"
        if st.button("👨‍⚕️ Doctor", key="tb_doctor", use_container_width=True, type=t):
            st.session_state.role = "doctor"
            st.session_state.page = "dashboard"
            st.rerun()


# ─── PAGE: DASHBOARD ─────────────────────────────────────────────────
def page_dashboard():
    render_topbar()
    live_stats = get_stats()
    nurse_updates = len(st.session_state.patient_data)
    update_note = f" {nurse_updates} patient(s) updated by field nurse." if nurse_updates else ""
    st.markdown(f"""
    <div style="margin-bottom:32px;">
        <div class="greeting-date">Today's overview</div>
        <div class="greeting-h1">Good morning, Dr. Rivera.</div>
        <div class="greeting-sub">
            {live_stats['high_risk']} patient(s) need attention today.
            Apollo SEVA has prepared {live_stats['ai_suggestions']} suggested actions across your panel.{update_note}
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Stat cards — live data
    STATS = get_stats()
    c1, c2, c3, c4 = st.columns(4)
    cards = [
        (c1, "TOTAL PATIENTS",      STATS["total"],          "👥", "icon-blue"),
        (c2, "HIGH RISK",           STATS["high_risk"],      "⚠️", "icon-red"),
        (c3, "MISSED EVENTS · 24H", STATS["missed_today"],   "❤️", "icon-amber"),
        (c4, "AI SUGGESTIONS",      STATS["ai_suggestions"], "✨", "icon-purple"),
    ]
    for col, label, val, icon, icon_cls in cards:
        with col:
            st.markdown(f"""
            <div class="stat-card">
                <div>
                    <div class="stat-label">{label}</div>
                    <div class="stat-value">{val}</div>
                </div>
                <div class="stat-icon {icon_cls}">{icon}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<div style='height:32px'></div>", unsafe_allow_html=True)

    # ── Roster header + filters
    col_left, col_right = st.columns([1, 1])
    with col_left:
        st.markdown('<div class="section-title">Patient roster</div><div class="section-sub">Sorted by risk and recent signals</div>', unsafe_allow_html=True)
    with col_right:
        f1, f2, f3, f4 = st.columns(4)
        filters = [("all", "All patients"), ("high", "High risk"), ("medium", "Medium"), ("low", "Low")]
        for col, (fid, flabel) in zip([f1, f2, f3, f4], filters):
            with col:
                if st.button(flabel, key=f"f_{fid}", use_container_width=True):
                    st.session_state.risk_filter = fid
                    st.rerun()

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # ── Patient table — use live data (nurse updates override base data)
    current_filter = st.session_state.risk_filter
    filtered = {k: get_patient(k) for k in TEST_PATIENTS
                if current_filter == "all" or get_patient(k)["risk_level"] == current_filter}

    # ── Table header
    st.markdown(
        '<div class="roster-header-wrap">'
        '<div class="roster-header">'
        '<div>Patient</div><div>Condition</div><div>Risk</div>'
        '<div>Last vital</div><div>Missed</div><div>AI summary</div><div></div>'
        '</div></div>',
        unsafe_allow_html=True
    )

    # ── Rows — HTML for visual content, explicit Open button at right
    patient_list = list(filtered.items())
    for idx, (name, p) in enumerate(patient_list):
        missed_html = (
            f'<span class="missed-badge">{p["missed_events"]}</span>'
            if p["missed_events"] > 0
            else '<span style="color:#9ca3af;font-size:13px;">—</span>'
        )
        trend_sym   = trend_arrow(p["last_vital_trend"])
        trend_color = {"up": "#dc2626", "down": "#16a34a", "stable": "#6b7280"}[p["last_vital_trend"]]
        extra_cls   = "roster-row-last" if idx == len(patient_list) - 1 else ""
        nurse_badge = (
            "<span style='display:inline-block;margin-top:4px;font-size:11px;font-weight:600;"
            "color:#2563eb;background:#eff6ff;padding:2px 8px;border-radius:20px;'>↑ Updated</span>"
            if name in st.session_state.patient_data else ""
        )

        # Single full-width card — arrow lives INSIDE the HTML row.
        # An invisible Streamlit button overlays the entire card to capture clicks.
        st.markdown('<div class="roster-row-wrap">', unsafe_allow_html=True)
        st.markdown(
            f'<div class="roster-row {extra_cls}">'
            f'<div class="patient-cell">'
            f'<div class="avatar {p["avatar"]}">{p["initials"]}</div>'
            f'<div><div class="patient-cell-name">{name}</div>'
            f'<div class="patient-cell-meta">{p["age"]} · {p["gender"]}</div></div>'
            f'</div>'
            f'<div style="font-size:13px;color:#6b7280;">{p["condition"]}</div>'
            f'<div>{risk_badge(p["risk_level"])}</div>'
            f'<div style="font-size:13px;">'
            f'<span style="font-weight:600;color:#0f172a;">{p["last_vital"]}</span>'
            f'<span style="color:{trend_color};margin-left:4px;">{trend_sym}</span>'
            f'</div>'
            f'<div>{missed_html}</div>'
            f'<div class="ai-cell">{p["ai_summary"][:65]}… {nurse_badge}</div>'
            f'<div><span class="roster-arrow">→</span></div>'
            f'</div>',
            unsafe_allow_html=True
        )
        # Invisible overlay button — 0 opacity, covers the whole card
        if st.button("open", key=f"row_{name}", use_container_width=True):
            st.session_state.selected_patient = name
            st.session_state.page = "patient_detail"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)


# ─── PAGE: PATIENT DETAIL ────────────────────────────────────────────
def page_patient_detail():
    render_topbar()
    if not st.session_state.selected_patient:
        st.error("No patient selected.")
        return

    name = st.session_state.selected_patient
    p = get_patient(name)
    if not p:
        st.error("Patient not found.")
        return

    if st.button("← Back to roster", key="back"):
        st.session_state.page = "dashboard"
        st.session_state.selected_patient = None
        st.rerun()

    # ── Detail header
    trend_sym  = trend_arrow(p["last_vital_trend"])
    trend_col  = {"up": "#dc2626", "down": "#16a34a", "stable": "#9ca3af"}[p["last_vital_trend"]]
    last_contact = "1 day"

    st.markdown(f"""
    <div class="detail-header">
        <div class="detail-name">
            {name}
            {risk_badge(p['risk_level'])}
        </div>
        <div class="detail-meta">{p['age']} · {p['gender']} · {p['condition']}</div>
        <div class="vitals-row">
            <div class="vital-item">
                <div class="vital-label">BP</div>
                <div class="vital-value">{p['bp_systolic']}/{p['bp_diastolic']}
                    <span style="color:{trend_col};font-size:14px;"> {trend_sym}</span>
                </div>
            </div>
            <div class="vital-item">
                <div class="vital-label">HR</div>
                <div class="vital-value">{p['heart_rate']} <span style="font-size:13px;color:#9ca3af;font-weight:400;">bpm</span></div>
            </div>
            <div class="vital-item">
                <div class="vital-label">SpO₂</div>
                <div class="vital-value">{p['oxygen_saturation']}%
                    {'<span style="color:#dc2626;font-size:14px;"> ↓</span>' if p['oxygen_saturation'] < 95 else ''}
                </div>
            </div>
            <div class="vital-item">
                <div class="vital-label">Last contact</div>
                <div class="vital-value" style="font-size:16px;">{last_contact}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Run AI assessment (cached per patient so it doesn't re-fire on rerender)
    if name not in st.session_state.ai_cache:
        with st.spinner("✦ Apollo SEVA is analysing this patient…"):
            st.session_state.ai_cache[name] = run_ai_assessment(name, p)
    ai = st.session_state.ai_cache[name]

    # ── Two-column layout: tabs + suggested actions
    main_col, side_col = st.columns([2.5, 1])

    with main_col:
        # AI Summary card — powered by LLM output
        ai_label = "✦ Apollo SEVA Assessment" if ai.get("ai_powered") else "✦ Apollo SEVA Assessment (offline)"
        confidence = ai.get("confidence_score", 0)
        conf_color = "#dc2626" if confidence >= 60 else ("#d97706" if confidence >= 30 else "#16a34a")
        if ai.get("error"):
            st.warning(f"OpenAI error: {ai['error']}", icon="⚠️")
        ai_summary   = ai.get('summary', p['ai_summary'])
        ai_rationale = ai.get('rationale', f"Vitals trending over 5 days · {p['missed_events']} missed medication window(s) · SpO₂ {p['oxygen_saturation']}%")
        st.markdown(
            f'<div class="ai-card">'
            f'<div class="ai-card-header">{ai_label}'
            f'<span style="margin-left:auto;font-size:11px;background:rgba(255,255,255,0.8);'
            f'padding:2px 10px;border-radius:20px;color:{conf_color};font-weight:700;">'
            f'Confidence {confidence}%</span></div>'
            f'<div class="ai-card-body">{ai_summary}</div>'
            f'<div class="ai-card-rationale"><strong>Risk rationale:</strong> {ai_rationale}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

        tab1, tab2, tab3 = st.tabs(["Overview", "Vitals", "Notes"])

        with tab1:
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"""
                **Age:** {p['age']}
                **Gender:** {p['gender']}
                **Condition:** {p['condition']}
                **Care Week:** {p['care_plan_week']}
                """)
            with c2:
                st.markdown(f"""
                **Meds Today:** {p['meds_taken']}/4
                **Temperature:** {p['temperature']}°F
                **Risk Level:** {ai.get('risk_level', p['risk_level']).title()}
                **Missed Events:** {p['missed_events']}
                """)

        with tab2:
            df = pd.DataFrame(p["vitals_trend"])
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df["day"], y=df["bp_systolic"],
                name="BP Systolic", line=dict(color="#1e3a5f", width=2.5),
                mode="lines+markers", marker=dict(size=5)
            ))
            fig.add_trace(go.Scatter(
                x=df["day"], y=df["heart_rate"],
                name="Heart Rate", line=dict(color="#16a34a", width=2.5),
                mode="lines+markers", marker=dict(size=5)
            ))
            fig.update_layout(
                height=280,
                margin=dict(l=0, r=0, t=8, b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter", size=12, color="#6b7280"),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                xaxis=dict(showgrid=False, zeroline=False),
                yaxis=dict(showgrid=True, gridcolor="#f3f2f0", zeroline=False),
            )
            st.plotly_chart(fig, use_container_width=True)

        with tab3:
            st.text_area("Nurse notes", value=p["nurse_notes"], height=180, disabled=True)

        # ── Doctor's Prescription / Response to Nurse ─────────────────
        st.divider()
        existing_resp = st.session_state.doctor_responses.get(name)

        if existing_resp:
            # Show the submitted response with option to update
            urg      = existing_resp.get("urgency", "Routine")
            urg_col  = {"Urgent": "#dc2626", "Priority": "#d97706", "Routine": "#16a34a"}.get(urg, "#6b7280")
            rx_text  = existing_resp.get("prescription", "")
            ins_text = existing_resp.get("instructions", "")
            st.markdown(
                f'<div style="background:#f0fdf4;border:1px solid #bbf7d0;border-radius:12px;padding:18px 20px;margin-bottom:12px;">'
                f'<div style="display:flex;align-items:center;gap:10px;margin-bottom:14px;">'
                f'<span style="font-size:15px;font-weight:700;color:#15803d;">✓ Response submitted to Nurse Priya</span>'
                f'<span style="margin-left:auto;font-size:10px;font-weight:700;color:{urg_col};'
                f'text-transform:uppercase;background:rgba(0,0,0,0.06);padding:2px 8px;border-radius:20px;">{urg}</span>'
                f'</div>'
                + (f'<div style="margin-bottom:12px;">'
                   f'<div style="font-size:11px;font-weight:700;color:#6b7280;text-transform:uppercase;letter-spacing:.05em;margin-bottom:4px;">Prescription</div>'
                   f'<div style="font-size:13px;color:#1e3a5f;line-height:1.6;">{rx_text.replace(chr(10), "<br>")}</div>'
                   f'</div>' if rx_text else "")
                + (f'<div>'
                   f'<div style="font-size:11px;font-weight:700;color:#6b7280;text-transform:uppercase;letter-spacing:.05em;margin-bottom:4px;">Instructions to Nurse</div>'
                   f'<div style="font-size:13px;color:#374151;line-height:1.6;">{ins_text.replace(chr(10), "<br>")}</div>'
                   f'</div>' if ins_text else "")
                + f'</div>',
                unsafe_allow_html=True
            )
            # Notification placeholders
            d_urg     = existing_resp.get("urgency", "Routine")
            wa_nurse  = f"Dr. Rivera sent a {d_urg.lower()} prescription for {name}. Please review before your next visit."
            sms_fam   = f"Dr. Rivera has reviewed {name}'s latest health report and updated the care plan." if d_urg == "Routine" else f"⚠️ Dr. Rivera has issued a {d_urg.lower()} care instruction for {name}. Nurse Priya has been alerted."
            st.markdown(
                f'<div style="margin-top:14px;">'
                f'<div style="font-size:11px;font-weight:700;color:#9ca3af;text-transform:uppercase;letter-spacing:.05em;margin-bottom:8px;">Notifications sent</div>'
                f'<div style="display:flex;flex-direction:column;gap:8px;">'
                f'<div style="display:flex;align-items:flex-start;gap:10px;background:#fff;border:1px solid #e8e5e0;border-radius:8px;padding:10px 14px;">'
                f'<span style="font-size:16px;">💬</span>'
                f'<div><div style="font-size:12px;font-weight:700;color:#25d366;">WhatsApp → Nurse Priya</div>'
                f'<div style="font-size:12px;color:#374151;margin-top:2px;">{wa_nurse}</div></div>'
                f'<span style="margin-left:auto;font-size:10px;color:#9ca3af;white-space:nowrap;">Just now</span></div>'
                f'<div style="display:flex;align-items:flex-start;gap:10px;background:#fff;border:1px solid #e8e5e0;border-radius:8px;padding:10px 14px;">'
                f'<span style="font-size:16px;">📱</span>'
                f'<div><div style="font-size:12px;font-weight:700;color:#2563eb;">SMS → Family Caregiver</div>'
                f'<div style="font-size:12px;color:#374151;margin-top:2px;">{sms_fam}</div></div>'
                f'<span style="margin-left:auto;font-size:10px;color:#9ca3af;white-space:nowrap;">Just now</span></div>'
                f'</div></div>',
                unsafe_allow_html=True
            )
            if st.button("✏️  Update Response", key=f"update_resp_{name}"):
                del st.session_state.doctor_responses[name]
                st.rerun()

        else:
            # Nurse hasn't submitted yet OR doctor hasn't responded
            nurse_submitted = name in st.session_state.patient_data
            st.markdown(
                '<p style="font-size:15px;font-weight:700;color:#0f172a;margin-bottom:4px;">📋 Write Prescription for Nurse</p>'
                + ('<p style="font-size:12px;color:#6b7280;margin-bottom:14px;">Based on the AI assessment and nurse\'s visit report — send your clinical response back to Nurse Priya.</p>'
                   if nurse_submitted else
                   '<p style="font-size:12px;color:#d97706;margin-bottom:14px;">⚠️ Nurse has not submitted today\'s visit yet. You can still write a standing instruction.</p>'),
                unsafe_allow_html=True
            )
            urg_opt = st.selectbox(
                "Response urgency", ["Routine", "Priority", "Urgent"],
                key=f"resp_urg_{name}",
                help="Routine = next scheduled visit · Priority = within 24h · Urgent = immediate action"
            )
            rx_input = st.text_area(
                "Prescription / Medication Changes",
                height=110,
                key=f"resp_rx_{name}",
                placeholder="e.g. Increase Amlodipine to 10mg daily. Add Furosemide 20mg if BP remains >160 systolic after 3 days..."
            )
            inst_input = st.text_area(
                "Instructions to Nurse",
                height=110,
                key=f"resp_inst_{name}",
                placeholder="e.g. Check BP at every visit for the next 7 days. Ensure patient takes evening medication before leaving. Call me if SpO₂ drops below 92%..."
            )
            submit_col, _ = st.columns([1, 1])
            with submit_col:
                if st.button("📤  Submit to Nurse Priya", type="primary",
                             key=f"submit_resp_{name}", use_container_width=True):
                    if rx_input.strip() or inst_input.strip():
                        st.session_state.doctor_responses[name] = {
                            "urgency":      urg_opt,
                            "prescription": rx_input.strip(),
                            "instructions": inst_input.strip(),
                        }
                        st.session_state.doctor_responses[name]["notified"] = True
                        st.rerun()
                    else:
                        st.warning("Please enter a prescription or instructions before submitting.")

    with side_col:
        # Doctor sees the AI-guided care actions from the nurse's visit — read-only
        nurse_submitted = name in st.session_state.patient_data
        st.markdown("""
        <div style="font-size:15px;font-weight:700;color:#0f172a;margin-bottom:4px;">
            Today's care actions
        </div>
        <div style="font-size:12px;color:#9ca3af;margin-bottom:12px;">
            AI-guided actions from field nurse's visit
        </div>
        """, unsafe_allow_html=True)

        if nurse_submitted:
            # Show the AI actions that were generated during the nurse's visit
            actions = ai.get("actions", [])
            st.markdown("""
            <div style="font-size:12px;color:#16a34a;font-weight:500;margin-bottom:12px;">
                ✓ Nurse visit submitted today
            </div>
            """, unsafe_allow_html=True)
            for action in actions:
                title   = action.get("title",   "Action")
                reason  = action.get("reason",  "")
                urgency = action.get("urgency", "low")
                st.markdown(f"""
                <div class="action-card">
                    <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;">
                        <div class="action-title">{title}</div>
                        {risk_badge(urgency)}
                    </div>
                    <div class="action-reason">{reason}</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            # No nurse visit yet — show a neutral placeholder
            st.markdown("""
            <div style="font-size:12px;color:#9ca3af;margin-bottom:16px;">
                No nurse visit logged today
            </div>
            """, unsafe_allow_html=True)
            st.markdown(f"""
            <div style="background:#fafaf9;border:1px dashed #e8e5e0;border-radius:12px;
                        padding:20px 16px;text-align:center;">
                <div style="font-size:13px;color:#9ca3af;line-height:1.6;">
                    Actions will appear here once the field nurse logs today's visit for {name}.
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Patient info panel below
        st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
        st.markdown('<p style="font-size:15px;font-weight:700;color:#0f172a;margin-bottom:12px;">Patient details</p>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="action-card">'
            f'<div style="font-size:12px;color:#9ca3af;margin-bottom:8px;font-weight:600;'
            f'letter-spacing:.05em;text-transform:uppercase;">Overview</div>'
            f'<div style="font-size:13px;color:#374151;line-height:2;">'
            f'<b>Meds today:</b> {p["meds_taken"]}/4<br>'
            f'<b>Temp:</b> {p["temperature"]}°F<br>'
            f'<b>Missed events:</b> {p["missed_events"]}<br>'
            f'<b>Care week:</b> {p["care_plan_week"]}'
            f'</div></div>',
            unsafe_allow_html=True
        )


# ─── STUB PAGES ──────────────────────────────────────────────────────
def page_stub(title, sub):
    render_topbar()
    st.markdown(f"""
    <div style="margin-bottom:24px;">
        <div class="section-title">{title}</div>
        <div class="section-sub">{sub}</div>
    </div>
    """, unsafe_allow_html=True)
    st.info("Coming soon.")


# ─── PAGE: NURSE VIEW ────────────────────────────────────────────────
def page_nurse():
    render_topbar()

    # Ensure a patient is selected
    if not st.session_state.nurse_patient:
        st.session_state.nurse_patient = list(TEST_PATIENTS.keys())[0]
    name = st.session_state.nurse_patient

    # Merge base data with any live updates already submitted
    base = TEST_PATIENTS[name]
    live = {**base, **st.session_state.patient_data.get(name, {})}

    # ── Greeting
    st.markdown(
        f'<div style="margin-bottom:28px;">'
        f'<div class="greeting-date">Field visit log</div>'
        f'<div class="nurse-greeting-h1">Log today\'s visit</div>'
        f'<div class="nurse-greeting-sub">Enter {name}\'s vitals and notes — Apollo SEVA will generate a risk assessment and suggested actions.</div>'
        f'</div>',
        unsafe_allow_html=True
    )

    # ── Submission banner
    if name in st.session_state.patient_data:
        st.markdown('<div class="submitted-banner">✓ Visit submitted — Doctor\'s view has been updated with your latest data.</div>', unsafe_allow_html=True)

    # ── Patient quick-info strip
    rl = live["risk_level"]
    st.markdown(
        f'<div style="background:#fff;border:1px solid #e8e5e0;border-radius:12px;'
        f'padding:16px 20px;margin-bottom:20px;display:flex;align-items:center;'
        f'gap:16px;box-shadow:0 1px 4px rgba(0,0,0,0.04);">'
        f'<div class="avatar {live["avatar"]}" style="width:44px;height:44px;font-size:15px;">{live["initials"]}</div>'
        f'<div style="flex:1;">'
        f'<div style="font-size:16px;font-weight:700;color:#0f172a;">{name}</div>'
        f'<div style="font-size:13px;color:#6b7280;">{live["age"]} · {live["gender"]} · {live["condition"]}</div>'
        f'</div>'
        f'{risk_badge(rl)}'
        f'<div style="font-size:12px;color:#9ca3af;">Care Week {live["care_plan_week"]}</div>'
        f'</div>',
        unsafe_allow_html=True
    )

    # ── Vitals input form
    st.markdown('<div class="nurse-form-card">', unsafe_allow_html=True)
    st.markdown('<div class="nurse-form-title">📋 Today\'s Vitals</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        hr = st.number_input("Heart Rate (bpm)", min_value=30, max_value=220,
                             value=int(live["heart_rate"]), step=1, key="f_hr")
        spo2 = st.number_input("SpO₂ (%)", min_value=70, max_value=100,
                               value=int(live["oxygen_saturation"]), step=1, key="f_spo2")
    with col2:
        bp_sys = st.number_input("BP Systolic (mmHg)", min_value=60, max_value=250,
                                 value=int(live["bp_systolic"]), step=1, key="f_bpsys")
        temp = st.number_input("Temperature (°F)", min_value=94.0, max_value=106.0,
                               value=float(live["temperature"]), step=0.1, key="f_temp",
                               format="%.1f")
    with col3:
        bp_dia = st.number_input("BP Diastolic (mmHg)", min_value=40, max_value=160,
                                 value=int(live["bp_diastolic"]), step=1, key="f_bpdia")
        meds = st.number_input("Medications taken today", min_value=0, max_value=4,
                               value=int(live["meds_taken"]), step=1, key="f_meds")

    missed = st.number_input("Missed events this week", min_value=0, max_value=10,
                             value=int(live["missed_events"]), step=1, key="f_missed")
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Nurse notes
    st.markdown('<div class="nurse-form-card" style="margin-top:0;">', unsafe_allow_html=True)
    st.markdown('<div class="nurse-form-title">📝 Visit Notes</div>', unsafe_allow_html=True)
    notes = st.text_area(
        "Describe what you observed during today's visit",
        value=live["nurse_notes"],
        height=140, key="f_notes", label_visibility="collapsed",
        placeholder="Patient appeared… Complained of… Caregiver present… Medications…"
    )
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Run AI Assessment button
    run_col, _ = st.columns([1, 2])
    with run_col:
        run_clicked = st.button("✦  Run AI Assessment", type="primary",
                                use_container_width=True, key="run_nurse_ai")

    if run_clicked:
        # Build a temporary patient dict with the form values
        temp_patient = {
            **live,
            "heart_rate": hr, "bp_systolic": bp_sys, "bp_diastolic": bp_dia,
            "oxygen_saturation": spo2, "temperature": temp,
            "meds_taken": meds, "missed_events": missed,
            "nurse_notes": notes,
        }
        with st.spinner("✦ Apollo SEVA is analysing this patient…"):
            result = run_ai_assessment(name, temp_patient)
        st.session_state.nurse_ai_result = {
            "result": result,
            "vitals": temp_patient,   # store for submission
        }

    # ── Show AI result if available
    ai_run = st.session_state.nurse_ai_result
    if ai_run:
        ai = ai_run["result"]
        confidence = ai.get("confidence_score", 0)
        conf_color = "#dc2626" if confidence >= 60 else ("#d97706" if confidence >= 30 else "#16a34a")
        ai_label = "✦ Apollo SEVA Assessment" if ai.get("ai_powered") else "✦ Apollo SEVA Assessment (offline)"

        if ai.get("error"):
            st.warning(f"OpenAI note: {ai['error']}", icon="⚠️")

        summary   = ai.get('summary', '')
        rationale = ai.get('rationale', '')
        st.markdown(
            f'<div class="ai-card" style="margin-top:20px;">'
            f'<div class="ai-card-header">{ai_label}'
            f'<span style="margin-left:auto;font-size:11px;background:rgba(255,255,255,0.8);'
            f'padding:2px 10px;border-radius:20px;color:{conf_color};font-weight:700;">'
            f'Confidence {confidence}%</span></div>'
            f'<div class="ai-card-body">{summary}</div>'
            f'<div class="ai-card-rationale"><strong>Risk rationale:</strong> {rationale}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

        # ── 5-day vitals trend
        st.markdown('<p style="font-size:14px;font-weight:700;color:#0f172a;margin:20px 0 10px 0;">5-day vitals trend</p>', unsafe_allow_html=True)
        df = pd.DataFrame(live["vitals_trend"])
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df["day"], y=df["bp_systolic"],
            name="BP Systolic", line=dict(color="#1e3a5f", width=2.5),
            mode="lines+markers", marker=dict(size=5)
        ))
        fig.add_trace(go.Scatter(
            x=df["day"], y=df["heart_rate"],
            name="Heart Rate", line=dict(color="#16a34a", width=2.5),
            mode="lines+markers", marker=dict(size=5)
        ))
        fig.update_layout(
            height=220,
            margin=dict(l=0, r=0, t=8, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", size=12, color="#6b7280"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            xaxis=dict(showgrid=False, zeroline=False),
            yaxis=dict(showgrid=True, gridcolor="#f3f2f0", zeroline=False),
        )
        st.plotly_chart(fig, use_container_width=True)

        # ── Suggested actions for the nurse — elaborated cards
        st.markdown('<p style="font-size:14px;font-weight:700;color:#0f172a;margin:20px 0 10px 0;">Suggested actions</p>', unsafe_allow_html=True)

        actions = ai.get("actions", [])
        _ug_bg  = {"high": "#fef2f2",  "medium": "#fffbeb",  "low": "#f0fdf4"}
        _ug_fg  = {"high": "#dc2626",  "medium": "#d97706",  "low": "#16a34a"}
        _ug_bd  = {"high": "#fecaca",  "medium": "#fde68a",  "low": "#bbf7d0"}
        _ug_lbl = {"high": "HIGH RISK","medium": "MEDIUM",   "low": "ROUTINE"}

        for i, action in enumerate(actions):
            urg   = action.get("urgency", "low")
            ttl   = action.get("title", f"Action {i+1}")
            rsn   = action.get("clinical_reason", action.get("reason", ""))
            stps  = action.get("steps", [])
            esc   = action.get("escalate_if", "")
            bg    = _ug_bg.get(urg,  "#f9fafb")
            fg    = _ug_fg.get(urg,  "#6b7280")
            bd    = _ug_bd.get(urg,  "#e5e7eb")
            lbl   = _ug_lbl.get(urg, "LOW")
            s_html = "".join(f'<li style="margin-bottom:5px;">{s}</li>' for s in stps)
            esc_html = (
                '<div style="margin-top:10px;padding:8px 12px;background:#fff7ed;'
                'border-left:3px solid #f97316;border-radius:0 6px 6px 0;">'
                '<span style="font-size:11px;font-weight:700;color:#c2410c;'
                'text-transform:uppercase;letter-spacing:.05em;">Escalate if: </span>'
                f'<span style="font-size:12px;color:#9a3412;">{esc}</span></div>'
            ) if esc else ""
            html = (
                f'<div style="background:#fff;border:1px solid {bd};border-left:4px solid {fg};'
                f'border-radius:10px;padding:16px 18px;margin-bottom:12px;">'
                f'<div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;">'
                f'<span style="background:{bg};color:{fg};border-radius:50%;width:26px;height:26px;'
                f'display:inline-flex;align-items:center;justify-content:center;'
                f'font-size:12px;font-weight:700;flex-shrink:0;">{i+1}</span>'
                f'<span style="font-size:14px;font-weight:700;color:#0f172a;flex:1;">{ttl}</span>'
                f'<span style="font-size:10px;font-weight:700;color:{fg};background:{bg};'
                f'padding:2px 8px;border-radius:20px;white-space:nowrap;">{lbl}</span></div>'
                f'<p style="font-size:13px;color:#4b5563;line-height:1.6;margin:0 0 10px 36px;">{rsn}</p>'
                f'<div style="margin-left:36px;">'
                f'<div style="font-size:11px;font-weight:700;color:#9ca3af;text-transform:uppercase;'
                f'letter-spacing:.05em;margin-bottom:6px;">Steps</div>'
                f'<ol style="margin:0;padding-left:16px;font-size:13px;color:#374151;line-height:1.7;">'
                f'{s_html}</ol>{esc_html}</div></div>'
            )
            st.markdown(html, unsafe_allow_html=True)

        # ── Nurse feedback on AI accuracy — shown while reviewing, before submit
        st.divider()
        st.markdown('<p style="font-size:14px;font-weight:700;color:#0f172a;margin-bottom:2px;">Was this AI assessment accurate?</p>', unsafe_allow_html=True)
        st.markdown('<p style="font-size:12px;color:#6b7280;margin-bottom:10px;">Rate before submitting — your feedback trains the model.</p>', unsafe_allow_html=True)
        current_fb = st.session_state.nurse_feedback.get(name)
        fb1, fb2, fb3 = st.columns(3)
        with fb1:
            if st.button("✓  Confirmed", key=f"fb_c_{name}", use_container_width=True,
                         type="primary" if current_fb == "confirmed" else "secondary"):
                st.session_state.nurse_feedback[name] = "confirmed"
                st.rerun()
        with fb2:
            if st.button("✏️  Needs Adjustment", key=f"fb_a_{name}", use_container_width=True,
                         type="primary" if current_fb == "adjusted" else "secondary"):
                st.session_state.nurse_feedback[name] = "adjusted"
                st.rerun()
        with fb3:
            if st.button("✗  False Positive", key=f"fb_f_{name}", use_container_width=True,
                         type="primary" if current_fb == "false_positive" else "secondary"):
                st.session_state.nurse_feedback[name] = "false_positive"
                st.rerun()
        if current_fb:
            fb_labels = {"confirmed": "✓ Confirmed", "adjusted": "Needs Adjustment", "false_positive": "False Positive"}
            st.success(f"Feedback recorded: **{fb_labels[current_fb]}** — saved for model calibration.")

        # ── Submit to care team
        st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
        sub_col, _ = st.columns([1, 2])
        with sub_col:
            if st.button("✓  Submit to Care Team", use_container_width=True,
                         key="submit_nurse", type="primary"):
                vitals = ai_run["vitals"]
                st.session_state.patient_data[name] = {
                    "heart_rate":        vitals["heart_rate"],
                    "bp_systolic":       vitals["bp_systolic"],
                    "bp_diastolic":      vitals["bp_diastolic"],
                    "oxygen_saturation": vitals["oxygen_saturation"],
                    "temperature":       vitals["temperature"],
                    "meds_taken":        vitals["meds_taken"],
                    "missed_events":     vitals["missed_events"],
                    "nurse_notes":       vitals["nurse_notes"],
                    "risk_level":        ai.get("risk_level", vitals["risk_level"]),
                    "ai_summary":        ai.get("summary", vitals["ai_summary"]),
                    "nurse_actions":     ai.get("actions", []),
                }
                # Invalidate doctor's AI cache so it re-runs with fresh data
                if name in st.session_state.ai_cache:
                    del st.session_state.ai_cache[name]
                st.session_state.nurse_ai_result = None   # clear so post-submit view shows
                st.rerun()

    # ── Post-submission confirmation (shown after submit, replaces the form CTA)
    if name in st.session_state.patient_data and not ai_run:
        submitted_data = st.session_state.patient_data[name]
        rl = submitted_data.get("risk_level", "low")
        conf_color = {"high": "#dc2626", "medium": "#d97706", "low": "#16a34a"}[rl]

        hr   = submitted_data.get('heart_rate')
        bp_s = submitted_data.get('bp_systolic')
        bp_d = submitted_data.get('bp_diastolic')
        spo2 = submitted_data.get('oxygen_saturation')
        meds = submitted_data.get('meds_taken')
        miss = submitted_data.get('missed_events')
        st.markdown(
            f'<div style="background:#f0fdf4;border:1px solid #bbf7d0;border-radius:12px;padding:20px 24px;margin-top:20px;">'
            f'<div style="font-size:15px;font-weight:700;color:#15803d;margin-bottom:12px;">✓ Visit submitted to Dr. Rivera</div>'
            f'<div style="font-size:13px;color:#374151;line-height:2;">'
            f'<b>Risk level:</b> <span style="color:{conf_color};font-weight:700;">{rl.upper()}</span><br>'
            f'<b>HR:</b> {hr} bpm &nbsp;·&nbsp; <b>BP:</b> {bp_s}/{bp_d} &nbsp;·&nbsp; <b>SpO₂:</b> {spo2}%<br>'
            f'<b>Meds taken:</b> {meds}/4 &nbsp;·&nbsp; <b>Missed events:</b> {miss}'
            f'</div></div>',
            unsafe_allow_html=True
        )

        # ── Notification placeholders
        notif_rl = submitted_data.get("risk_level", "low")
        wa_color  = "#25d366"
        sms_color = "#2563eb"
        doctor_notif  = "🔴 Urgent — review immediately" if notif_rl == "high" else ("🟡 Follow up within 24h" if notif_rl == "medium" else "🟢 Routine update")
        family_notif  = f"Nurse Priya completed today's visit for {name}. Doctor has been notified." if notif_rl != "high" else f"⚠️ {name} requires urgent medical attention. Dr. Rivera has been alerted."
        st.markdown(
            f'<div style="margin-top:14px;">'
            f'<div style="font-size:11px;font-weight:700;color:#9ca3af;text-transform:uppercase;letter-spacing:.05em;margin-bottom:8px;">Notifications sent</div>'
            f'<div style="display:flex;flex-direction:column;gap:8px;">'
            # WhatsApp to doctor
            f'<div style="display:flex;align-items:flex-start;gap:10px;background:#fff;border:1px solid #e8e5e0;border-radius:8px;padding:10px 14px;">'
            f'<span style="font-size:16px;">💬</span>'
            f'<div><div style="font-size:12px;font-weight:700;color:{wa_color};">WhatsApp → Dr. Rivera</div>'
            f'<div style="font-size:12px;color:#374151;margin-top:2px;">{doctor_notif} · Vitals summary attached</div></div>'
            f'<span style="margin-left:auto;font-size:10px;color:#9ca3af;white-space:nowrap;">Just now</span></div>'
            # SMS to family caregiver
            f'<div style="display:flex;align-items:flex-start;gap:10px;background:#fff;border:1px solid #e8e5e0;border-radius:8px;padding:10px 14px;">'
            f'<span style="font-size:16px;">📱</span>'
            f'<div><div style="font-size:12px;font-weight:700;color:{sms_color};">SMS → Family Caregiver</div>'
            f'<div style="font-size:12px;color:#374151;margin-top:2px;">{family_notif}</div></div>'
            f'<span style="margin-left:auto;font-size:10px;color:#9ca3af;white-space:nowrap;">Just now</span></div>'
            f'</div></div>',
            unsafe_allow_html=True
        )

        # Actions summary (compact, no expanders)
        actions = submitted_data.get("nurse_actions", [])
        if actions:
            st.markdown('<p style="font-size:12px;font-weight:700;color:#6b7280;text-transform:uppercase;letter-spacing:.06em;margin:16px 0 8px 0;">Actions sent to care team</p>', unsafe_allow_html=True)
            _ic = {"high": "🔴", "medium": "🟡", "low": "🟢"}
            _fg = {"high": "#dc2626", "medium": "#d97706", "low": "#16a34a"}
            for action in actions:
                urg  = action.get("urgency", "low")
                ttl  = action.get("title", "")
                icon = _ic.get(urg, "🟢")
                fg   = _fg.get(urg, "#6b7280")
                st.markdown(
                    f'<div style="display:flex;align-items:center;gap:8px;padding:8px 12px;'
                    f'background:#fff;border:1px solid #e8e5e0;border-radius:8px;margin-bottom:6px;">'
                    f'<span>{icon}</span>'
                    f'<span style="font-size:13px;font-weight:600;color:#0f172a;">{ttl}</span>'
                    f'<span style="margin-left:auto;font-size:10px;font-weight:700;color:{fg};'
                    f'text-transform:uppercase;">{urg}</span></div>',
                    unsafe_allow_html=True
                )

        # ── Show nurse's own feedback (read-only after submit) ───────────
        prev_fb = st.session_state.nurse_feedback.get(name)
        if prev_fb:
            fb_labels = {"confirmed": "✓ Confirmed", "adjusted": "Needs Adjustment", "false_positive": "✗ False Positive"}
            st.info(f"Your AI feedback: **{fb_labels.get(prev_fb, prev_fb)}** — logged.")

        # ── Doctor's response (prescription sent back to nurse) ───────────
        st.markdown("---")
        dr_resp = st.session_state.doctor_responses.get(name)
        if dr_resp:
            urg      = dr_resp.get("urgency", "Routine")
            urg_col  = {"Urgent": "#dc2626", "Priority": "#d97706", "Routine": "#16a34a"}.get(urg, "#6b7280")
            rx       = dr_resp.get("prescription", "")
            inst     = dr_resp.get("instructions", "")
            rx_html  = ('<div style="margin-bottom:12px;">'
                        '<div style="font-size:11px;font-weight:700;color:#6b7280;text-transform:uppercase;letter-spacing:.05em;margin-bottom:4px;">Prescription</div>'
                        f'<div style="font-size:13px;color:#1e3a5f;line-height:1.6;">{rx.replace(chr(10), "<br>")}</div>'
                        '</div>') if rx else ""
            inst_html = ('<div>'
                         '<div style="font-size:11px;font-weight:700;color:#6b7280;text-transform:uppercase;letter-spacing:.05em;margin-bottom:4px;">Instructions for you</div>'
                         f'<div style="font-size:13px;color:#374151;line-height:1.6;">{inst.replace(chr(10), "<br>")}</div>'
                         '</div>') if inst else ""
            st.markdown(
                f'<div style="background:#eff6ff;border:1px solid #bfdbfe;border-left:4px solid #3b82f6;border-radius:10px;padding:18px 20px;">'
                f'<div style="display:flex;align-items:center;gap:10px;margin-bottom:14px;">'
                f'<span style="font-size:15px;font-weight:700;color:#1e40af;">👨‍⚕️ Dr. Rivera\'s Response</span>'
                f'<span style="margin-left:auto;font-size:10px;font-weight:700;color:{urg_col};'
                f'text-transform:uppercase;background:rgba(0,0,0,0.06);padding:2px 8px;border-radius:20px;">{urg}</span>'
                f'</div>{rx_html}{inst_html}</div>',
                unsafe_allow_html=True
            )
        else:
            st.info("⏳ Awaiting Dr. Rivera's prescription response.")

        # Next patient shortcut
        patient_names = list(TEST_PATIENTS.keys())
        remaining = [n for n in patient_names if n not in st.session_state.patient_data]
        if remaining:
            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
            if st.button(f"→ Log next patient: {remaining[0]}", key="next_patient"):
                st.session_state.nurse_patient = remaining[0]
                st.session_state.nurse_ai_result = None
                st.rerun()
        else:
            st.success("All patients logged for today. Great work, Nurse Priya! 🎉")


# ─── ROUTER ──────────────────────────────────────────────────────────
page = st.session_state.page

# Route nurse to nurse view regardless of page state
if st.session_state.role == "nurse":
    page_nurse()
elif page == "dashboard":
    page_dashboard()
elif page == "patient_detail":
    page_patient_detail()
elif page == "alerts":
    page_stub("Alert Inbox", "Urgent notifications and alerts")
elif page == "care_plans":
    page_stub("Care Plans", "Manage and review patient care plans")
elif page == "activity":
    page_stub("Activity", "Recent actions and audit log")
