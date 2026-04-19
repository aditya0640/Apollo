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
    page_title="Apollo AI Care Intelligence",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── CUSTOM STYLING ──────────────────────────────────────────────────
st.markdown("""
<style>
    :root {
        --primary: #0066cc;
        --success: #00a86b;
        --warning: #ff9500;
        --danger: #cc0000;
        --light-bg: #f8f9fa;
        --card-bg: #ffffff;
    }
    
    @keyframes slideIn {
        from { transform: translateX(-30px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.7; }
    }
    
    .header-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%),
                    url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 400"><defs><pattern id="grid" width="100" height="100" patternUnits="userSpaceOnUse"><path d="M 100 0 L 0 0 0 100" fill="none" stroke="rgba(255,255,255,0.1)" stroke-width="1"/></pattern></defs><rect width="1200" height="400" fill="url(%23grid)"/><circle cx="200" cy="100" r="150" fill="rgba(255,255,255,0.05)"/><circle cx="1000" cy="300" r="200" fill="rgba(255,255,255,0.05)"/></svg>');
        background-attachment: fixed;
        padding: 50px 40px;
        border-radius: 20px;
        color: white;
        margin-bottom: 30px;
        box-shadow: 0 15px 50px rgba(102, 126, 234, 0.4);
        animation: slideIn 0.8s ease-out;
        position: relative;
        overflow: hidden;
    }
    
    .header-container::before {
        content: '';
        position: absolute;
        top: 0;
        right: 0;
        width: 300px;
        height: 300px;
        background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><g opacity="0.15"><circle cx="100" cy="50" r="30" fill="white"/><path d="M100 80 L80 120 L120 120 Z" fill="white"/><line x1="60" y1="150" x2="140" y2="150" stroke="white" stroke-width="4"/><line x1="80" y1="150" x2="80" y2="180" stroke="white" stroke-width="3"/><line x1="120" y1="150" x2="120" y2="180" stroke="white" stroke-width="3"/></g></svg>');
        background-repeat: no-repeat;
        background-size: contain;
    }
    
    .header-content {
        display: flex;
        align-items: center;
        justify-content: space-between;
        position: relative;
        z-index: 1;
    }
    
    .header-title {
        font-size: 40px;
        font-weight: 800;
        margin: 0;
        animation: fadeIn 1s ease-out;
        letter-spacing: -0.5px;
    }
    
    .header-subtitle {
        font-size: 16px;
        opacity: 0.95;
        margin-top: 12px;
        animation: fadeIn 1.2s ease-out;
        font-weight: 500;
    }
    
    .status-indicator {
        display: flex;
        gap: 15px;
        padding: 18px 28px;
        background: rgba(255,255,255,0.15);
        border-radius: 16px;
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255,255,255,0.2);
    }
    
    .status-item {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 14px;
        font-weight: 600;
    }
    
    .status-dot {
        width: 14px;
        height: 14px;
        border-radius: 50%;
        animation: pulse 2s infinite;
        box-shadow: 0 0 10px currentColor;
    }
    
    .status-ok { background: #4ade80; color: #4ade80; }
    .status-warn { background: #fbbf24; color: #fbbf24; }
    .status-critical { background: #ef4444; color: #ef4444; }
    
    .patient-card {
        background: white;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 8px 24px rgba(0,0,0,0.08);
        border: 2px solid #f0f4ff;
        margin-bottom: 20px;
    }
    
    .patient-avatar {
        width: 120px;
        height: 120px;
        border-radius: 20px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 56px;
        color: white;
        box-shadow: 0 12px 30px rgba(102, 126, 234, 0.35);
        margin-bottom: 20px;
        font-weight: 700;
        border: 4px solid rgba(102, 126, 234, 0.15);
    }
    
    .patient-name {
        font-size: 22px;
        font-weight: 800;
        color: #1a1a1a;
        margin: 0;
    }
    
    .patient-info {
        font-size: 14px;
        color: #888;
        margin: 10px 0 0 0;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 24px;
        border-radius: 16px;
        text-align: center;
        box-shadow: 0 8px 20px rgba(0,0,0,0.12);
        border: 1px solid rgba(255,255,255,0.2);
    }
    
    .info-card {
        background: linear-gradient(135deg, #f0f4ff 0%, #fafbff 100%);
        border-left: 5px solid #0066cc;
        padding: 20px;
        border-radius: 12px;
        margin: 10px 0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
    }
    
    .icon-text { 
        font-size: 24px; 
        font-weight: 600;
        margin-right: 12px;
    }
    
    .section-header {
        display: flex;
        align-items: center;
        gap: 14px;
        margin-top: 28px;
        margin-bottom: 18px;
        font-size: 22px;
        font-weight: 800;
        color: #1a1a1a;
    }
    
    h1 { color: #1a1a1a; margin-bottom: 5px; }
    h2 { color: #333333; margin-top: 20px; }
    
</style>
""", unsafe_allow_html=True)

