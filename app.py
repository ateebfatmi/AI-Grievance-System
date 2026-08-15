from __future__ import annotations

import html
import pickle
import re
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent

DEPARTMENT_META = {
    "Banking": {"icon": "account_balance", "color": "#8B5CF6", "sla": "2 hours"},
    "College": {"icon": "school", "color": "#F59E0B", "sla": "1 business day"},
    "Electricity": {"icon": "bolt", "color": "#F97316", "sla": "4 hours"},
    "Internet": {"icon": "wifi", "color": "#06B6D4", "sla": "6 hours"},
    "Road": {"icon": "add_road", "color": "#64748B", "sla": "2 business days"},
    "Water": {"icon": "water_drop", "color": "#3B82F6", "sla": "4 hours"},
}

PRIORITY_META = {
    "critical": ("Critical", "#EF4444", "Immediate escalation"),
    "high": ("High", "#F97316", "Priority review"),
    "medium": ("Medium", "#F59E0B", "Standard review"),
    "low": ("Low", "#10B981", "Routine review"),
}

EXAMPLES = {
    "Electricity": "Frequent voltage fluctuations are damaging appliances in our building.",
    "Banking": "An unauthorized transaction was made from my savings account today.",
    "Water": "There has been no water supply in our street since yesterday morning.",
}


