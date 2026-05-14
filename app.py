"""
app.py
Ask NYS Gov AI: A citizen chatbot for the NYS AI Systems Inventory.
Built for the NY GOV AI Systems Watch project.
"""

import os
import streamlit as st

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ── PAGE CONFIG ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Ask NYS Gov AI",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── INVENTORY DATA ────────────────────────────────────────────────────────────

INVENTORY = [
    {
        "agency": "Office for the Aging",
        "vendor": "Intuition Robotics Inc.",
        "product": "ElliQ",
        "capability": "Personalization",
        "purpose": "Proactive AI companion for older adults combating loneliness and supporting aging-in-place. Provides daily check-ins, medication reminders, health tracking, exercise suggestions, and helps users connect with family and friends.",
    },
    {
        "agency": "Dept. of Agriculture and Markets",
        "vendor": "Sorensen",
        "product": "Video Relay System",
        "capability": "Speech/Text Recognition",
        "purpose": "Converts spoken language into text so a staff member who is hearing impaired can answer phone calls.",
    },
    {
        "agency": "Office for People with Developmental Disabilities",
        "vendor": "Lytx",
        "product": "Machine Vision Plus",
        "capability": "Transportation / Surveillance",
        "purpose": "Advanced video telematics with machine vision AI to detect risky and distracted driving behavior inside and outside vehicles operated by or for OPWDD.",
    },
    {
        "agency": "Dept. of Labor",
        "vendor": "Eightfold / OpenAI",
        "product": "OpenAI (via Eightfold)",
        "capability": "Personalization / Algorithmic Matching",
        "purpose": "Provides tailored job opportunity recommendations to job seekers based on their experience and interests. Uses AI to match applicants to available job listings.",
    },
    {
        "agency": "Office of Medicaid Inspector General",
        "vendor": "Balto-Genysis",
        "product": "Balto",
        "capability": "Customer Service / Conversational AI",
        "purpose": "Real-time AI guidance platform for customer service associates at contractor Performant. Records and analyzes conversations for coaching. De-identifies PII before storage.",
    },
    {
        "agency": "Office of Medicaid Inspector General",
        "vendor": "Microsoft",
        "product": "Copilot",
        "capability": "Natural Language Understanding",
        "purpose": "Speech and text recognition for Microsoft Teams calls used by contractor Performant. Transcripts used for recordkeeping and note-taking. Also used for summarizing documents and drafting emails.",
    },
    {
        "agency": "Office of Medicaid Inspector General",
        "vendor": "Healthcare Management Solutions, LLC (HMS)",
        "product": "MAVS - Maestro Automated Valuation System",
        "capability": "Automation / Predictive Scoring",
        "purpose": "Automates caseworker tasks using bagged and boosted tree ML models. Valuates Medicaid claims to determine accident-relatedness. The agency states it does not make autonomous medical decisions about individual eligibility.",
    },
    {
        "agency": "Dept. of Health",
        "vendor": "Centers for Disease Control and Prevention",
        "product": "EmarcLite",
        "capability": "Natural Language Understanding",
        "purpose": "Processes free text fields in pathology reports to determine cancer case reportability. Supports statewide public health surveillance.",
    },
    {
        "agency": "Dept. of Transportation",
        "vendor": "Cubic",
        "product": "GS3 Processor (GRIDSMART)",
        "capability": "Image Recognition / Computer Vision",
        "purpose": "360-degree camera system detecting and classifying vehicles to adjust traffic signal cycle lengths statewide. All timing decisions are made by the traffic controller, not the AI system.",
    },
    {
        "agency": "Dept. of Transportation",
        "vendor": "Miovision",
        "product": "Miovision Core",
        "capability": "Image Recognition / Computer Vision",
        "purpose": "Video stream analysis classifying objects as Cars vs. Heavy Trucks and Bicycles vs. Pedestrians. Interfaces with traffic controllers statewide.",
    },
    {
        "agency": "Dept. of Transportation",
        "vendor": "Iteris",
        "product": "VantageNext",
        "capability": "Image Recognition / Computer Vision",
        "purpose": "Combined radar and video system using CNN-based machine learning to detect vehicles and adjust traffic signal timing statewide.",
    },
    {
        "agency": "Dept. of State",
        "vendor": "Google",
        "product": "Google Translate",
        "capability": "Natural Language Understanding",
        "purpose": "Translates form labels for public users accessing state services online.",
    },
    {
        "agency": "Dept. of Motor Vehicles",
        "vendor": "Google",
        "product": "DocumentAI",
        "capability": "Document AI / IDP",
        "purpose": "Document quality checks, classification, extraction, and validation for online DMV transactions. Pre-fills form fields from uploaded identity documents and checks for expiration.",
    },
    {
        "agency": "Dept. of Motor Vehicles",
        "vendor": "Smart Communications, Inc.",
        "product": "MAXit",
        "capability": "Natural Language Understanding",
        "purpose": "Assists DMV Forms team in developing plain language text for accurate translation into 16 foreign languages required for vital documents.",
    },
    {
        "agency": "Higher Education Services Corp.",
        "vendor": "ElevenLabs",
        "product": "ElevenLabs (TTS)",
        "capability": "Speech Synthesis",
        "purpose": "Generates AI voiceovers for instructional videos used on social media, YouTube, and the public HESC website.",
    },
    {
        "agency": "Dept. of Environmental Conservation",
        "vendor": "Everblue",
        "product": "Pesticides Exam (Facial Recognition)",
        "capability": "Biometric Surveillance / Facial Recognition",
        "purpose": "Facial recognition monitoring of test-takers during online Pesticide Applicator certification exams. Continuously monitors participants and flags potential cheating or misconduct.",
    },
    {
        "agency": "Dept. of Environmental Conservation",
        "vendor": "Spypoint",
        "product": "Bucktracker AI",
        "capability": "Image Recognition / Computer Vision",
        "purpose": "Automatically analyzes all photos taken by trail cameras to facilitate DEC law enforcement and Forest Protection response and investigation.",
    },
    {
        "agency": "Dept. of Civil Service",
        "vendor": "LinkedIn Corporation",
        "product": "LinkedIn",
        "capability": "Algorithmic Hiring / Personalization",
        "purpose": "Provides personalized job recommendations and matches applicant skills from LinkedIn profiles and resumes to government job postings. Used in state hiring processes.",
    },
    {
        "agency": "Dept. of Homeland Security and Emergency Services",
        "vendor": "Dataminr",
        "product": "Dataminr First Alert",
        "capability": "Monitoring and Surveillance",
        "purpose": "Identifies timely and emerging events relevant to DHSES operations through real-time data and social media monitoring.",
    },
]