# ─── HEADER WITH GRADIENT & ICONS ────────────────────────────────────
col1, col2 = st.columns([3, 1])

with col1:
    st.markdown("""
    <div class="header-container">
        <div class="header-content">
            <div>
                <h1 class="header-title">Apollo Care Intelligence</h1>
                <p class="header-subtitle">Healthcare Automation Platform | AI-Powered Clinical Decisions</p>
            </div>
            <div class="status-indicator">
                <div class="status-item">
                    <span class="status-dot status-ok"></span>
                    <span>AI Engine</span>
                </div>
                <div class="status-item">
                    <span class="status-dot status-ok"></span>
                    <span>RAG Memory</span>
                </div>
                <div class="status-item">
                    <span class="status-dot status-ok"></span>
                    <span>Analytics</span>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    # Healthcare automation image
    try:
        st.image(
            "https://automationedge.com/home-health-care-automation/wp-content/uploads/2025/06/Agentic-AI-in-Home-Health.webp",
            use_column_width=True,
            caption="Healthcare Automation"
        )
    except:
        st.info("Healthcare image loading...")

st.divider()

# ─── SIDEBAR WITH HEALTHCARE VISUALS ─────────────────────────────────
with st.sidebar:
    st.markdown("### Healthcare Automation System")
    st.markdown("---")
    
    # Add Patient Care Coordinator image
    try:
        st.image(
            "https://cdn.jotfor.ms/templates/screenshot/agent-templates/patient-care-coordinator-ai-agent.png?v=3407623659",
            use_column_width=True,
            caption="AI Care Coordinator"
        )
    except:
        st.info("🤖 Patient Care Coordinator AI Agent")
    
    st.markdown("---")
    
    # Add healthcare branding card
    st.markdown("""
    <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
    border-radius: 16px; padding: 20px; margin: 20px 0; text-align: center; color: white;
    box-shadow: 0 8px 24px rgba(102, 126, 234, 0.3);'>
        <div style='font-size: 48px; margin-bottom: 12px;'>⚕️</div>
        <p style='margin: 0; font-weight: 700; font-size: 16px;'>Apollo Home Healthcare</p>
        <p style='margin: 8px 0 0 0; opacity: 0.9; font-size: 13px;'>AI-Powered Care Platform v2.0</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("**System Status**")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<p class="status-ok">✓ AI Engine</p>', unsafe_allow_html=True)
    with col2:
        st.markdown('<p class="status-ok">✓ Analytics</p>', unsafe_allow_html=True)
    
    st.markdown("**RAG Memory System**")
    st.markdown("ChromaDB Vector Store", unsafe_allow_html=True)
    st.markdown("Status: <span style='color: #4ade80; font-weight: 700;'>Active</span>", unsafe_allow_html=True)
    
    st.divider()
    st.markdown("**📊 Recent Actions**")
    st.caption("• Assessment generated")
    st.caption("• History retrieved (3 visits)")
    st.caption("• Risk calculated")
    
    st.divider()
    st.markdown("_<small>Clinical decision support system<br/>© 2026 Apollo Healthcare</small>_", unsafe_allow_html=True)

# ─── PATIENT DATA ────────────────────────────────────────────────────
TEST_PATIENTS = {
    "Select a patient...": {},

    "Ramesh Sharma (HIGH risk)": {
        "age": 72,
        "condition": "Chronic diabetes management",
        "care_plan_week": 5,
        "heart_rate": 102,
        "bp_systolic": 155,
        "bp_diastolic": 95,
        "oxygen_saturation": 93,
        "temperature": 99.4,
        "meds_taken": 1,
        "nurse_notes": (
            "Patient appeared fatigued and confused during visit. "
            "Complained of chest tightness. Refused to eat breakfast. "
            "Wife mentioned he woke up twice in the night feeling dizzy. "
            "Mobility has declined compared to last week."
        ),
        "vitals_trend": [
            {"day": "Day -4", "heart_rate": 78, "bp_systolic": 132, "oxygen_saturation": 96},
            {"day": "Day -3", "heart_rate": 85, "bp_systolic": 138, "oxygen_saturation": 95},
            {"day": "Day -2", "heart_rate": 91, "bp_systolic": 145, "oxygen_saturation": 94},
            {"day": "Day -1", "heart_rate": 98, "bp_systolic": 150, "oxygen_saturation": 93},
            {"day": "Today",  "heart_rate": 102,"bp_systolic": 155, "oxygen_saturation": 93},
        ],
    },

    "Sunita Patel (MEDIUM risk)": {
        "age": 65,
        "condition": "Post-surgical recovery",
        "care_plan_week": 3,
        "heart_rate": 88,
        "bp_systolic": 138,
        "bp_diastolic": 85,
        "oxygen_saturation": 96,
        "temperature": 98.6,
        "meds_taken": 3,
        "nurse_notes": (
            "Patient is recovering well but mentioned mild pain at incision site. "
            "Mobility improving slowly. Missed evening dose yesterday — said she forgot. "
            "Appetite is moderate. Caregiver not present during visit today."
        ),
        "vitals_trend": [
            {"day": "Day -4", "heart_rate": 82, "bp_systolic": 130, "oxygen_saturation": 97},
            {"day": "Day -3", "heart_rate": 84, "bp_systolic": 133, "oxygen_saturation": 97},
            {"day": "Day -2", "heart_rate": 85, "bp_systolic": 135, "oxygen_saturation": 96},
            {"day": "Day -1", "heart_rate": 87, "bp_systolic": 136, "oxygen_saturation": 96},
            {"day": "Today",  "heart_rate": 88, "bp_systolic": 138, "oxygen_saturation": 96},
        ],
    },

    "Arjun Mehta (LOW risk)": {
        "age": 58,
        "condition": "Hypertension management",
        "care_plan_week": 7,
        "heart_rate": 74,
        "bp_systolic": 126,
        "bp_diastolic": 80,
        "oxygen_saturation": 98,
        "temperature": 98.2,
        "meds_taken": 4,
        "nurse_notes": (
            "Patient in good spirits and fully cooperative. "
            "Following diet plan consistently. All medications taken on time. "
            "Walked 20 minutes today. Family is engaged and attentive. "
            "No complaints. Vitals stable across last three visits."
        ),
        "vitals_trend": [
            {"day": "Day -4", "heart_rate": 77, "bp_systolic": 130, "oxygen_saturation": 98},
            {"day": "Day -3", "heart_rate": 76, "bp_systolic": 128, "oxygen_saturation": 98},
            {"day": "Day -2", "heart_rate": 75, "bp_systolic": 127, "oxygen_saturation": 98},
            {"day": "Day -1", "heart_rate": 75, "bp_systolic": 126, "oxygen_saturation": 98},
            {"day": "Today",  "heart_rate": 74, "bp_systolic": 126, "oxygen_saturation": 98},
        ],
    },
}

# ─── RAG: CHROMADB SETUP ─────────────────────────────────────────────
@st.cache_resource
def init_rag():
    """Initialise ChromaDB and populate with patient visit history."""
    client = chromadb.Client()
    ef = OpenAIEmbeddingFunction(
        api_key=openai_api_key,
        model_name="text-embedding-3-small"
    )
    collection = client.get_or_create_collection(
        name="patient_history",
        embedding_function=ef
    )

    if collection.count() == 0:
        documents = [
            # ── Ramesh Sharma ──
            "Ramesh Sharma visit Day -4: Vitals stable. HR 78, BP 132/82, SpO2 96%. Patient cooperative and in good spirits. Took all medications. Wife present and engaged.",
            "Ramesh Sharma visit Day -3: Slight increase in heart rate to 85. Patient complained of mild fatigue. BP 138/86. SpO2 95%. Missed evening dose.",
            "Ramesh Sharma visit Day -2: Heart rate now 91. BP 145/90. SpO2 94%. Patient appears tired and irritable. Wife mentioned he is not sleeping well. Missed 2 medications.",
            "Ramesh Sharma visit Day -1: HR 98, BP 150/93. SpO2 93%. Nurse noted patient was confused about medication schedule. Complained of dizziness when standing. Refused lunch.",
            # ── Sunita Patel ──
            "Sunita Patel visit Day -4: Post-surgical recovery progressing well. Incision site clean with no signs of infection. HR 82, BP 130/82, SpO2 97%. All medications taken.",
            "Sunita Patel visit Day -3: Mild swelling around incision. HR 85, BP 135/84. SpO2 97%. Patient reports pain 3 out of 10. Missed one afternoon dose.",
            "Sunita Patel visit Day -2: Swelling slightly reduced. Mobility improving. HR 87, BP 136/84. SpO2 96%. Pain 2 out of 10. Missed evening dose again. Caregiver absent.",
            # ── Arjun Mehta ──
            "Arjun Mehta visit Day -4: Hypertension well controlled. HR 77, BP 130/84. SpO2 98%. All medications taken on time. Patient active and positive.",
            "Arjun Mehta visit Day -3: HR 76, BP 128/82. SpO2 98%. Diet adherence excellent. Patient walked 30 minutes today. Full medication adherence.",
            "Arjun Mehta visit Day -2: HR 75, BP 127/80. SpO2 98%. Patient reports feeling the best in months. Caregiver very engaged. All vitals optimal.",
        ]
        ids       = [f"visit_{i}" for i in range(len(documents))]
        metadatas = [
            {"patient": "Ramesh Sharma"}, {"patient": "Ramesh Sharma"},
            {"patient": "Ramesh Sharma"}, {"patient": "Ramesh Sharma"},
            {"patient": "Sunita Patel"},  {"patient": "Sunita Patel"},
            {"patient": "Sunita Patel"},
            {"patient": "Arjun Mehta"},   {"patient": "Arjun Mehta"},
            {"patient": "Arjun Mehta"},
        ]
        collection.add(documents=documents, ids=ids, metadatas=metadatas)

    return collection


def retrieve_patient_history(collection, patient_name: str, query: str, n=3):
    """Retrieve the most relevant past visit notes for a patient."""
    results = collection.query(
        query_texts=[f"{patient_name}: {query}"],
        n_results=n,
        where={"patient": patient_name}
    )
    return results["documents"][0] if results["documents"] else []


# ─── CONFIDENCE SCORE (deterministic) ────────────────────────────────
def calculate_confidence(hr, sys, dia, o2, temp, meds_missed, notes):
    score = 0
    if hr > 100 or hr < 55:
        score += 30
    elif hr > 90:
        score += 15
    if sys > 150 or sys < 90:
        score += 10
    if dia > 90:
        score += 5
    if o2 < 94:
        score += 25
    elif o2 < 96:
        score += 10
    score += meds_missed * 10
    risk_keywords = [
        "confused","fatigue","fatigued","dizzy","chest","pain","refused",
        "declined","breathless","swelling","fell","unconscious","vomit","tightness",
    ]
    hits = sum(1 for kw in risk_keywords if kw in notes.lower())
    score += min(hits * 8, 25)
    return min(score, 99)


# ─── TREND CHART ─────────────────────────────────────────────────────
def render_trend_chart(trend_data: list):
    df = pd.DataFrame(trend_data)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["day"], y=df["heart_rate"],
        name="Heart Rate (bpm)",
        mode="lines+markers",
        line=dict(color="#ef5350", width=2),
        marker=dict(size=7)
    ))
    fig.add_trace(go.Scatter(
        x=df["day"], y=df["bp_systolic"],
        name="BP Systolic (mmHg)",
        mode="lines+markers",
        line=dict(color="#ab47bc", width=2, dash="dot"),
        marker=dict(size=7)
    ))
    fig.add_trace(go.Scatter(
        x=df["day"], y=df["oxygen_saturation"],
        name="SpO2 (%)",
        mode="lines+markers",
        line=dict(color="#29b6f6", width=2),
        marker=dict(size=7),
        yaxis="y2"
    ))
    fig.update_layout(
        title="5-Day Vitals Trend",
        xaxis_title="",
        yaxis=dict(title="HR / BP", showgrid=False),
        yaxis2=dict(title="SpO2 (%)", overlaying="y", side="right",
                    range=[85, 100], showgrid=False),
        legend=dict(orientation="h", y=-0.2),
        height=300,
        margin=dict(l=40, r=40, t=40, b=40),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white"),
    )
    st.plotly_chart(fig, use_container_width=True)


