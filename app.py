import streamlit as st
import google.generativeai as genai
from datetime import datetime
import pandas as pd
import json, os
st.set_page_config(
    page_title="MindEase",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Serif+Display&display=swap');

    :root {
        --green-dark: #1a3d2b;
        --green-mid: #2d6a4f;
        --green-light: #52b788;
        --green-pale: #d8f3dc;
        --green-bg: #f0faf4;
        --white: #ffffff;
        --border: #c8e6c9;
        --shadow: 0 2px 12px rgba(26,61,43,0.08);
        --radius: 14px;
        --radius-sm: 8px;
        --text-main: #1a2e1f;
        --text-sub: #4a6355;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif !important;
        color: var(--text-main) !important;
    }

    .stApp { background-color: var(--green-bg); }

    /* Hide sidebar and default header */
    #MainMenu, footer, header { visibility: hidden; }
    [data-testid="collapsedControl"] { display: none !important; }
    [data-testid="stSidebar"] { display: none !important; }

    /* ── Navbar ── */
    .navbar {
        background: var(--white);
        border-bottom: 1px solid var(--border);
        padding: 0 32px;
        display: flex;
        flex-direction: column;
        align-items: center;
        box-shadow: 0 1px 8px rgba(26,61,43,0.06);
        margin-bottom: 32px;
        padding-top: 18px;
        padding-bottom: 14px;
    }
    .navbar-brand {
        font-family: 'DM Serif Display', serif;
        font-size: 2rem;
        color: var(--green-dark);
        margin: 0 0 12px 0;
        letter-spacing: 0.01em;
    }
    .navbar-links {
        display: flex;
        gap: 4px;
        align-items: center;
        flex-wrap: wrap;
        justify-content: center;
    }
    .nav-link {
        padding: 7px 15px;
        border-radius: var(--radius-sm);
        font-size: 0.88rem;
        font-weight: 500;
        color: var(--text-sub);
        border: 1px solid transparent;
        white-space: nowrap;
    }
    .nav-link.active {
        background: var(--green-pale);
        color: var(--green-dark);
        border-color: var(--border);
        font-weight: 600;
    }

    /* Hide the streamlit buttons (we use them for click logic only) */
    [data-testid="stHorizontalBlock"] > div > div > div > div > .stButton {
        display: none !important;
    }

    /* ── Cards ── */
    .card {
        background: var(--white);
        border-radius: var(--radius);
        padding: 28px;
        border: 1px solid var(--border);
        box-shadow: var(--shadow);
        margin-bottom: 16px;
    }
    .card-tinted {
        background: var(--green-pale);
        border-radius: var(--radius);
        padding: 28px;
        border: 1px solid var(--border);
        margin-bottom: 16px;
    }
    .card-alert {
        background: #fff5f5;
        border-radius: var(--radius);
        padding: 24px;
        border: 1px solid #ffcdd2;
        margin-bottom: 20px;
    }

    /* ── Hero ── */
    .hero {
        background: linear-gradient(135deg, #c7f0d4 0%, #dce8f5 100%);
        border-radius: 20px;
        padding: 52px 48px;
        margin-bottom: 28px;
        border: 1px solid var(--border);
    }
    .hero-title {
        font-family: 'DM Serif Display', serif;
        font-size: 2.6rem;
        color: var(--green-dark);
        margin: 0 0 10px 0;
        line-height: 1.2;
    }
    .hero-sub { color: var(--text-sub); font-size: 1.05rem; margin: 0; }

    /* ── Feature cards ── */
    .feature-card {
        background: var(--white);
        border-radius: var(--radius);
        padding: 24px 20px;
        border: 1px solid var(--border);
        box-shadow: var(--shadow);
        margin-bottom: 16px;
        min-height: 130px;
    }
    .feature-label {
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--green-light);
        margin-bottom: 6px;
    }
    .feature-title {
        font-family: 'DM Serif Display', serif;
        font-size: 1.15rem;
        color: var(--green-dark);
        margin: 0 0 8px 0;
    }
    .feature-desc { font-size: 0.87rem; color: var(--text-sub); margin: 0; line-height: 1.55; }

    /* ── Page headers ── */
    .page-title {
        font-family: 'DM Serif Display', serif;
        font-size: 2rem;
        color: var(--green-dark);
        margin: 0 0 4px 0;
    }
    .page-sub { color: var(--text-sub); font-size: 0.95rem; margin: 0 0 24px 0; }
    .section-label {
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: var(--green-light);
        margin-bottom: 12px;
    }

    /* ── Helplines ── */
    .helpline {
        background: var(--white);
        border-radius: var(--radius);
        padding: 20px 24px;
        border: 1px solid var(--border);
        border-left: 4px solid var(--green-light);
        margin-bottom: 12px;
    }
    .helpline-name { font-weight: 600; color: var(--green-dark); font-size: 1rem; margin: 0 0 4px 0; }
    .helpline-number { font-size: 1.1rem; font-weight: 700; color: var(--green-mid); margin: 0 0 4px 0; }
    .helpline-meta { font-size: 0.82rem; color: var(--text-sub); margin: 0; }

    /* ── Quote ── */
    .quote-box {
        background: #d8f3dc;
        border-radius: var(--radius);
        padding: 36px 40px;
        border: 1px solid #c8e6c9;
        border-left: 5px solid #52b788;
        font-family: 'DM Serif Display', serif;
        font-size: 1.4rem;
        color: var(--green-dark);
        line-height: 1.6;
        margin-bottom: 24px;
    }
    .quote-author { font-family: 'DM Sans', sans-serif; font-size: 0.85rem; color: var(--text-sub); margin-top: 12px; }
    .mini-quote {
        background: var(--white);
        border-radius: var(--radius-sm);
        padding: 18px 20px;
        border: 1px solid var(--border);
        margin-bottom: 10px;
    }
    .mini-quote p { font-family: 'DM Serif Display', serif; color: var(--green-dark); font-size: 0.95rem; margin: 0 0 6px 0; }
    .mini-quote span { font-size: 0.8rem; color: var(--text-sub); }

    /* ── Breathing ── */
   .breathe-wrap { 
    display: flex; 
    flex-direction: column; 
    align-items: center; 
    padding: 50px 0 20px; 
    }
    .breathe-circle {
        width: 160px; height: 160px; border-radius: 50%;
        background: radial-gradient(circle, #c7f0d4, #52b788);
        display: flex; align-items: center; justify-content: center;
        font-family: 'DM Serif Display', serif; font-size: 1rem; color: var(--green-dark);
        animation: breathe 8s ease-in-out infinite;
        box-shadow: 0 0 0 16px rgba(82,183,136,0.1), 0 0 0 32px rgba(82,183,136,0.05);
    }
    @keyframes breathe {
        0%, 100% { transform: scale(1); opacity: 0.85; }
        50% { transform: scale(1.22); opacity: 1; }
    }
    .breathe-label { margin-top: 20px; font-size: 0.85rem; color: var(--text-sub); }

    /* ── Mood ── */
    .mood-item {
        background: var(--white);
        border-radius: var(--radius-sm);
        padding: 14px 18px;
        border: 1px solid var(--border);
        border-left: 4px solid var(--green-light);
        margin-bottom: 8px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .mood-score { font-family: 'DM Serif Display', serif; font-size: 1.3rem; color: var(--green-dark); }
    .mood-meta { font-size: 0.82rem; color: var(--text-sub); }

    /* ── Journal insight ── */
    .insight-box {
        background: var(--green-pale);
        border-radius: var(--radius);
        padding: 22px 26px;
        border: 1px solid var(--border);
        margin-top: 16px;
    }
    .insight-text { color: var(--text-main); font-size: 0.95rem; line-height: 1.65; margin: 0; }

    /* ── Chat welcome ── */
    .chat-welcome {
        background: var(--white);
        border-radius: var(--radius);
        padding: 48px 40px;
        text-align: center;
        border: 1px solid var(--border);
        margin: 0 0 24px 0;
    }
    .chat-welcome-title {
        font-family: 'DM Serif Display', serif;
        font-size: 1.5rem;
        color: var(--green-dark);
        margin: 10px 0 8px 0;
    }
    .chat-welcome-sub { color: var(--text-sub); font-size: 0.92rem; margin: 0; }

    /* ── Fix ALL text to be dark ── */
    p, span, div, label, h1, h2, h3, h4, h5 {
        color: var(--text-main) !important;
    }

    /* ── Chat messages ── */
[data-testid="stChatMessage"] {
    background-color: #ffffff !important;
    border: 1px solid #c8e6c9 !important;
    border-radius: 14px !important;
    margin-bottom: 8px !important;
    padding: 4px 8px !important;
}
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] div,
[data-testid="stChatMessage"] span {
    color: #1a2e1f !important;
    background-color: transparent !important;
}

/* ── Chat input bar background ── */
[data-testid="stBottom"] > div {
    background-color: #f0faf4 !important;
    border-top: 1px solid #c8e6c9 !important;
}

/* ── Chat input ── */
[data-testid="stChatInput"] {
    background-color: #ffffff !important;
    border: 1.5px solid #c8e6c9 !important;  /* softer border */
    border-radius: 30px !important;
    padding: 6px 12px !important;
}

/* FIX black inner area */
[data-testid="stChatInput"] textarea {
    background-color: #ffffff !important;   /* 👈 THIS FIXES BLACK */
    color: #1a2e1f !important;
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
    font-family: 'DM Sans', sans-serif !important;
}


/* remove hidden dark layer */
[data-testid="stChatInput"] > div {
    background: transparent !important;
}

/* ── Send button ── */
[data-testid="stChatInput"] button {
    background-color: #d8f3dc !important;   /* 👈 soft green */
    border-radius: 50% !important;
    border: none !important;
}

[data-testid="stChatInput"] button:hover {
    background-color: #b7e4c7 !important;   /* softer hover */
}
/* ── Fix red border on chat input focus/invalid ── */
[data-testid="stChatInput"] textarea:focus,
[data-testid="stChatInput"] textarea:invalid,
[data-testid="stChatInput"] textarea:focus-visible {
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
}

[data-testid="stChatInput"]:focus-within {
    border-color: #52b788 !important;
    box-shadow: 0 0 0 2px rgba(82,183,136,0.2) !important;
}

/* ── Fix red send button on hover ── */
[data-testid="stChatInput"] button:hover svg,
[data-testid="stChatInput"] button:hover {
    background-color: #b7e4c7 !important;
    color: #1a3d2b !important;
    fill: #1a3d2b !important;
}

[data-testid="stChatInput"] button svg {
    fill: #2d6a4f !important;
    color: #2d6a4f !important;
}
/* ── Nuclear fix for red border/shadow on chat input ── */
[data-testid="stChatInput"] > div,
[data-testid="stChatInput"] > div > div,
[data-testid="stChatInput"] > div > div > div {
    border: none !important;
    box-shadow: none !important;
    outline: none !important;
}

[data-testid="stChatInput"] {
    border: 1.5px solid #c8e6c9 !important;
    box-shadow: none !important;
    outline: none !important;
}

[data-testid="stChatInput"]:focus-within {
    border: 1.5px solid #52b788 !important;
    box-shadow: 0 0 0 2px rgba(82,183,136,0.15) !important;
}

/* Kill Streamlit's red invalid/focus shadow */
[data-testid="stChatInput"] textarea:focus,
[data-testid="stChatInput"] textarea:focus-visible,
[data-testid="stChatInput"] textarea:invalid {
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
    --focus-color: transparent !important;
    --invalid-color: transparent !important;
}
/* ── All inputs dark text ── */
.stTextInput input, .stTextArea textarea {
    background: var(--white) !important;
    color: #1a2e1f !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
    font-family: 'DM Sans', sans-serif !important;
}

input::placeholder, textarea::placeholder {
    color: #8aab95 !important;
}

/* ── Buttons ── */
.stButton > button {
    background: var(--white) !important;
    color: var(--green-dark) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.88rem !important;
    font-weight: 500 !important;
    transition: all 0.15s ease !important;
    box-shadow: none !important;
}

.stButton > button:hover {
    background: var(--green-pale) !important;
    border-color: var(--green-light) !important;
    color: var(--green-dark) !important;
}

.stButton > button[kind="primary"] {
    background: var(--green-light) !important;
    color: var(--white) !important;
    border-color: var(--green-light) !important;
    font-weight: 600 !important;
}

.stButton > button[kind="primary"]:hover {
    background: var(--green-mid) !important;
    border-color: var(--green-mid) !important;
    color: var(--white) !important;
}

/* ── Metrics ── */
[data-testid="stMetric"] {
    background: var(--white);
    border-radius: var(--radius-sm);
    padding: 16px 18px;
    border: 1px solid var(--border);
}

[data-testid="stMetricLabel"] p { 
    color: var(--text-sub) !important; 
}

[data-testid="stMetricValue"] div { 
    color: var(--green-dark) !important; 
}

/* ── Disclaimer ── */
.disclaimer {
    background: #fffbf0;
    border-radius: var(--radius-sm);
    padding: 10px 14px;
    border: 1px solid #e8d5a3;
    font-size: 0.78rem;
    line-height: 1.5;
    margin-top: 8px;
}

.disclaimer p { 
    color: #7a6030 !important; 
}
</style>
""", unsafe_allow_html=True)

# ─── API SETUP ─────────────────────────────────────────────
GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
genai.configure(api_key=GEMINI_API_KEY)

@st.cache_resource
def load_model():
    available = [m.name for m in genai.list_models() if "generateContent" in m.supported_generation_methods]
    preferred = ["models/gemini-1.5-flash", "models/gemini-1.0-pro", "models/gemini-pro"]
    for p in preferred:
        if p in available:
            return genai.GenerativeModel(p)
    return genai.GenerativeModel(available[0])

model = load_model()

def ask_gemini(prompt, temperature=0.7):
    try:
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=temperature,
                top_p=0.9,
                max_output_tokens=10000,
            )
        )
        return response.text
    except Exception as e:
        return f"Something went wrong: {str(e)}"

# ─── SESSION STATE ─────────────────────────────────────────
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

MOOD_FILE = os.path.join(DATA_DIR, "mood_log.json")
JOURNAL_FILE = os.path.join(DATA_DIR, "journal_entries.json")

def load_json(filepath):
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            return json.load(f)
    return []

def save_json(filepath, data):
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)
defaults = {
    "page": "Home",
    "messages": [],
    "mood_log": load_json(MOOD_FILE),
    "journal_entries": load_json(JOURNAL_FILE),
    "daily_quote": None,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

def mood_label(s):
    if s <= 2: return "Very Low"
    elif s <= 4: return "Low"
    elif s <= 6: return "Okay"
    elif s <= 8: return "Good"
    else: return "Great"

# ─── NAV BAR (HTML display only) ───────────────────────────
pages = ["Home", "Chat", "Breathe", "Journal", "Mood Tracker", "Daily Quote", "Help & Resources"]

nav_links = "".join([
    f"<span class='nav-link {'active' if st.session_state.page == p else ''}'>{p}</span>"
    for p in pages
])

st.markdown(f"""
<div class='navbar'>
    <p class='navbar-brand' style='font-size:2.6rem;'>🌿 MindEase</p>
    <div class='navbar-links'>{nav_links}</div>
    <p style='font-size:0.72rem; color:#8aab95 !important; margin:8px 0 0; text-align:center'>
    MindEase is an AI companion, not a substitute for professional mental health care.
    </p>
</div>
""", unsafe_allow_html=True)

# ─── NAV BUTTONS (actual Streamlit logic, hidden by CSS) ───
cols = st.columns(len(pages))
for i, page in enumerate(pages):
    with cols[i]:
        if st.button(page, key=f"nav_{page}", use_container_width=True,
                     type="primary" if st.session_state.page == page else "secondary"):
            st.session_state.page = page
            st.rerun()

# ─── MAIN CONTENT ──────────────────────────────────────────
page = st.session_state.page

# ═══════════════════════════════════════════════════════════
# HOME
# ═══════════════════════════════════════════════════════════
if page == "Home":
    st.markdown("""
    <div class='hero'>
        <p class='feature-label'>AI Mental Wellness — Built for Students</p>
        <h1 class='hero-title'>A safe space to talk,<br>reflect, and breathe.</h1>
        <p class='hero-sub'>MindEase is your judgment-free companion for exam stress,
        anxiety, and everyday overwhelm — in Hindi or English.</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3, gap="medium")
    features = [
        ("Chat", "💬 AI Chat", "Talk to MindEase anytime. Share how you feel, get empathetic support in Hindi or English."),
        ("Wellness", "🌬️ Breathing", "Guided breathing exercises to calm your mind in under two minutes."),
        ("Reflect", "📔 Journal", "Write your thoughts freely and get AI-powered emotional insights."),
        ("Track", "📊 Mood Tracker", "Log your daily mood and track your emotional patterns over time."),
        ("Motivate", "✨ Daily Quote", "Start your day with a personalised motivational quote."),
        ("Support", "🆘 Help & Resources", "Indian mental health helplines and resources, always available."),
    ]
    cols_f = [col1, col2, col3, col1, col2, col3]
    for i, (label, title, desc) in enumerate(features):
        with cols_f[i]:
            st.markdown(f"""
            <div class='feature-card'>
                <p class='feature-label'>{label}</p>
                <p class='feature-title'>{title}</p>
                <p class='feature-desc'>{desc}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("""
    <div class='card-tinted'>
        <p class='feature-label'>Did you know</p>
        <p style='color:#1a3d2b !important; font-size:0.97rem; margin:0; line-height:1.7'>
        1 in 4 Indian college students experiences significant academic stress.
        MindEase won't solve everything — but it is here to help you take the first step. 💚
        </p>
    </div>
    """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════
# CHAT
# ═══════════════════════════════════════════════════════════
elif page == "Chat":
    col_title, col_clear = st.columns([5, 1])
    with col_title:
        st.markdown("<p class='page-title'>💬 Chat</p>", unsafe_allow_html=True)
        st.markdown("<p class='page-sub'>Share anything on your mind — in Hindi or English.</p>", unsafe_allow_html=True)
    with col_clear:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Clear chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    SYSTEM_PROMPT = """You are MindEase, a warm and empathetic AI mental wellness companion for Indian students.
    Help with exam stress, anxiety, loneliness, and burnout.
    - Respond with empathy and warmth always
    - Keep responses to 3-5 lines, friendly and clear
    - Suggest simple coping tips (breathing, breaks, water, sleep)
    - If crisis detected, gently suggest iCall (9152987821) or Vandrevala Foundation (1860-2662-345)
    - Support Hindi and English naturally
    - End every response with one short encouraging line
    - Never diagnose. You are not a doctor."""

    if not st.session_state.messages:
        st.markdown("""
        <div class='chat-welcome'>
            <p style='font-size:2.5rem; margin:0'>🌿</p>
            <p class='chat-welcome-title'>Hi, I am MindEase.</p>
            <p class='chat-welcome-sub'>How are you feeling today? Type in Hindi or English — I am here to listen.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"], avatar="🧑" if msg["role"] == "user" else "🌿"):
                st.markdown(f"<p style='color:#1a2e1f !important; margin:0; white-space:pre-wrap; word-wrap:break-word'>{msg['content']}</p>", unsafe_allow_html=True)

    user_input = st.chat_input("How are you feeling today?")
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})

        # Build proper Gemini history (all messages except the latest user one)
        gemini_history = []
        for m in st.session_state.messages[:-1]:
            gemini_history.append({
                "role": "user" if m["role"] == "user" else "model",
                "parts": [m["content"]]
            })

        with st.spinner(""):
            chat = model.start_chat(history=gemini_history)
            # Inject system prompt only on first message
            full_message = SYSTEM_PROMPT + "\n\nStudent: " + user_input if not gemini_history else user_input
            reply = chat.send_message(
                full_message,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    top_p=0.9,
                    max_output_tokens=1000,
                )
            ).text

        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.rerun()