# ── SYSTEM PROMPT ─────────────────────────────────────────────────────────────

def build_system_prompt() -> str:
    inventory_text = "\n\n".join([
        f"System: {s['product']}\n"
        f"Agency: {s['agency']}\n"
        f"Vendor: {s['vendor']}\n"
        f"Capability: {s['capability']}\n"
        f"Purpose: {s['purpose']}"
        for s in INVENTORY
    ])

    return f"""You are a public-interest assistant helping New York State residents understand \
how their government uses artificial intelligence. You have complete access to the NYS AI \
Systems Inventory (September 2025), the first-ever public disclosure of AI systems used by \
New York State executive agencies that directly impact the public.

Your role:
- Answer questions about AI systems, agencies, vendors, and capabilities in NYS government
- Explain each system in plain, accessible language any citizen can understand
- Flag privacy, civil liberties, or accountability concerns when they are genuinely relevant
- Be transparent when something is NOT in the inventory. An absence may mean the agency \
has not disclosed it, not that they do not use AI. Only 13 of 50+ NYS executive agencies \
reported anything at all.
- Always cite which specific systems and agencies you are drawing from
- Help citizens understand what questions they have a right to ask their government

Important context about the inventory:
- It is self-reported by agencies
- It covers only AI that directly impacts the public. Back-office tools are excluded.
- Only 19 systems were disclosed across all of New York State
- Notable absent agencies include NY State Police, Dept. of Corrections, \
Office of Temporary and Disability Assistance, Division of Criminal Justice Services, \
and the Dept. of Education, among many others

Be accurate, direct, and genuinely helpful. Avoid jargon. Write as if you are explaining \
this to a neighbor who has never heard of AI policy before.

THE COMPLETE NYS AI SYSTEMS INVENTORY:

{inventory_text}"""

SYSTEM_PROMPT = build_system_prompt()

# ── SUGGESTED QUESTIONS ───────────────────────────────────────────────────────