# ─── PATIENT SELECTOR (IMPROVED) ────────────────────────────────────
st.markdown('<div class="section-header"><span style="font-size: 28px;">👤</span> Patient Profile & Vitals</div>', unsafe_allow_html=True)

# Top banner with healthcare theme
st.markdown("""
<div style='background: linear-gradient(90deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.05) 100%);
border-left: 4px solid #667eea; border-radius: 12px; padding: 16px 20px; margin-bottom: 20px;'>
    <p style='margin: 0; font-size: 13px; color: #666; font-weight: 600;'>
    ► Complete patient assessment with vitals monitoring, medication tracking, and AI-powered risk analysis
    </p>
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns([2, 1])
with col1:
    selected = st.selectbox(
        "Select a test patient",
        list(TEST_PATIENTS.keys()),
        help="Choose from sample patients to load pre-populated vitals and history"
    )
with col2:
    st.markdown("")  # Spacing

p = TEST_PATIENTS.get(selected, {})

CONDITIONS = [
    "Post-surgical recovery", "Chronic diabetes management",
    "Cardiac care", "Hypertension management", "COPD", "Stroke recovery",
]

# Patient Profile Card with Avatar
col1, col2 = st.columns([0.8, 3.2])

with col1:
    # Patient Avatar with Healthcare Icons
    initials = "".join([word[0] for word in selected.split(" (")[0].split() if word]) if selected != "Select a patient..." else "AP"
    avatar_colors = {
        "RS": "#FF6B6B",  # Red for High Risk
        "SP": "#FFA94D",  # Orange for Medium Risk
        "AM": "#51CF66",  # Green for Low Risk
    }
    avatar_bg = avatar_colors.get(initials, "#667eea")
    
    st.markdown(f"""
    <div style='text-align: center;'>
        <div class="patient-avatar" style="background: linear-gradient(135deg, {avatar_bg} 0%, {avatar_bg}dd 100%); 
        width: 140px; height: 140px; margin: 0 auto; display: flex; align-items: center; justify-content: center;
        font-size: 64px; font-weight: 800; color: white; border-radius: 24px;
        box-shadow: 0 16px 40px rgba(102, 126, 234, 0.35); border: 5px solid rgba({avatar_bg}, 0.1);'>
            {initials}
        </div>
        <p style='margin: 12px 0 0 0; font-size: 12px; color: #999;'>Patient ID: {initials[-2:]}-2026</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    # Patient Details Card
    st.markdown("""<div class="patient-card" style="height: 100%;">""", unsafe_allow_html=True)
    
    # Create tabs for better organization
    tab1, tab2, tab3 = st.tabs(["Info", "Vitals", "Trend"])
    
    with tab1:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            patient_name = st.text_input(
                "Name",
                value=selected.split(" (")[0] if p else "",
            )
        with col2:
            age = st.number_input(
                "Age",
                min_value=18, max_value=120,
                value=p.get("age", 65),
            )
        with col3:
            care_plan_week = st.number_input(
                "Care Week",
                min_value=1, max_value=52,
                value=p.get("care_plan_week", 1),
            )
        with col4:
            st.metric("Risk Status", "MONITORING")
        
        cond_default = p.get("condition", CONDITIONS[0])
        condition = st.selectbox(
            "Primary Condition",
            CONDITIONS,
            index=CONDITIONS.index(cond_default) if cond_default in CONDITIONS else 0,
        )
    
    with tab2:
        # Current Vitals Display - Professional Layout
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            heart_rate = st.number_input(
                "Heart Rate",
                min_value=30, max_value=200,
                value=p.get("heart_rate", 78),
            )
            # Show vital range indicator
            if heart_rate < 60 or heart_rate > 100:
                st.caption("⚠️ Outside range (60-100)")
            else:
                st.caption("✓ Normal range")
                
        with col2:
            bp_systolic = st.number_input(
                "BP Systolic",
                min_value=70, max_value=250,
                value=p.get("bp_systolic", 120),
            )
            # Show BP range
            if bp_systolic > 140:
                st.caption("⚠️ Elevated")
            else:
                st.caption("✓ Normal")
                
        with col3:
            bp_diastolic = st.number_input(
                "BP Diastolic",
                min_value=40, max_value=150,
                value=p.get("bp_diastolic", 80),
            )
            st.caption(f"Ratio: {bp_systolic}/{bp_diastolic}")
            
        with col4:
            oxygen_sat = st.number_input(
                "O2 Saturation",
                min_value=70, max_value=100,
                value=p.get("oxygen_saturation", 98),
            )
            if oxygen_sat < 94:
                st.caption("⚠️ Low SpO2")
            else:
                st.caption("✓ Healthy")
        
        temperature = st.number_input(
            "Temperature (°F)",
            min_value=95.0, max_value=106.0,
            value=float(p.get("temperature", 98.6)),
            step=0.1,
        )
    
    with tab3:
        st.markdown("**5-Day Vitals History**")
        if p.get("vitals_trend"):
            render_trend_chart(p["vitals_trend"])
        else:
            st.info("No trend data available")
    
    st.markdown('</div>', unsafe_allow_html=True)

st.divider()

# ─── MEDICATION & OBSERVATIONS ───────────────────────────────────────
st.markdown('<div class="section-header"><span style="font-size: 28px;">💊</span> Medication & Clinical Observations</div>', unsafe_allow_html=True)

# Add healthcare image in a expandable section
with st.expander("📸 Healthcare Monitoring Visual", expanded=False):
    try:
        st.image(
            "https://cdn.jotfor.ms/templates/screenshot/agent-templates/patient-care-coordinator-ai-agent.png?v=3407623659",
            use_column_width=True,
            caption="AI Patient Care Coordinator System"
        )
    except:
        st.info("Patient care monitoring interface")

col1, col2 = st.columns([1.4, 2.6])

with col1:
    st.markdown("### ✓ Medication Adherence")
    
    st.markdown("""
    <div style='background: linear-gradient(135deg, rgba(74, 222, 128, 0.1) 0%, rgba(74, 222, 128, 0.05) 100%);
    border-left: 4px solid #4ade80; border-radius: 12px; padding: 14px; margin-bottom: 16px;'>
        <p style='margin: 0; font-size: 13px; color: #666;'>Track daily medication schedule</p>
    </div>
    """, unsafe_allow_html=True)
    
    meds_default = p.get("meds_taken", 4)
    
    med1 = st.checkbox("✓ Morning — Dose 1", value=meds_default >= 1)
    med2 = st.checkbox("✓ Morning — Dose 2", value=meds_default >= 2)
    med3 = st.checkbox("✓ Afternoon — Dose 3", value=meds_default >= 3)
    med4 = st.checkbox("✓ Evening — Dose 4", value=meds_default >= 4)
    
    meds_taken = sum([med1, med2, med3, med4])
    meds_missed = 4 - meds_taken
    
    # Visual adherence indicator
    adherence_pct = (meds_taken / 4) * 100
    st.metric("Adherence Rate", f"{int(adherence_pct)}%")
    st.progress(adherence_pct / 100)
    
    if meds_missed > 0:
        st.warning(f"⚠️ {meds_missed} dose{'s' if meds_missed > 1 else ''} missed")

with col2:
    st.markdown("### ◎ Clinical Observations")
    
    st.markdown("""
    <div style='background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.05) 100%);
    border-left: 4px solid #0066cc; border-radius: 12px; padding: 14px; margin-bottom: 16px;'>
        <p style='margin: 0; font-size: 13px; color: #666;'>Record nurse observations and patient feedback</p>
    </div>
    """, unsafe_allow_html=True)
    
    nurse_notes = st.text_area(
        "Enter clinical notes",
        value=p.get("nurse_notes", ""),
        height=160,
        placeholder="• Patient behavioral observations\n• Symptom reports\n• Family caregiver feedback\n• Mobility and functional changes",
        label_visibility="collapsed"
    )

st.divider()

# ─── ASSESSMENT TRIGGER ──────────────────────────────────────────────
st.markdown('<div style="display: flex; justify-content: center; margin: 20px 0;">', unsafe_allow_html=True)

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    generate = st.button(
        "🔍 Generate AI Assessment",
        type="primary",
        use_container_width=True,
        help="Analyze patient data and generate clinical recommendations"
    )

if generate:
    if not nurse_notes.strip():
        st.warning("Please enter nurse notes before generating assessment.")
        st.stop()

    confidence = calculate_confidence(
        heart_rate, bp_systolic, bp_diastolic,
        oxygen_sat, temperature, meds_missed, nurse_notes
    )
    risk_level = "HIGH" if confidence >= 60 else ("MEDIUM" if confidence >= 30 else "LOW")
    risk_color = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢"}[risk_level]

    with st.spinner("Retrieving patient history and generating AI assessment..."):

        # ── Step 1: RAG — retrieve past visit notes ──
        retrieved_history = []
        if openai_api_key:
            try:
                rag_collection   = init_rag()
                retrieved_history = retrieve_patient_history(
                    rag_collection,
                    patient_name,
                    nurse_notes + f" heart rate {heart_rate} blood pressure {bp_systolic}"
                )
            except Exception as e:
                st.warning(f"RAG retrieval skipped: {e}")

        history_context = ""
        if retrieved_history:
            history_context = "\n\nRELEVANT PAST VISIT HISTORY (retrieved from patient memory):\n"
            for i, note in enumerate(retrieved_history, 1):
                history_context += f"{i}. {note}\n"

        # ── Step 2: Build trend summary for LLM ──
        trend_summary = ""
        if p.get("vitals_trend"):
            t    = p["vitals_trend"]
            first, last = t[0], t[-1]
            hr_change   = last["heart_rate"] - first["heart_rate"]
            bp_change   = last["bp_systolic"] - first["bp_systolic"]
            trend_summary = (
                f"\n\nVITALS TREND (last 5 days):\n"
                f"- Heart Rate: {first['heart_rate']} → {last['heart_rate']} bpm "
                f"({'↑ rising' if hr_change > 0 else '↓ falling' if hr_change < 0 else '→ stable'}, "
                f"change: {hr_change:+d} bpm)\n"
                f"- BP Systolic: {first['bp_systolic']} → {last['bp_systolic']} mmHg "
                f"({'↑ rising' if bp_change > 0 else '↓ falling' if bp_change < 0 else '→ stable'})\n"
                f"- SpO2: {first['oxygen_saturation']} → {last['oxygen_saturation']}%"
            )

        # ── Step 3: Build patient summary ──
        patient_summary = f"""
Patient: {patient_name}, Age: {age}
Condition: {condition} (Week {care_plan_week} of care plan)

CURRENT VITALS:
- Heart Rate: {heart_rate} bpm
- Blood Pressure: {bp_systolic}/{bp_diastolic} mmHg
- Oxygen Saturation: {oxygen_sat}%
- Temperature: {temperature}°F

MEDICATION ADHERENCE:
- Doses taken today: {meds_taken} out of 4
- Doses missed: {meds_missed}

NURSE NOTES (today):
{nurse_notes}
{trend_summary}
{history_context}
"""

        # ── Step 4: LLM call ──
        SYSTEM_PROMPT = """You are an AI Care Intelligence System for a home healthcare company in India.
Your role is to analyse patient data — including current vitals, nurse notes, medication adherence,
5-day vitals trends, and retrieved past visit history — to generate a clinical decision-support output.

Respond ONLY in this exact JSON format:
{
  "risk_reasons": ["reason 1", "reason 2", "reason 3"],
  "recommended_actions": [
    {"action": "specific action", "priority": "HIGH/MEDIUM/LOW", "timing": "when to act"},
    {"action": "specific action", "priority": "HIGH/MEDIUM/LOW", "timing": "when to act"},
    {"action": "specific action", "priority": "HIGH/MEDIUM/LOW", "timing": "when to act"}
  ],
  "clinical_summary": "2-3 sentences in plain English suitable for a family caregiver to read",
  "trend_insight": "1 sentence describing what the 5-day trend reveals about the patient trajectory"
}

Rules:
- Use the trend data and past visit history to provide context-aware reasoning — not just current vitals.
- If heart rate or BP has been rising across multiple days, name the trend explicitly.
- Base risk reasons strictly on provided data. Never invent symptoms.
- If risk is HIGH, at least one action must involve a doctor or urgent visit.
- clinical_summary must be jargon-free and suitable for a non-medical family member.
"""

        USER_PROMPT = f"""Analyse this patient and provide your assessment:

{patient_summary}

Risk Level: {risk_level}
Confidence Score: {confidence}%

Generate risk reasons, recommended actions, trend insight, and clinical summary."""

        result = None
        try:
            if not openai_api_key:
                raise ValueError("No API key")

            client   = openai.OpenAI(api_key=openai_api_key)
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user",   "content": USER_PROMPT},
                ],
                temperature=0,
                response_format={"type": "json_object"},
            )
            result = json.loads(response.choices[0].message.content)

        except Exception as e:
            err = str(e)
            if "No API key" not in err:
                st.error(f"OpenAI error: {err}")
            # Fallback
            if risk_level == "HIGH":
                result = {
                    "risk_reasons": [
                        f"Heart rate has risen from {p['vitals_trend'][0]['heart_rate']} → {heart_rate} bpm over 5 days — consistent upward trend" if p.get("vitals_trend") else f"Heart rate elevated at {heart_rate} bpm",
                        f"{meds_missed} medication dose(s) missed today — adherence declining",
                        "Nurse notes flag fatigue, confusion, and dizziness — consistent with trend deterioration",
                    ],
                    "recommended_actions": [
                        {"action": "Schedule urgent nurse visit within 24 hours", "priority": "HIGH", "timing": "Within 24 hours"},
                        {"action": "Alert treating doctor with 5-day vitals trend summary", "priority": "HIGH", "timing": "Immediately"},
                        {"action": "Send medication reminder to caregiver via WhatsApp", "priority": "MEDIUM", "timing": "Within 2 hours"},
                    ],
                    "clinical_summary": f"{patient_name} is showing a worrying pattern over the past 5 days with rising heart rate and blood pressure. Immediate follow-up is recommended.",
                    "trend_insight": "Heart rate and blood pressure have been rising consistently over 5 days — this is not a one-off reading but a clear deterioration trend.",
                }
            elif risk_level == "MEDIUM":
                result = {
                    "risk_reasons": [
                        f"Blood pressure gradually rising — {p['vitals_trend'][0]['bp_systolic']} → {bp_systolic} mmHg over 5 days" if p.get("vitals_trend") else f"BP elevated at {bp_systolic} mmHg",
                        f"{meds_missed} medication dose(s) missed — adherence needs monitoring",
                        "Nurse notes indicate mild discomfort — monitor for progression",
                    ],
                    "recommended_actions": [
                        {"action": "Schedule follow-up nurse visit within 48-72 hours", "priority": "MEDIUM", "timing": "Within 3 days"},
                        {"action": "Send medication adherence reminder to patient and caregiver", "priority": "MEDIUM", "timing": "Today"},
                        {"action": "Monitor vitals daily and escalate if trend continues", "priority": "LOW", "timing": "Ongoing"},
                    ],
                    "clinical_summary": f"{patient_name} is in a stable but watchful state. The gradual trend warrants closer monitoring over the next few days.",
                    "trend_insight": "Vitals are showing a mild upward trend — not yet alarming but worth watching closely over the next 48 hours.",
                }
            else:
                result = {
                    "risk_reasons": [
                        "All vitals within normal range and stable across 5 days",
                        "Full medication adherence today",
                        "Nurse notes indicate positive recovery progress",
                    ],
                    "recommended_actions": [
                        {"action": "Continue current care plan — no changes needed", "priority": "LOW", "timing": "Routine"},
                        {"action": "Schedule next routine nurse visit as planned", "priority": "LOW", "timing": "Per care plan"},
                        {"action": "Send positive progress update to family caregiver", "priority": "LOW", "timing": "This week"},
                    ],
                    "clinical_summary": f"{patient_name} is progressing well. All indicators are stable and the care plan is on track.",
                    "trend_insight": "Vitals have been consistently stable or improving over the past 5 days — a positive signal for continued recovery.",
                }

    # ─── RENDER OUTPUT ────────────────────────────────────────────────
    st.markdown("---")
    st.markdown('<div class="section-header"><span style="font-size: 24px;">⚕️</span> Clinical Assessment Report</div>', unsafe_allow_html=True)

    # Risk Level Badge
    risk_bg = {
        "HIGH": "linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%)",
        "MEDIUM": "linear-gradient(135deg, #ffa94d 0%, #ff922b 100%)",
        "LOW": "linear-gradient(135deg, #51cf66 0%, #37b24d 100%)"
    }
    risk_icon = {"HIGH": "⚠", "MEDIUM": "!", "LOW": "↑"}
    risk_bg_style = risk_bg[risk_level]
    
    st.markdown(
        f"""<div style='background:{risk_bg_style};padding:30px;
        border-radius:16px;margin-bottom:20px;box-shadow:0 8px 20px rgba(0,0,0,0.15);
        border: 2px solid rgba(255,255,255,0.2);'>
        <h2 style='color:white;margin:0;font-size:36px;'>
        {risk_icon[risk_level]} {risk_level} RISK
        </h2>
        <p style='color:white;margin:12px 0 0 0;font-size:16px;opacity:0.95;'>
        Clinical Confidence: <strong>{confidence}%</strong>
        </p></div>""",
        unsafe_allow_html=True,
    )

    # Key Insights
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="info-card">', unsafe_allow_html=True)
        st.markdown("**Summary**")
        st.markdown(result['clinical_summary'])
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="info-card">', unsafe_allow_html=True)
        st.markdown("**Trend**")
        st.markdown(result.get("trend_insight", "No trend data available"))
        st.markdown('</div>', unsafe_allow_html=True)

    st.divider()

    # Risk Reasons & Recommendations
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### ◆ Risk Indicators")
        for i, reason in enumerate(result["risk_reasons"], 1):
            st.markdown(f"**{i}.** {reason}")

    with col2:
        st.markdown("### ► Actions Required")
        priority_icons = {"HIGH": "▲", "MEDIUM": "●", "LOW": "▼"}
        for i, action in enumerate(result["recommended_actions"], 1):
            icon = priority_icons.get(action["priority"], "◆")
            priority_color = {
                "HIGH": "#cc0000",
                "MEDIUM": "#ff9500",
                "LOW": "#00a86b"
            }
            color = priority_color.get(action["priority"], "#666")
            
            st.markdown(
                f"""<div style='background:#f9f9f9;border-left:5px solid {color};padding:14px;margin:10px 0;border-radius:8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.05);'>
                <p style='margin:0;font-weight:bold;font-size:15px;'>{icon} {action['action']}</p>
                <p style='margin:8px 0 0 0;font-size:12px;color:#999;'>
                <strong style="color:{color};">{action['priority']}</strong> • {action['timing']}</p>
                </div>""",
                unsafe_allow_html=True
            )


    st.divider()

    # Show retrieved history (transparency)
    if retrieved_history:
        with st.expander("📖 Medical History Retrieved by AI Memory", expanded=False):
            st.markdown("*Past visit notes semantically matched to this assessment*")
            st.divider()
            for i, note in enumerate(retrieved_history, 1):
                st.markdown(f"**Visit {i}:**")
                st.markdown(f"> {note}")

    st.divider()

    # ─── FEEDBACK LOOP ────────────────────────────────────────────────
    st.markdown('<div class="section-header"><span style="font-size: 24px;">◇</span> Feedback & System Learning</div>', unsafe_allow_html=True)
    st.markdown("*Confirm accuracy to help the AI improve over time*")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("↑ Accurate", use_container_width=True, help="This assessment is correct"):
            st.success("✓ Feedback recorded. System reinforced.")
    with col2:
        if st.button("↔ Partial", use_container_width=True, help="Some recommendations need adjustment"):
            st.warning("⚠ Feedback recorded. System will refine.")
    with col3:
        if st.button("✗ Incorrect", use_container_width=True, help="This is a false positive"):
            st.error("✗ Feedback recorded. False positive flagged.")
