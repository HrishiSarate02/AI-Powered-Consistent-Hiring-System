"""
✨ PREMIUM HR SCREENING PORTAL
Includes Custom UI/CSS, PDF Screening, AI Chatbot, and Auto-Scheduling
(SECURED VERSION)
"""
import streamlit as st
import json
import io
import PyPDF2
import smtplib
from email.message import EmailMessage
from datetime import datetime, timedelta
import uuid
from openai import AzureOpenAI
from azure.storage.blob import BlobServiceClient
import time

# ============================================
# PAGE CONFIG & CUSTOM CSS
# ============================================
st.set_page_config(
    page_title="HR Hiring Portal",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed"
)

custom_css = """
<style>
    /* ── FONTS (Google Fonts only — always available) ── */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Lora:ital,wght@0,500;0,600;1,400&display=swap');

    /* ── KEYFRAMES  (decorative only — nothing starts hidden) ── */
    @keyframes floatBadge {
        0%, 100% { transform: translateY(0px); }
        50%       { transform: translateY(-5px); }
    }
    @keyframes pulseDot {
        0%, 100% { transform: scale(1); opacity: 1; }
        50%       { transform: scale(1.5); opacity: 0.5; }
    }
    @keyframes shimmerBtn {
        0%   { background-position: -200% center; }
        100% { background-position:  200% center; }
    }
    @keyframes progressGlow {
        0%, 100% { opacity: 1; }
        50%       { opacity: 0.75; }
    }
    @keyframes gentleDrift {
        0%, 100% { transform: translate(0px, 0px) scale(1); }
        33%       { transform: translate(30px, -20px) scale(1.04); }
        66%       { transform: translate(-15px, 15px) scale(0.97); }
    }

    /* ── RESET ─────────────────────────────────────────── */
    #MainMenu { visibility: hidden; }
    footer    { visibility: hidden; }
    header    { visibility: hidden; }

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* ── APP BACKGROUND ─────────────────────────────────── */
    .stApp {
        background: #F7F5F2;
    }

    /* Soft ambient orb — pointer-events:none so it never blocks clicks */
    .stApp > div:first-child::before {
        content: '';
        position: fixed;
        top: -200px;
        left: -200px;
        width: 700px;
        height: 700px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(155,165,255,0.22) 0%, transparent 65%);
        pointer-events: none;
        z-index: 0;
        animation: gentleDrift 20s ease-in-out infinite;
    }

    /* ── LAYOUT ─────────────────────────────────────────── */
    .main .block-container {
        padding: 3rem 3.5rem 4rem 3.5rem;
        max-width: 1440px;
        position: relative;
        z-index: 1;
    }

    /* ── HERO HEADER ────────────────────────────────────── */
    .hero-wrap {
        margin-bottom: 2.8rem;
    }
    .eyebrow {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: rgba(99,108,235,0.09);
        border: 1px solid rgba(99,108,235,0.2);
        color: #636CEB;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.18em;
        text-transform: uppercase;
        padding: 5px 14px 5px 10px;
        border-radius: 99px;
        margin-bottom: 1.2rem;
        animation: floatBadge 5s ease-in-out infinite;
    }
    .eyebrow-dot {
        display: inline-block;
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: #636CEB;
        animation: pulseDot 2s ease-in-out infinite;
    }
    .main-title {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 4.8rem;
        font-weight: 800;
        letter-spacing: -0.045em;
        line-height: 1.0;
        color: #18183A;
        margin: 0 0 0.5rem 0;
    }
    .main-title .brand {
        color: #636CEB;
    }
    .main-title .brand-sub {
        font-family: 'Lora', Georgia, serif;
        font-weight: 600;
        font-style: italic;
        color: #18183A;
        font-size: 4rem;
        letter-spacing: -0.02em;
    }
    .sub-title {
        font-family: 'Plus Jakarta Sans', sans-serif;
        color: #888898;
        font-size: 1rem;
        font-weight: 400;
        margin: 0.9rem 0 0 0;
        line-height: 1.6;
        max-width: 580px;
    }
    .hero-accent-line {
        display: flex;
        align-items: center;
        gap: 10px;
        margin: 1.5rem 0 0 0;
    }
    .hero-accent-line .line-seg {
        height: 3px;
        border-radius: 99px;
    }
    .hero-accent-line .line-seg:nth-child(1) {
        width: 40px;
        background: #636CEB;
    }
    .hero-accent-line .line-seg:nth-child(2) {
        width: 16px;
        background: rgba(99,108,235,0.35);
    }
    .hero-accent-line .line-seg:nth-child(3) {
        width: 8px;
        background: rgba(99,108,235,0.15);
    }

    /* ── SECTION LABELS ─────────────────────────────────── */
    h3 {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 0.68rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.15em !important;
        text-transform: uppercase !important;
        color: #AAAABB !important;
        margin-bottom: 0.75rem !important;
    }

    /* ── TABS ───────────────────────────────────────────── */
    .stTabs [data-baseweb="tab-list"] {
        background: #FFFFFF;
        border-radius: 14px;
        padding: 5px;
        gap: 4px;
        border: 1px solid rgba(0,0,0,0.07);
        box-shadow: 0 2px 14px rgba(0,0,0,0.05);
        margin-bottom: 1.8rem;
        width: fit-content;
    }
    .stTabs [data-baseweb="tab"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 600;
        font-size: 0.85rem;
        color: #888898;
        padding: 0.55rem 1.5rem;
        border-radius: 10px;
        transition: color 0.2s ease;
    }
    .stTabs [aria-selected="true"] {
        background: #636CEB !important;
        color: #FFFFFF !important;
        box-shadow: 0 3px 12px rgba(99,108,235,0.3) !important;
    }
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] { display: none; }

    /* ── CARDS ──────────────────────────────────────────── */
    [data-testid="stVerticalBlockBorderWrapper"] > div {
        background: #FFFFFF !important;
        border: 1px solid rgba(0,0,0,0.07) !important;
        border-radius: 20px !important;
        padding: 1.8rem !important;
        box-shadow: 0 2px 20px rgba(0,0,0,0.05) !important;
        transition: box-shadow 0.3s ease, transform 0.3s ease !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] > div:hover {
        box-shadow: 0 10px 40px rgba(99,108,235,0.1) !important;
        transform: translateY(-2px) !important;
    }

    /* ── METRIC CARDS ───────────────────────────────────── */
    div[data-testid="metric-container"] {
        background: #FAFAFA !important;
        border: 1px solid rgba(0,0,0,0.07) !important;
        padding: 1.2rem 1.4rem !important;
        border-radius: 14px !important;
        box-shadow: 0 1px 10px rgba(0,0,0,0.04) !important;
        transition: transform 0.25s ease, box-shadow 0.25s ease !important;
        position: relative;
        overflow: hidden;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 8px 28px rgba(99,108,235,0.14) !important;
    }
    /* shimmer sweep on hover */
    div[data-testid="metric-container"]::after {
        content: '';
        position: absolute;
        inset: 0;
        background: linear-gradient(105deg, transparent 40%, rgba(255,255,255,0.7) 50%, transparent 60%);
        transform: translateX(-100%);
        transition: transform 0.5s ease;
    }
    div[data-testid="metric-container"]:hover::after {
        transform: translateX(100%);
    }
    div[data-testid="metric-container"] label {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 0.67rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.14em !important;
        text-transform: uppercase !important;
        color: #AAAABB !important;
    }
    div[data-testid="metric-container"] [data-testid="stMetricValue"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 2.1rem !important;
        font-weight: 800 !important;
        color: #18183A !important;
        letter-spacing: -0.03em !important;
    }

    /* ── TEXT AREA ──────────────────────────────────────── */
    .stTextArea textarea {
        background: #FAFAFA !important;
        border: 1.5px solid #E8E8F0 !important;
        border-radius: 12px !important;
        color: #2D2D4A !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 0.88rem !important;
        line-height: 1.7 !important;
        transition: border-color 0.2s, box-shadow 0.2s !important;
    }
    .stTextArea textarea:focus {
        border-color: #636CEB !important;
        box-shadow: 0 0 0 4px rgba(99,108,235,0.1) !important;
        background: #FFFFFF !important;
    }
    .stTextArea textarea::placeholder { color: #C8C8D8 !important; }

    /* ── FILE UPLOADER ──────────────────────────────────── */
    [data-testid="stFileUploader"] {
        background: #FAFAFA !important;
        border: 2px dashed rgba(99,108,235,0.28) !important;
        border-radius: 14px !important;
        padding: 1rem !important;
        transition: border-color 0.25s, background 0.25s !important;
    }
    [data-testid="stFileUploader"]:hover {
        border-color: #636CEB !important;
        background: rgba(99,108,235,0.03) !important;
    }

    /* ── BUTTONS ────────────────────────────────────────── */
    .stButton > button {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 700 !important;
        font-size: 0.875rem !important;
        letter-spacing: 0.01em !important;
        border-radius: 12px !important;
        padding: 0.7rem 1.8rem !important;
        transition: all 0.25s cubic-bezier(0.22, 1, 0.36, 1) !important;
        border: none !important;
        position: relative !important;
        overflow: hidden !important;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #636CEB 0%, #9B8CF5 100%) !important;
        color: #fff !important;
        box-shadow: 0 4px 18px rgba(99,108,235,0.3) !important;
    }
    .stButton > button[kind="primary"]::before {
        content: '';
        position: absolute;
        top: 0; left: -100%;
        width: 100%; height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.22), transparent);
        transition: left 0.45s ease;
    }
    .stButton > button[kind="primary"]:hover::before { left: 100%; }
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 10px 32px rgba(99,108,235,0.38) !important;
    }
    .stButton > button:not([kind="primary"]) {
        background: #FFFFFF !important;
        color: #4A4A72 !important;
        border: 1.5px solid #E0E0EE !important;
        box-shadow: 0 1px 6px rgba(0,0,0,0.04) !important;
    }
    .stButton > button:not([kind="primary"]):hover {
        border-color: #636CEB !important;
        color: #636CEB !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 4px 14px rgba(99,108,235,0.12) !important;
    }

    /* ── PROGRESS BAR ───────────────────────────────────── */
    .stProgress > div > div {
        background: linear-gradient(90deg, #636CEB, #9B8CF5, #636CEB) !important;
        background-size: 200% !important;
        border-radius: 99px !important;
        animation: shimmerBtn 2s linear infinite, progressGlow 1.5s ease-in-out infinite !important;
    }
    .stProgress > div {
        background: rgba(99,108,235,0.1) !important;
        border-radius: 99px !important;
        height: 6px !important;
    }

    /* ── ALERTS ─────────────────────────────────────────── */
    .stAlert {
        border-radius: 13px !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 0.875rem !important;
    }

    /* ── EXPANDERS ──────────────────────────────────────── */
    details {
        background: #FAFAFA !important;
        border: 1px solid #EBEBF5 !important;
        border-radius: 12px !important;
        margin-top: 0.55rem !important;
        transition: box-shadow 0.2s ease !important;
    }
    details:hover { box-shadow: 0 4px 18px rgba(99,108,235,0.08) !important; }
    summary {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.82rem !important;
        letter-spacing: 0.04em !important;
        color: #5B5B7A !important;
        padding: 0.85rem 1rem !important;
    }

    /* ── CHAT ───────────────────────────────────────────── */
    [data-testid="stChatMessage"] {
        background: #FFFFFF !important;
        border-radius: 14px !important;
        border: 1px solid rgba(0,0,0,0.06) !important;
        margin-bottom: 0.6rem !important;
        box-shadow: 0 1px 8px rgba(0,0,0,0.04) !important;
        transition: box-shadow 0.2s ease !important;
    }
    [data-testid="stChatMessage"]:hover {
        box-shadow: 0 4px 18px rgba(99,108,235,0.08) !important;
    }
    .stChatInput textarea {
        background: #FFFFFF !important;
        border: 1.5px solid #E0E0EE !important;
        border-radius: 14px !important;
        color: #2D2D4A !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 0.9rem !important;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05) !important;
        transition: border-color 0.2s, box-shadow 0.2s !important;
    }
    .stChatInput textarea:focus {
        border-color: #636CEB !important;
        box-shadow: 0 0 0 4px rgba(99,108,235,0.1), 0 2px 10px rgba(0,0,0,0.05) !important;
    }

    /* ── TYPOGRAPHY ─────────────────────────────────────── */
    p, li { color: #5B5B7A; font-size: 0.9rem; line-height: 1.7; }
    strong { color: #2D2D4A !important; }
    code {
        background: rgba(99,108,235,0.09) !important;
        color: #636CEB !important;
        border-radius: 6px !important;
        padding: 2px 7px !important;
        font-size: 0.83rem !important;
    }
    hr { border-color: #EBEBF5 !important; margin: 1.2rem 0 !important; }

    /* ── WIDGET LABELS ──────────────────────────────────── */
    label[data-testid="stWidgetLabel"] p {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 0.72rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.1em !important;
        text-transform: uppercase !important;
        color: #AAAABB !important;
    }

    /* ── SPINNER ────────────────────────────────────────── */
    .stSpinner > div { border-top-color: #636CEB !important; }

    /* ── SCROLLBAR ──────────────────────────────────────── */
    ::-webkit-scrollbar { width: 5px; }
    ::-webkit-scrollbar-track { background: #F0EFF8; }
    ::-webkit-scrollbar-thumb { background: rgba(99,108,235,0.25); border-radius: 99px; }
    ::-webkit-scrollbar-thumb:hover { background: #636CEB; }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# ============================================
# SECURE CREDENTIALS LOAD
# ============================================
try:
    AZURE_OPENAI_ENDPOINT      = st.secrets["AZURE_OPENAI_ENDPOINT"]
    AZURE_OPENAI_KEY           = st.secrets["AZURE_OPENAI_KEY"]
    AZURE_OPENAI_DEPLOYMENT    = st.secrets["AZURE_OPENAI_DEPLOYMENT"]
    STORAGE_CONNECTION_STRING  = st.secrets["STORAGE_CONNECTION_STRING"]
    CONTAINER_NAME             = st.secrets["CONTAINER_NAME"]
    HR_EMAIL                   = st.secrets["HR_EMAIL"]
    HR_PASSWORD                = st.secrets["HR_PASSWORD"]
except KeyError as e:
    st.error(f"🚨 Missing Secret: {e}. Please add it to .streamlit/secrets.toml")
    st.stop()

# ============================================
# INITIALIZATION & STATE
# ============================================
@st.cache_resource
def init_clients():
    openai_client  = AzureOpenAI(
        azure_endpoint=AZURE_OPENAI_ENDPOINT,
        api_key=AZURE_OPENAI_KEY,
        api_version="2024-08-01-preview"
    )
    blob_service      = BlobServiceClient.from_connection_string(STORAGE_CONNECTION_STRING)
    container_client  = blob_service.get_container_client(CONTAINER_NAME)
    return openai_client, container_client

openai_client, container_client = init_clients()

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Hello! I am the AI HR Assistant. How can I help you today?"}]
if "evaluations" not in st.session_state:
    st.session_state.evaluations = []

# ============================================
# CORE FUNCTIONS  (unchanged)
# ============================================
def extract_text_from_file(uploaded_file):
    file_bytes = uploaded_file.getvalue()
    if uploaded_file.name.lower().endswith('.pdf'):
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
        return "\n".join(page.extract_text() for page in pdf_reader.pages if page.extract_text()), file_bytes
    return file_bytes.decode("utf-8"), file_bytes

def analyze_resume(resume_text, job_description):
    prompt = f"""Evaluate this resume against the job description. Extract candidate's full name and email.
    JOB:\n{job_description}\nRESUME:\n{resume_text}\n
    Output strict JSON with exact keys: "candidate_name", "candidate_email", "match_score" (int), "overall_fit", "top_strengths" (list), "key_gaps" (list), "recommendation", "hiring_decision" (YES/NO/MAYBE)."""
    response = openai_client.chat.completions.create(
        model=AZURE_OPENAI_DEPLOYMENT,
        messages=[
            {"role": "system", "content": "You are an expert technical recruiter outputting strict JSON."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
        response_format={"type": "json_object"}
    )
    return json.loads(response.choices[0].message.content)

def send_interview_invite(candidate_name, candidate_email, score, hr_email, email_password):
    start_time = datetime.utcnow() + timedelta(days=3)
    start_time = start_time.replace(hour=10, minute=0, second=0, microsecond=0)
    end_time   = start_time + timedelta(hours=1)
    dtstart    = start_time.strftime('%Y%m%dT%H%M%SZ')
    dtend      = end_time.strftime('%Y%m%dT%H%M%SZ')
    now        = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
    ics_content = (
        f"BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:-//HR Portal//EN\nCALSCALE:GREGORIAN\nMETHOD:REQUEST\n"
        f"BEGIN:VEVENT\nDTSTART:{dtstart}\nDTEND:{dtend}\nDTSTAMP:{now}\nUID:{uuid.uuid4()}@hrportal.com\n"
        f"ORGANIZER;CN=HR Team:mailto:{hr_email}\n"
        f"ATTENDEE;CUTYPE=INDIVIDUAL;ROLE=REQ-PARTICIPANT;PARTSTAT=NEEDS-ACTION;RSVP=TRUE;CN={candidate_name}:mailto:{candidate_email}\n"
        f"SUMMARY:Technical Interview: {candidate_name}\n"
        f"DESCRIPTION:Congratulations! Based on your score of {score}/100\\, we are moving you to the interview stage.\\n\\nPlease accept this invite.\n"
        f"STATUS:CONFIRMED\nBEGIN:VALARM\nTRIGGER:-PT15M\nACTION:DISPLAY\nDESCRIPTION:Reminder\nEND:VALARM\nEND:VEVENT\nEND:VCALENDAR"
    )
    msg            = EmailMessage()
    msg['Subject'] = f'Action Required: Interview Invitation for {candidate_name}'
    msg['From']    = hr_email
    msg['To']      = candidate_email
    msg.set_content(f"Hi {candidate_name},\n\nGreat news! Your resume scored {score}/100. Please accept the attached calendar invite for your interview.\n\nBest,\nHR Team")
    msg.add_attachment(ics_content.encode('utf-8'), maintype='text', subtype='calendar', filename='invite.ics', params={'method': 'REQUEST'})
    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(hr_email, email_password)
            smtp.send_message(msg)
        return True
    except Exception:
        return False

def chat_with_hr_bot(user_input):
    system_prompt = "You are a professional, helpful HR assistant."
    api_messages  = [{"role": "system", "content": system_prompt}]
    api_messages.extend([{"role": m["role"], "content": m["content"]} for m in st.session_state.messages])
    api_messages.append({"role": "user", "content": user_input})
    response = openai_client.chat.completions.create(
        model=AZURE_OPENAI_DEPLOYMENT, messages=api_messages, temperature=0.7
    )
    return response.choices[0].message.content

# ============================================
# HERO HEADER
# ============================================
st.markdown(
    '<div class="hero-wrap">'
    '  <div class="eyebrow"><span class="eyebrow-dot"></span>AI · Talent Intelligence Platform</div>'
    '  <div class="main-title">'
    '    <span class="brand">AtOneStep</span><br>'
    '    <span class="brand-sub">HR Intelligence</span>'
    '  </div>'
    '  <p class="sub-title">AI-powered resume analysis, candidate ranking &amp; automated scheduling — all in one seamless flow.</p>'
    '  <div class="hero-accent-line">'
    '    <div class="line-seg"></div>'
    '    <div class="line-seg"></div>'
    '    <div class="line-seg"></div>'
    '  </div>'
    '</div>',
    unsafe_allow_html=True
)

tab1, tab2 = st.tabs(["✦  AI Screener & Scheduler", "◈  Candidate Assistant"])

# --------------------------------------------
# TAB 1 : RESUME SCREENER
# --------------------------------------------
with tab1:
    col_input, col_results = st.columns([1.2, 2])

    with col_input:
        st.markdown("### Campaign Details")
        with st.container(border=True):
            job_desc = st.text_area("Job Description", height=200, placeholder="Paste the job requirements here…")
            st.markdown("### Candidate Documents")
            uploaded_files = st.file_uploader(
                "Drop PDF or TXT files here", type=['txt', 'pdf'],
                accept_multiple_files=True, label_visibility="collapsed"
            )
            st.markdown("<br>", unsafe_allow_html=True)
            analyze_btn = st.button("✦  Analyze & Rank Candidates", type="primary", use_container_width=True)

    with col_results:
        st.markdown("### Intelligence Dashboard")

        if analyze_btn and job_desc and uploaded_files:
            progress_bar = st.progress(0)
            status_text  = st.empty()
            results      = []
            total_files  = len(uploaded_files)

            for i, file in enumerate(uploaded_files):
                status_text.text(f"Scanning {file.name}  ({i+1}/{total_files})…")
                try:
                    resume_text, raw_bytes = extract_text_from_file(file)
                    container_client.upload_blob(name=file.name, data=raw_bytes, overwrite=True)
                    evaluation = analyze_resume(resume_text, job_desc)
                    results.append({"name": file.name, "eval": evaluation})
                except Exception as e:
                    st.error(f"Error on {file.name}: {e}")
                progress_bar.progress((i + 1) / total_files)

            time.sleep(0.5)
            status_text.empty()
            progress_bar.empty()
            results.sort(key=lambda x: x['eval'].get('match_score', 0), reverse=True)
            st.session_state.evaluations = results
            st.balloons()

        if st.session_state.evaluations:
            result_tabs = st.tabs([
                f"{r['eval']['candidate_name']}  ·  {r['eval']['match_score']}"
                for r in st.session_state.evaluations
            ])
            for idx, r_tab in enumerate(result_tabs):
                with r_tab:
                    ev = st.session_state.evaluations[idx]['eval']
                    st.markdown(f"📧 **Contact:** `{ev.get('candidate_email', 'Not Found')}`")

                    m1, m2 = st.columns(2)
                    m1.metric("Match Score", f"{ev['match_score']}%")
                    decision = ev.get('hiring_decision', 'UNKNOWN')
                    color    = "🟢" if decision == "YES" else "🟡" if decision == "MAYBE" else "🔴"
                    m2.metric("AI Decision", f"{color} {decision}")

                    st.info(f"**💡 Overall Fit:** {ev.get('overall_fit', 'No analysis provided.')}")
                    st.markdown("<br>", unsafe_allow_html=True)

                    if ev['match_score'] >= 75:
                        if st.button(f"◈  Auto-Schedule Interview — {ev['candidate_name'].split()[0]}", key=f"btn_{idx}", type="primary", use_container_width=True):
                            if ev['candidate_email'].lower() in ['not found', 'unknown', '']:
                                st.error("⚠️ Cannot schedule: No valid email detected.")
                            else:
                                with st.spinner("Generating calendar block and securing invite…"):
                                    success = send_interview_invite(
                                        ev['candidate_name'], ev['candidate_email'],
                                        ev['match_score'], HR_EMAIL, HR_PASSWORD
                                    )
                                    if success:
                                        st.success(f"✦ Invite dispatched to {ev['candidate_email']}")
                    else:
                        st.warning("Score below threshold (75%). Auto-scheduling disabled.")

                    st.markdown("---")
                    with st.expander("✦  Top Strengths", expanded=True):
                        for s in ev['top_strengths']: st.markdown(f"- ✅ {s}")
                    with st.expander("⚠  Key Gaps / Risks", expanded=False):
                        for g in ev['key_gaps']: st.markdown(f"- 🚩 {g}")
                    with st.expander("◈  AI Recommendation", expanded=False):
                        st.info(ev['recommendation'])

        elif not analyze_btn:
            st.info("Upload resumes and enter a job description to populate the dashboard.")

# --------------------------------------------
# TAB 2 : HR CHATBOT
# --------------------------------------------
with tab2:
    st.markdown("### Interactive Candidate FAQ")
    st.markdown("Test the conversational agent that will guide candidates on your public careers page.")

    chat_container = st.container(border=True, height=500)

    with chat_container:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    if prompt := st.chat_input("Ask about company culture, timeline, or benefits…"):
        with chat_container:
            with st.chat_message("user"): st.markdown(prompt)
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("assistant"):
                with st.spinner("Thinking…"):
                    response_text = chat_with_hr_bot(prompt)
                    st.markdown(response_text)
        st.session_state.messages.append({"role": "assistant", "content": response_text})