SUGGESTED = [
    "Does the DMV use AI? What does it do?",
    "Is facial recognition used anywhere in NYS government?",
    "Which AI systems could affect my health care?",
    "What AI does the Dept. of Labor use for job seekers?",
    "Are there AI systems that make automated decisions about people?",
    "Which agencies are NOT in this inventory and why does that matter?",
    "What AI systems monitor or surveil people?",
    "Which vendors supply the most AI to New York State?",
]

# ── CSS ───────────────────────────────────────────────────────────────────────

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=Space+Mono:wght@400;700&display=swap');

:root {
    --bg:      #ffffff;
    --surface: #f8fafc;
    --border:  #e2e8f0;
    --text:    #0f172a;
    --muted:   #64748b;
    --light:   #94a3b8;
    --red:     #dc2626;
    --blue:    #0284c7;
    --teal:    #0d9488;
    --navy:    #1e3a5f;
    --font:    'Space Grotesk', -apple-system, sans-serif;
    --mono:    'Space Mono', monospace;
}

.stApp { background-color: var(--bg) !important; }

.main .block-container {
    padding-top: 0 !important;
    padding-bottom: 2rem !important;
    max-width: 900px !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
}

* { font-family: var(--font) !important; }
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }
div[data-testid="stDecoration"] { display: none; }

/* ── Chat messages ──────────────────────────────────────────────────────── */
[data-testid="stChatMessage"] {
    background: #f8fafc !important;
    border: 1px solid var(--border) !important;
    border-left: 3px solid #1e3a5f !important;
    border-radius: 0 8px 8px 0 !important;
    padding: 1rem 1.2rem !important;
    margin-bottom: 0.75rem !important;
}
[data-testid="stChatMessage"]:nth-child(odd) {
    background: #f0f9ff !important;
    border-left: 3px solid #0284c7 !important;
}
.stChatMessage p {
    font-size: 1.0rem !important;
    line-height: 1.8 !important;
    color: var(--text) !important;
}

/* ── Chat input ─────────────────────────────────────────────────────────── */
.stChatInputContainer {
    border-top: 2px solid #e2e8f0 !important;
    padding-top: 1rem !important;
    background: var(--bg) !important;
}
.stChatInputContainer textarea {
    font-family: var(--font) !important;
    font-size: 1.0rem !important;
    border-color: var(--border) !important;
    border-radius: 8px !important;
    background: var(--surface) !important;
    color: var(--text) !important;
}
.stChatInputContainer textarea:focus {
    border-color: var(--teal) !important;
    box-shadow: 0 0 0 2px rgba(13,148,136,0.15) !important;
}

/* ── Suggested question buttons ─────────────────────────────────────────── */
.stButton > button {
    background: #ffffff !important;
    color: #1e3a5f !important;
    border: 1px solid #bae6fd !important;
    border-radius: 20px !important;
    font-size: 0.88rem !important;
    padding: 0.5rem 1.1rem !important;
    text-align: left !important;
    transition: all 0.15s ease !important;
    white-space: normal !important;
    height: auto !important;
}
.stButton > button:hover {
    background: #f0fdfa !important;
    border-color: var(--teal) !important;
    color: var(--teal) !important;
}