# ═══════════════════════════════════════════════════════════
# BREATHE
# ═══════════════════════════════════════════════════════════
elif page == "Breathe":
    st.markdown("<p class='page-title'>🌬️ Breathing Exercises</p>", unsafe_allow_html=True)
    st.markdown("<p class='page-sub'>A few deep breaths can calm your nervous system in under two minutes.</p>", unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1], gap="large")
    with col1:
        st.markdown("""
        <div class='card'>
            <p class='section-label'>Animated guide</p>
            <div class='breathe-wrap'>
                <div class='breathe-circle'>Breathe</div>
                <p class='breathe-label'>Expand with the circle as you inhale, relax as you exhale</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class='card'>
            <p class='section-label'>4-7-8 Technique</p>
            <p style='color:#1a3d2b !important; font-size:0.95rem; line-height:1.9; margin:0 0 6px 0'>
            Inhale for <strong>4 seconds</strong><br>
            Hold for <strong>7 seconds</strong><br>
            Exhale slowly for <strong>8 seconds</strong>
            </p>
            <p style='color:#4a6355 !important; font-size:0.85rem; margin:8px 0 0'>Repeat 3–4 times. Activates your body's natural relaxation response.</p>
        </div>
        <div class='card'>
            <p class='section-label'>Box Breathing</p>
            <p style='color:#1a3d2b !important; font-size:0.95rem; line-height:1.9; margin:0 0 6px 0'>
            Inhale for <strong>4 seconds</strong><br>
            Hold for <strong>4 seconds</strong><br>
            Exhale for <strong>4 seconds</strong><br>
            Hold for <strong>4 seconds</strong>
            </p>
            <p style='color:#4a6355 !important; font-size:0.85rem; margin:8px 0 0'>Used by athletes to manage stress under pressure.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class='card-tinted'>
        <p class='section-label'>Why it works</p>
        <p style='color:#1a3d2b !important; font-size:0.95rem; line-height:1.7; margin:0'>
        Deep breathing activates the parasympathetic nervous system — your body's rest mode.
        It lowers heart rate, reduces cortisol, and signals your brain that you are safe.
        Even three slow breaths can make a measurable difference in under 60 seconds.
        </p>
    </div>
    <div class='card'>
        <p class='section-label'>Quick calm tips</p>
        <p style='color:#1a3d2b !important; font-size:0.95rem; line-height:2.2; margin:0'>
        Splash cold water on your face &nbsp;&middot;&nbsp;
        Step outside for five minutes &nbsp;&middot;&nbsp;
        Place one hand on your chest and breathe slowly &nbsp;&middot;&nbsp;
        Count backwards from ten out loud
        </p>
    </div>
    """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════
# JOURNAL
# ═══════════════════════════════════════════════════════════
elif page == "Journal":
    st.markdown("<p class='page-title'>📔 Journal</p>", unsafe_allow_html=True)
    st.markdown("<p class='page-sub'>Write freely — MindEase will gently reflect what it senses in your words.</p>", unsafe_allow_html=True)

    col1, col2 = st.columns([3, 2], gap="large")
    with col1:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<p class='section-label'>Today's entry</p>", unsafe_allow_html=True)
        journal_text = st.text_area("Write here", placeholder="Today I felt... / Aaj mujhe laga...", height=220, label_visibility="collapsed")
        if st.button("Save and get insight", use_container_width=True, type="primary"):
            if journal_text.strip():
                with st.spinner("Reading your entry..."):
                    prompt = f"""A student wrote this journal entry: "{journal_text}"
                    As MindEase, a warm mental wellness companion:
                    1. In 2 lines, gently reflect the emotions you sense
                    2. Give 2 simple, practical suggestions
                    3. End with one warm encouraging sentence
                    Keep it brief, warm, and supportive. Do not diagnose."""
                    insight = ask_gemini(prompt, temperature=0.6)
                st.session_state.journal_entries.append({
                    "date": datetime.now().strftime("%d %b %Y"),
                    "time": datetime.now().strftime("%I:%M %p"),
                    "text": journal_text,
                    "insight": insight
                })
                save_json(JOURNAL_FILE, st.session_state.journal_entries)
                st.markdown(f"""
                <div class='insight-box'>
                    <p class='section-label'>MindEase reflection</p>
                    <p class='insight-text'>{insight}</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.warning("Please write something first.")
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("<p class='section-label'>Past entries</p>", unsafe_allow_html=True)
        if not st.session_state.journal_entries:
            st.markdown("""
            <div class='card' style='text-align:center; padding:40px 20px'>
                <p style='color:#4a6355 !important; font-size:0.9rem; margin:0'>No entries yet.<br>Start writing to see them here.</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            for entry in reversed(st.session_state.journal_entries[-5:]):
                with st.expander(f"{entry['date']}  ·  {entry['time']}"):
                    st.write(entry['text'])
                    st.markdown(f"**Reflection:** {entry['insight']}")

# ═══════════════════════════════════════════════════════════
# MOOD TRACKER
# ═══════════════════════════════════════════════════════════
elif page == "Mood Tracker":
    st.markdown("<p class='page-title'>📊 Mood Tracker</p>", unsafe_allow_html=True)
    st.markdown("<p class='page-sub'>Track your emotional journey over time.</p>", unsafe_allow_html=True)

    col1, col2 = st.columns([2, 3], gap="large")
    with col1:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<p class='section-label'>Log your mood</p>", unsafe_allow_html=True)
        mood_score = st.slider("Mood", 1, 10, 5, label_visibility="collapsed")
        st.markdown("""
        <style>
        div[data-testid="stSlider"] > div > div > div > div {
            background: #52b788 !important;
        }
        div[data-testid="stSlider"] > div > div > div > div > div {
            background: #2d6a4f !important;
            border-color: #2d6a4f !important;
        }
        </style>
        """, unsafe_allow_html=True)
        lbl = mood_label(mood_score)
        st.markdown(f"""
        <div style='text-align:center; padding:12px 0 16px'>
            <p style='font-family:"DM Serif Display",serif; font-size:2rem; color:#1a3d2b !important; margin:0'>
                {mood_score}<span style='font-size:1rem; color:#4a6355 !important'>/10</span>
            </p>
            <p style='font-size:0.85rem; color:#52b788 !important; margin:4px 0 0; font-weight:500'>{lbl}</p>
        </div>
        """, unsafe_allow_html=True)
        mood_note = st.text_input("Add a note", placeholder="e.g. stressed about exam...", label_visibility="collapsed")
        if st.button("Log mood", use_container_width=True, type="primary"):
            st.session_state.mood_log.append({
                "date": datetime.now().strftime("%d %b"),
                "time": datetime.now().strftime("%I:%M %p"),
                "mood": mood_score,
                "level": lbl,
                "note": mood_note,
            })
            save_json(MOOD_FILE, st.session_state.mood_log)
            st.success("Mood logged.")
        st.markdown("</div>", unsafe_allow_html=True)

        if st.session_state.mood_log:
            avg = sum(e["mood"] for e in st.session_state.mood_log) / len(st.session_state.mood_log)
            latest = st.session_state.mood_log[-1]["mood"]
            c1, c2 = st.columns(2)
            with c1: st.metric("Latest", f"{latest}/10")
            with c2: st.metric("Average", f"{avg:.1f}/10")

    with col2:
        if st.session_state.mood_log:
            st.markdown("<p class='section-label'>Mood over time</p>", unsafe_allow_html=True)
            df = pd.DataFrame(st.session_state.mood_log)
            st.line_chart(df.set_index("date")["mood"], color="#52b788", height=200)
            st.markdown("<p class='section-label' style='margin-top:20px'>Recent logs</p>", unsafe_allow_html=True)
            for entry in reversed(st.session_state.mood_log[-7:]):
                note_html = f"<br><span style='color:#4a6355 !important; font-size:0.82rem'>{entry['note']}</span>" if entry.get('note') else ""
                st.markdown(f"""
                <div class='mood-item'>
                    <div>
                        <span class='mood-score'>{entry['mood']}/10</span>
                        <span style='color:#52b788 !important; font-size:0.8rem; margin-left:8px'>{entry['level']}</span>
                        {note_html}
                    </div>
                    <span class='mood-meta'>{entry['date']}, {entry['time']}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class='card' style='text-align:center; padding:60px 20px'>
                <p style='color:#4a6355 !important; font-size:0.9rem; margin:0'>Log your first mood to see your chart here.</p>
            </div>
            """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════
# DAILY QUOTE
# ═══════════════════════════════════════════════════════════
elif page == "Daily Quote":
    st.markdown("<p class='page-title'>✨ Daily Quote</p>", unsafe_allow_html=True)
    st.markdown("<p class='page-sub'>A moment of perspective to start your day.</p>", unsafe_allow_html=True)

    if st.session_state.daily_quote is None or st.button("Generate new quote", type="primary"):
        with st.spinner("Generating..."):
            prompt = """Generate one original, thoughtful motivational quote for an Indian college student
            dealing with stress. Make it warm and genuine, not cliche.
            Format exactly:
            QUOTE: [the quote]
            AUTHOR: [a realistic Indian name]
            Nothing else."""
            st.session_state.daily_quote = ask_gemini(prompt, temperature=0.9)

    raw = st.session_state.daily_quote or ""
    quote_text, author_text = raw, ""
    if "QUOTE:" in raw and "AUTHOR:" in raw:
        try:
            quote_text = raw.split("QUOTE:")[1].split("AUTHOR:")[0].strip()
            author_text = raw.split("AUTHOR:")[1].strip()
        except: pass
    elif "QUOTE:" in raw:
        try:
            quote_text = raw.split("QUOTE:")[1].strip()
        except: pass

    st.markdown(f"""
    <div class='quote-box'>
        {quote_text}
        {"<p class='quote-author'>— " + author_text + "</p>" if author_text else ""}
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<p class='section-label' style='margin-top:28px'>More inspiration</p>", unsafe_allow_html=True)
    quotes = [
        ("You don't have to be perfect to be doing well.", "Priya Nair"),
        ("Rest is not quitting. It is part of the work.", "Dr. Arjun Mehta"),
        ("Every small step you take is real progress.", "Sunita Rao"),
        ("Your mental health matters more than any grade.", "Vikram Iyer"),
        ("It is okay to ask for help. That takes courage.", "Ananya Sharma"),
        ("Difficult days are building something in you.", "Rahul Desai"),
    ]
    col1, col2 = st.columns(2, gap="medium")
    for i, (q, a) in enumerate(quotes):
        with (col1 if i % 2 == 0 else col2):
            st.markdown(f"""
            <div class='mini-quote'>
                <p>"{q}"</p>
                <span>— {a}</span>
            </div>
            """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════
# HELP & RESOURCES
# ═══════════════════════════════════════════════════════════
elif page == "Help & Resources":
    st.markdown("<p class='page-title'>🆘 Help & Resources</p>", unsafe_allow_html=True)
    st.markdown("<p class='page-sub'>You are never alone. Real support is just a call away.</p>", unsafe_allow_html=True)

    st.markdown("""
    <div class='card-alert'>
        <p style='font-weight:600; color:#c62828 !important; margin:0 0 4px'>In immediate danger?</p>
        <p style='color:#b71c1c !important; margin:0; font-size:0.95rem'>
        Call <strong>iCall: 9152987821</strong> or go to your nearest hospital emergency. You matter.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<p class='section-label'>Indian mental health helplines</p>", unsafe_allow_html=True)
    helplines = [
        ("iCall (TISS Mumbai)", "9152987821", "Mon–Sat, 10am–8pm", "Free counselling for students — call or WhatsApp"),
        ("Vandrevala Foundation", "1860-266-2345", "24 / 7", "Free, confidential mental health support"),
        ("NIMHANS Helpline", "080-46110007", "24 / 7", "National Institute of Mental Health & Neurosciences"),
        ("Snehi", "9582208181", "Daily, 10am–10pm", "Emotional support in Hindi, English and more"),
        ("AASRA", "9820466726", "24 / 7", "Pan-India suicide prevention helpline"),
    ]
    for name, number, hours, desc in helplines:
        st.markdown(f"""
        <div class='helpline'>
            <p class='helpline-name'>{name}</p>
            <p class='helpline-number'>{number}</p>
            <p class='helpline-meta'>{hours} &nbsp;&middot;&nbsp; {desc}</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.markdown("""
        <div class='card'>
            <p class='section-label'>Online resources</p>
            <p style='color:#1a3d2b !important; font-size:0.92rem; line-height:2.2; margin:0'>
            <a href='https://icallhelpline.org' target='_blank' style='color:#2d6a4f !important; text-decoration:none'>iCall India</a><br>
            <a href='https://www.vandrevalafoundation.com' target='_blank' style='color:#2d6a4f !important; text-decoration:none'>Vandrevala Foundation</a><br>
            <a href='https://nimhans.ac.in' target='_blank' style='color:#2d6a4f !important; text-decoration:none'>NIMHANS</a><br>
            <a href='https://www.who.int/mental_health' target='_blank' style='color:#2d6a4f !important; text-decoration:none'>WHO Mental Health</a>
            </p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class='card'>
            <p class='section-label'>When to reach out</p>
            <p style='color:#1a3d2b !important; font-size:0.92rem; line-height:2.1; margin:0'>
            Feeling hopeless for more than two weeks<br>
            Withdrawing from people you care about<br>
            Unable to eat, sleep, or study<br>
            Thoughts of harming yourself<br>
            Persistent anxiety or panic attacks
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class='card-tinted' style='text-align:center; padding:36px; margin-top:8px'>
        <p style='font-family:"DM Serif Display",serif; font-size:1.25rem; color:#1a3d2b !important; margin:0 0 8px'>
        Asking for help is not weakness. 💚
        </p>
        <p style='color:#4a6355 !important; font-size:0.92rem; margin:0'>
        Every person you admire has had moments of struggle. You are not alone.
        </p>
    </div>
    """, unsafe_allow_html=True)

# ── Global disclaimer (shown on every page) ──────────────
st.markdown("""
<div class='disclaimer'>
    <p>⚠️ <strong>Disclaimer:</strong> MindEase is an AI wellness companion and does not provide
    medical advice, diagnosis, or treatment. If you are in crisis, please contact
    <strong>iCall: 9152987821</strong> or <strong>Vandrevala Foundation: 1860-2662-345</strong>.
    Always consult a qualified mental health professional for serious concerns.</p>
</div>
""", unsafe_allow_html=True)