st.set_page_config(
    page_title="ResolveAI — Grievance Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def load_css() -> None:
    st.markdown(
        """
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@24,500,0,0" rel="stylesheet">
        <style>
        :root {
            --ink: #F6F8FC;
            --muted: #94A3B8;
            --line: rgba(148, 163, 184, .16);
            --panel: rgba(12, 20, 37, .72);
            --blue: #5B8CFF;
            --violet: #8B5CF6;
        }
        html, body, [class*="css"] { font-family: "DM Sans", sans-serif; }
        .stApp {
            color: var(--ink);
            background:
                radial-gradient(circle at 12% -5%, rgba(91, 140, 255, .15), transparent 30%),
                radial-gradient(circle at 92% 16%, rgba(139, 92, 246, .12), transparent 26%),
                #070C16;
        }
        .stApp::before {
            content: ""; position: fixed; inset: 0; pointer-events: none; opacity: .22;
            background-image: linear-gradient(rgba(255,255,255,.025) 1px, transparent 1px),
                              linear-gradient(90deg, rgba(255,255,255,.025) 1px, transparent 1px);
            background-size: 44px 44px;
            mask-image: linear-gradient(to bottom, black, transparent 80%);
        }
        .block-container { max-width: 1240px; padding: 2.1rem 2rem 4rem; }
        header[data-testid="stHeader"] { background: transparent; }
        #MainMenu, footer { visibility: hidden; }
        h1, h2, h3 { font-family: "Manrope", sans-serif !important; letter-spacing: -.04em !important; }
        .nav { display:flex; align-items:center; justify-content:space-between; margin-bottom:3.8rem; }
        .brand { display:flex; align-items:center; gap:.75rem; font:700 1.05rem "Manrope"; }
        .brand-mark { display:grid; place-items:center; width:34px; height:34px; border-radius:10px;
            background:linear-gradient(145deg,#7AA2FF,#7C3AED); box-shadow:0 8px 28px rgba(91,140,255,.28); }
        .brand-mark span { font-size:21px; color:white; }
        .secure { display:flex; align-items:center; gap:.45rem; color:#A7F3D0; font-size:.78rem;
            border:1px solid rgba(52,211,153,.18); background:rgba(16,185,129,.07); padding:.45rem .72rem; border-radius:999px; }
        .secure i { width:6px; height:6px; background:#34D399; border-radius:50%; box-shadow:0 0 12px #34D399; }
        .eyebrow { color:#91AFFF; font-size:.73rem; font-weight:700; letter-spacing:.17em; text-transform:uppercase; margin-bottom:1rem; }
        .hero { max-width:860px; margin-bottom:2.4rem; }
        .hero h1 { font-size:clamp(2.7rem,5.4vw,5.15rem); line-height:1.02; margin:0; font-weight:700;
            background:linear-gradient(120deg,#FFFFFF 30%,#A9BFEF 76%,#9786EB); -webkit-background-clip:text; -webkit-text-fill-color:transparent; }
        .hero p { color:#9AA9C1; font-size:1.08rem; line-height:1.75; max-width:650px; margin:1.35rem 0 0; }
        .stat-row { display:flex; gap:1.8rem; flex-wrap:wrap; margin:0 0 2.2rem; }
        .stat { padding-right:1.8rem; border-right:1px solid var(--line); }
        .stat:last-child { border:0; }
        .stat strong { display:block; font:700 1.15rem "Manrope"; color:#EEF3FF; }
        .stat span { color:#718096; font-size:.72rem; text-transform:uppercase; letter-spacing:.08em; }
        div[data-testid="stForm"] { background:linear-gradient(150deg,rgba(17,28,49,.88),rgba(9,16,29,.9)); border:1px solid var(--line);
            padding:1.5rem 1.55rem 1.25rem; border-radius:22px; box-shadow:0 26px 80px rgba(0,0,0,.3); backdrop-filter:blur(18px); }
        .form-head { display:flex; justify-content:space-between; align-items:flex-start; gap:1rem; padding:.1rem 0 .9rem; }
        .form-head h3 { margin:0 0 .25rem; font-size:1.22rem; letter-spacing:-.025em !important; }
        .form-head p { margin:0; color:var(--muted); font-size:.82rem; }
        .ai-badge { color:#C4B5FD; background:rgba(139,92,246,.12); border:1px solid rgba(167,139,250,.17); padding:.42rem .7rem; border-radius:8px; font-size:.68rem; font-weight:700; white-space:nowrap; }
        label[data-testid="stWidgetLabel"] p { color:#C7D1E0; font-weight:600; font-size:.82rem; }
        .stTextArea textarea, .stTextInput input { background:rgba(3,8,18,.68) !important; color:#F8FAFC !important;
            border:1px solid rgba(148,163,184,.18) !important; border-radius:12px !important; font-size:.94rem !important; }
        .stTextArea textarea:focus, .stTextInput input:focus { border-color:rgba(91,140,255,.65) !important; box-shadow:0 0 0 3px rgba(91,140,255,.1) !important; }
        div[data-testid="stSelectbox"] > div > div { background:rgba(3,8,18,.68); border-color:rgba(148,163,184,.18); border-radius:12px; }
        .stButton > button, .stFormSubmitButton > button { min-height:3rem; border:0; border-radius:11px; font-weight:700;
            background:linear-gradient(110deg,#5B8CFF,#7C5CFC); color:white; box-shadow:0 10px 28px rgba(91,140,255,.24); transition:.2s ease; }
        .stButton > button:hover, .stFormSubmitButton > button:hover { transform:translateY(-1px); box-shadow:0 14px 32px rgba(91,140,255,.34); color:white; border:0; }
        .hint { display:flex; gap:.45rem; align-items:center; color:#718096; font-size:.74rem; margin:.7rem .2rem 0; }
        .hint span { font-size:15px; }
        .result-card { position:relative; overflow:hidden; background:linear-gradient(150deg,rgba(20,31,53,.92),rgba(8,14,26,.96));
            border:1px solid rgba(91,140,255,.22); padding:1.6rem; border-radius:22px; min-height:100%; box-shadow:0 25px 70px rgba(0,0,0,.28); }
        .result-card:after { content:""; position:absolute; width:180px; height:180px; right:-70px; top:-80px; border-radius:50%; background:var(--accent); filter:blur(70px); opacity:.2; }
        .result-top { display:flex; align-items:center; gap:.9rem; position:relative; z-index:1; }
        .dept-icon { width:48px; height:48px; display:grid; place-items:center; border-radius:14px; background:color-mix(in srgb,var(--accent) 15%,transparent); color:var(--accent); }
        .dept-icon span { font-size:27px; }
        .result-kicker { font-size:.67rem; color:#7F8DA3; text-transform:uppercase; letter-spacing:.13em; }
        .result-card h3 { margin:.12rem 0 0; font-size:1.35rem; }
        .confidence { margin:1.5rem 0 1.35rem; }
        .confidence-head { display:flex; justify-content:space-between; color:#AAB6C8; font-size:.76rem; margin-bottom:.55rem; }
        .confidence-head strong { color:#EAF0FF; }
        .bar { height:7px; background:rgba(148,163,184,.12); border-radius:20px; overflow:hidden; }
        .bar i { display:block; height:100%; border-radius:20px; background:linear-gradient(90deg,var(--accent),#A78BFA); }
        .meta-grid { display:grid; grid-template-columns:1fr 1fr; gap:.65rem; }
        .meta-item { background:rgba(2,6,15,.4); border:1px solid rgba(148,163,184,.1); border-radius:11px; padding:.78rem; }
        .meta-item span { display:block; color:#718096; font-size:.65rem; text-transform:uppercase; letter-spacing:.09em; margin-bottom:.28rem; }
        .meta-item strong { font-size:.81rem; color:#DCE4F2; }
        .priority { color:var(--priority) !important; }
        .ticket { margin-top:1rem; padding-top:1rem; border-top:1px solid var(--line); display:flex; align-items:center; justify-content:space-between; color:#8290A6; font-size:.72rem; }
        .ticket code { color:#BFD0F4; background:rgba(91,140,255,.08); padding:.35rem .5rem; border-radius:6px; }
        .empty-card { display:grid; place-items:center; min-height:353px; text-align:center; background:rgba(11,19,34,.58); border:1px dashed rgba(148,163,184,.2); border-radius:22px; padding:2rem; }
        .empty-icon { width:56px; height:56px; display:grid; place-items:center; margin:auto; color:#718096; border-radius:16px; background:rgba(148,163,184,.07); }
        .empty-card h3 { font-size:1rem; margin:1rem 0 .4rem; color:#CDD7E6; }.empty-card p { margin:0; color:#718096; font-size:.8rem; max-width:230px; }
        .section-title { margin:4rem 0 1.2rem; }.section-title h2 { font-size:1.55rem; margin:0 0 .35rem; }.section-title p { color:#7F8DA3; margin:0; font-size:.85rem; }
        .dept-grid { display:grid; grid-template-columns:repeat(6,1fr); gap:.65rem; }
        .dept-card { padding:1rem .8rem; border-radius:14px; border:1px solid var(--line); background:rgba(11,19,34,.55); }
        .dept-card .material-symbols-rounded { color:var(--dept); font-size:21px; }.dept-card strong { display:block; font-size:.78rem; margin-top:.65rem; }.dept-card small { color:#64748B; font-size:.65rem; }
        .footer-note { margin-top:3.4rem; padding-top:1.2rem; border-top:1px solid var(--line); display:flex; justify-content:space-between; color:#556276; font-size:.68rem; }
        @media(max-width:800px){.block-container{padding:1.3rem 1rem 3rem}.nav{margin-bottom:2.5rem}.hero h1{font-size:2.65rem}.dept-grid{grid-template-columns:repeat(3,1fr)}.stat-row{gap:1rem}.stat{padding-right:1rem}}
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_resource
def load_artifacts():
    with (ROOT / "grievance_model.pkl").open("rb") as f:
        model = pickle.load(f)
    with (ROOT / "vectorizer.pkl").open("rb") as f:
        vectorizer = pickle.load(f)
    with (ROOT / "label_encoder.pkl").open("rb") as f:
        encoder = pickle.load(f)
    return model, vectorizer, encoder


@st.cache_data
def load_dataset() -> pd.DataFrame:
    return pd.read_csv(ROOT / "grievance_dataset.csv")


def infer_priority(text: str) -> str:
    value = text.lower()
    critical = ("fire", "shock", "electrocution", "life threatening", "fraud", "unauthorized", "emergency", "accident")
    high = ("urgent", "danger", "injury", "damaging", "no water", "power cut", "not working", "blocked")
    if any(term in value for term in critical):
        return "critical"
    if any(term in value for term in high):
        return "high"
    return "medium" if len(text.split()) >= 8 else "low"


def classify(text: str):
    model, vectorizer, encoder = load_artifacts()
    features = vectorizer.transform([text])
    encoded = model.predict(features)[0]
    department = str(encoder.inverse_transform([encoded])[0])
    confidence = float(model.predict_proba(features).max()) if hasattr(model, "predict_proba") else 0.0
    return department, confidence, infer_priority(text)


def ticket_id() -> str:
    stamp = datetime.now().strftime("%y%m%d%H%M%S")
    return f"RSL-{stamp}"


def result_markup(result: dict) -> str:
    department = html.escape(result["department"])
    confidence = result["confidence"]
    priority = result["priority"]
    title, priority_color, action = PRIORITY_META[priority]
    meta = DEPARTMENT_META.get(department, {"icon": "support_agent", "color": "#5B8CFF", "sla": "1 business day"})
    return f"""
    <div class="result-card" style="--accent:{meta['color']};--priority:{priority_color}">
      <div class="result-top">
        <div class="dept-icon"><span class="material-symbols-rounded">{meta['icon']}</span></div>
        <div><div class="result-kicker">Recommended routing</div><h3>{department}</h3></div>
      </div>
      <div class="confidence">
        <div class="confidence-head"><span>AI confidence</span><strong>{confidence:.0%}</strong></div>
        <div class="bar"><i style="width:{confidence:.1%}"></i></div>
      </div>
      <div class="meta-grid">
        <div class="meta-item"><span>Priority</span><strong class="priority">●&nbsp; {title}</strong></div>
        <div class="meta-item"><span>Target response</span><strong>{meta['sla']}</strong></div>
        <div class="meta-item"><span>Next action</span><strong>{action}</strong></div>
        <div class="meta-item"><span>Status</span><strong>Ready to submit</strong></div>
      </div>
      <div class="ticket"><span>Reference number</span><code>{result['ticket']}</code></div>
    </div>
    """


load_css()

st.markdown(
    """
    <div class="nav">
      <div class="brand"><div class="brand-mark"><span class="material-symbols-rounded">all_inclusive</span></div>ResolveAI</div>
      <div class="secure"><i></i> Secure grievance portal</div>
    </div>
    <div class="hero">
      <div class="eyebrow">Public service · Intelligent routing</div>
      <h1>Your concern.<br>Right team. Faster.</h1>
      <p>Describe what happened in your own words. Our AI identifies the responsible department, assesses urgency, and prepares your grievance for priority routing.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

data = load_dataset()
resolved_rate = int((data["status"].str.lower() == "resolved").mean() * 100)
st.markdown(
    f"""
    <div class="stat-row">
      <div class="stat"><strong>{len(data):,}+</strong><span>Cases analyzed</span></div>
      <div class="stat"><strong>6</strong><span>Departments</span></div>
      <div class="stat"><strong>&lt; 2 sec</strong><span>Routing time</span></div>
      <div class="stat"><strong>{resolved_rate}%</strong><span>Dataset resolved</span></div>
    </div>
    """,
    unsafe_allow_html=True,
)

left, right = st.columns([1.55, 1], gap="large")
with left:
    with st.form("grievance_form", clear_on_submit=False):
        st.markdown(
            """<div class="form-head"><div><h3>Tell us what happened</h3><p>Specific details help us route your case accurately.</p></div><div class="ai-badge">✦ AI ASSISTED</div></div>""",
            unsafe_allow_html=True,
        )
        complaint = st.text_area(
            "Grievance details",
            value=st.session_state.get("draft", ""),
            height=145,
            max_chars=1000,
            placeholder="Example: There has been no water supply in Sector 12 since yesterday morning...",
        )
        contact_col, location_col = st.columns(2)
        with contact_col:
            contact = st.text_input("Email or phone (optional)", placeholder="For status updates")
        with location_col:
            location = st.text_input("Location (optional)", placeholder="Area, ward, or branch")
        submitted = st.form_submit_button("Analyze & route grievance  →", use_container_width=True)
        st.markdown('<div class="hint"><span class="material-symbols-rounded">lock</span>Your details are used only to process this grievance.</div>', unsafe_allow_html=True)

    if submitted:
        cleaned = re.sub(r"\s+", " ", complaint).strip()
        if len(cleaned) < 15:
            st.error("Please add a little more detail (at least 15 characters) so we can route this accurately.")
        else:
            department, confidence, priority = classify(cleaned)
            st.session_state.result = {
                "department": department,
                "confidence": confidence,
                "priority": priority,
                "ticket": ticket_id(),
                "contact": contact,
                "location": location,
            }

with right:
    if "result" in st.session_state:
        st.markdown(result_markup(st.session_state.result), unsafe_allow_html=True)
        st.download_button(
            "Download acknowledgement",
            data=(f"ResolveAI Grievance Acknowledgement\n\nReference: {st.session_state.result['ticket']}\n"
                  f"Department: {st.session_state.result['department']}\nPriority: {st.session_state.result['priority'].title()}\n"
                  f"Submitted: {datetime.now():%d %B %Y, %I:%M %p}\n"),
            file_name=f"{st.session_state.result['ticket']}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    else:
        st.markdown(
            """<div class="empty-card"><div><div class="empty-icon"><span class="material-symbols-rounded">route</span></div><h3>Your routing result appears here</h3><p>Submit a grievance to see the matched department, urgency and response target.</p></div></div>""",
            unsafe_allow_html=True,
        )

st.markdown('<div class="section-title"><h2>One portal. Every department.</h2><p>Purpose-built classification across essential public services.</p></div>', unsafe_allow_html=True)
cards = "".join(
    f'<div class="dept-card" style="--dept:{meta["color"]}"><span class="material-symbols-rounded">{meta["icon"]}</span><strong>{name}</strong><small>{meta["sla"]} target</small></div>'
    for name, meta in DEPARTMENT_META.items()
)
st.markdown(f'<div class="dept-grid">{cards}</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="footer-note"><span>ResolveAI · Intelligent Grievance Redressal</span><span>Human-reviewed decisions · Privacy protected</span></div>',
    unsafe_allow_html=True,
)