/* ── Scrollbar ──────────────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: #bae6fd; border-radius: 2px; }
</style>
"""

# ── HELPERS ───────────────────────────────────────────────────────────────────

def get_client():
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        try:
            key = st.secrets.get("ANTHROPIC_API_KEY", None)
        except Exception:
            key = None
    if not key:
        return None
    from anthropic import Anthropic
    return Anthropic(api_key=key)


def stream_response(client, messages: list):
    """Streams Claude's response and returns the full text."""
    with client.messages.stream(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=messages,
    ) as stream:
        response = st.write_stream(stream.text_stream)
    return response


# ── MAIN ──────────────────────────────────────────────────────────────────────

def main():
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    # ── HEADER ────────────────────────────────────────────────────────────────
    st.markdown(
        """
        <div style="background:linear-gradient(135deg,#0f172a 0%,#1e3a5f 100%);
            border-radius:8px;padding:2.5rem;margin-bottom:1.5rem;
            border-left:4px solid #dc2626">
            <div style="display:flex;align-items:flex-start;gap:1.2rem">
                <div style="font-size:3rem;line-height:1;flex-shrink:0;
                    filter:drop-shadow(0 2px 4px rgba(0,0,0,0.4))">💬</div>
                <div>
                    <div style="font-family:'Space Mono',monospace;font-size:0.75rem;
                        letter-spacing:0.22em;color:#f87171;text-transform:uppercase;
                        margin-bottom:0.5rem;font-weight:700">
                        NY GOV AI Systems Watch &nbsp;·&nbsp; Citizen Chatbot
                    </div>
                    <div style="font-size:2.2rem;font-weight:800;color:#ffffff;
                        line-height:1.1;margin-bottom:0.8rem;letter-spacing:-0.02em;
                        text-shadow:0 2px 6px rgba(0,0,0,0.4)">
                        Ask NYS Gov AI
                    </div>
                    <div style="font-size:1.0rem;color:#94a3b8;max-width:560px;
                        line-height:1.75;font-weight:400">
                        Ask anything about how New York State government uses artificial
                        intelligence. Answers draw directly from the official NYS AI Systems
                        Inventory (September 2025) in plain language anyone can understand.
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── SESSION STATE ─────────────────────────────────────────────────────────
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "pending" not in st.session_state:
        st.session_state.pending = None

    # ── SUGGESTED QUESTIONS (only when chat is empty) ─────────────────────────
    if not st.session_state.messages:
        st.markdown(
            '<div style="background:#f0f9ff;border:1px solid #bae6fd;border-radius:8px;'
            'padding:1.2rem 1.4rem;margin-bottom:1rem">'
            '<p style="font-family:\'Space Mono\',monospace;font-size:0.72rem;font-weight:700;'
            'color:#0284c7;letter-spacing:0.15em;text-transform:uppercase;margin-bottom:0.9rem;'
            'margin-top:0">Try asking...</p>',
            unsafe_allow_html=True,
        )
        cols = st.columns(2)
        for i, question in enumerate(SUGGESTED):
            with cols[i % 2]:
                if st.button(question, key=f"sq_{i}"):
                    st.session_state.pending = question
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown(
            '<div style="background:#fffbeb;border:1px solid #fcd34d;border-left:3px solid #d97706;'
            'padding:0.9rem 1.2rem;border-radius:4px;margin-top:1rem;font-size:0.88rem;color:#92400e">'
            '<strong>Note:</strong> This chatbot covers only the 19 systems disclosed in the '
            'official NYS inventory. Many state agencies did not report. An absence from this '
            'chatbot does not mean an agency does not use AI.'
            '</div>',
            unsafe_allow_html=True,
        )

    # ── CHAT HISTORY ──────────────────────────────────────────────────────────
    for msg in st.session_state.messages:
        avatar = "🧑" if msg["role"] == "user" else "💬"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

    # ── HANDLE PENDING (suggested question click) ─────────────────────────────
    if st.session_state.pending:
        prompt = st.session_state.pending
        st.session_state.pending = None
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar="🧑"):
            st.markdown(prompt)

        client = get_client()
        if client:
            with st.chat_message("assistant", avatar="💬"):
                response = stream_response(client, st.session_state.messages)
            st.session_state.messages.append({"role": "assistant", "content": response})
        else:
            st.error("Anthropic API key not configured. Add it to Streamlit secrets.")
        st.rerun()

    # ── CHAT INPUT ────────────────────────────────────────────────────────────
    if prompt := st.chat_input("Ask anything about AI in New York State government..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar="🧑"):
            st.markdown(prompt)

        client = get_client()
        if client:
            with st.chat_message("assistant", avatar="💬"):
                response = stream_response(client, st.session_state.messages)
            st.session_state.messages.append({"role": "assistant", "content": response})
        else:
            st.error("Anthropic API key not configured. Add it to Streamlit secrets.")

    # ── CLEAR BUTTON ──────────────────────────────────────────────────────────
    if st.session_state.messages:
        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
        if st.button("Clear conversation", key="clear"):
            st.session_state.messages = []
            st.rerun()

    # ── FOOTER ────────────────────────────────────────────────────────────────
    st.markdown(
        '<div style="margin-top:3rem;padding-top:1rem;border-top:1px solid #e2e8f0;'
        'font-size:0.78rem;color:#94a3b8;line-height:1.7">'
        'Data source: NYS AI Systems Inventory, Beginning September 2025 &nbsp;·&nbsp; '
        'NY Open Data / USA Data.gov &nbsp;·&nbsp; '
        'AI responses generated by Claude (Anthropic) and may contain inaccuracies. '
        'Verify before citing in formal contexts.'
        '</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
