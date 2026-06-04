"""
app.py – AutoCare Solutions Customer Support AI
================================================
Streamlit web application providing an AI-powered customer support chat interface.

Features:
  - RAG-powered Q&A with document citations
  - Function calling (search + ticket creation)
  - GitHub Issues ticket integration
  - Full conversation history
  - Company branding
"""

import sys
import os
from pathlib import Path
from typing import List, Dict, Any

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))
import config

# ── Page Configuration ────────────────────────────────────────────────────────
st.set_page_config(
    page_title=f"{config.COMPANY_NAME} – Customer Support",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": f"mailto:{config.COMPANY_EMAIL}",
        "Report a bug": None,
        "About": f"# {config.COMPANY_NAME}\nAI-Powered Customer Support",
    },
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── Gradient background ── */
.stApp {
    background: linear-gradient(135deg, #0a0e1a 0%, #0d1b2e 50%, #0a1628 100%);
}

/* ── Header banner ── */
.header-banner {
    background: linear-gradient(135deg, #1a3a6b 0%, #0e2a50 50%, #152d52 100%);
    border-radius: 16px;
    padding: 24px 32px;
    margin-bottom: 20px;
    border: 1px solid rgba(99, 179, 237, 0.3);
    box-shadow: 0 8px 32px rgba(0,0,0,0.4);
}

.header-title {
    font-size: 2rem;
    font-weight: 700;
    color: #e2e8f0;
    margin: 0;
}

.header-sub {
    font-size: 1rem;
    color: #90cdf4;
    margin-top: 4px;
}

.online-badge {
    background: linear-gradient(90deg, #22c55e, #16a34a);
    color: white;
    border-radius: 20px;
    padding: 4px 14px;
    font-size: 0.8rem;
    font-weight: 600;
    display: inline-block;
    margin-top: 8px;
}

/* ── Chat messages ── */
[data-testid="stChatMessage"] {
    border-radius: 12px;
    margin-bottom: 8px;
}

/* ── Citation cards ── */
.citation-card {
    background: linear-gradient(135deg, rgba(26,58,107,0.6), rgba(14,42,80,0.6));
    border: 1px solid rgba(99,179,237,0.4);
    border-radius: 10px;
    padding: 10px 16px;
    margin: 6px 0;
    font-size: 0.85rem;
    color: #90cdf4;
}

.citation-card strong { color: #63b3ed; }

/* ── Metric cards ── */
.metric-card {
    background: linear-gradient(135deg, rgba(26,58,107,0.5), rgba(14,42,80,0.5));
    border: 1px solid rgba(99,179,237,0.25);
    border-radius: 12px;
    padding: 16px;
    text-align: center;
}

.metric-value {
    font-size: 1.8rem;
    font-weight: 700;
    color: #63b3ed;
}

.metric-label {
    font-size: 0.8rem;
    color: #90cdf4;
    margin-top: 2px;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1b2e 0%, #0a1628 100%);
    border-right: 1px solid rgba(99,179,237,0.15);
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #1a56db, #1e40af);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    padding: 10px 20px;
    transition: all 0.2s ease;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #2563eb, #1d4ed8);
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(37,99,235,0.4);
}

/* ── Input fields ── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: rgba(14,42,80,0.8);
    border: 1px solid rgba(99,179,237,0.3);
    border-radius: 8px;
    color: #e2e8f0;
}

/* ── Section divider ── */
.section-header {
    color: #90cdf4;
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin: 16px 0 8px 0;
}

/* ── Ticket form ── */
.ticket-form {
    background: linear-gradient(135deg, rgba(26,58,107,0.4), rgba(14,42,80,0.4));
    border: 1px solid rgba(99,179,237,0.3);
    border-radius: 14px;
    padding: 20px;
}

/* ── Success message ── */
.success-box {
    background: linear-gradient(135deg, rgba(22,101,52,0.5), rgba(20,83,45,0.5));
    border: 1px solid rgba(74,222,128,0.4);
    border-radius: 10px;
    padding: 12px 16px;
    color: #86efac;
}

/* ── Doc badge ── */
.doc-badge {
    background: rgba(99,179,237,0.15);
    border: 1px solid rgba(99,179,237,0.25);
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 0.82rem;
    color: #90cdf4;
    margin: 4px 0;
}
</style>
""", unsafe_allow_html=True)


# ── Session State Init ────────────────────────────────────────────────────────

def _init_state():
    """Initialise all session state variables once."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "citations_map" not in st.session_state:
        st.session_state.citations_map = {}   # {msg_index: [citations]}
    if "engine" not in st.session_state:
        st.session_state.engine = None
    if "collection" not in st.session_state:
        st.session_state.collection = None
    if "db_ready" not in st.session_state:
        st.session_state.db_ready = False
    if "tickets_created" not in st.session_state:
        st.session_state.tickets_created = 0
    if "show_ticket_form" not in st.session_state:
        st.session_state.show_ticket_form = False

_init_state()


# ── Backend Loader ────────────────────────────────────────────────────────────

@st.cache_resource(show_spinner=False)
def load_backend():
    """Load RAG collection and ChatEngine once (cached across reruns)."""
    try:
        from src.rag        import get_chroma_collection, search
        from src.chat_engine import ChatEngine

        db_path = Path(config.CHROMA_DB_PATH)
        if not db_path.exists():
            return None, None, "Vector DB not found. Run: python scripts/ingest.py"

        _, collection = get_chroma_collection(config.CHROMA_DB_PATH)
        count = collection.count()
        if count == 0:
            return None, None, "Vector DB is empty. Run: python scripts/ingest.py"

        if not config.GEMINI_API_KEY:
            return None, None, "GEMINI_API_KEY not set. Add it to your .env file."

        engine = ChatEngine(rag_collection=collection)
        return collection, engine, None

    except Exception as e:
        return None, None, str(e)


# ── Load Backend ──────────────────────────────────────────────────────────────

with st.spinner("🔄 Loading AI engine …"):
    _collection, _engine, _error = load_backend()

if _engine and not st.session_state.engine:
    st.session_state.engine     = _engine
    st.session_state.collection = _collection
    st.session_state.db_ready   = True


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    # Company logo / header
    st.markdown(f"""
    <div style="text-align:center; padding: 16px 0 8px 0;">
        <div style="font-size:2.5rem;">🚗</div>
        <div style="font-size:1.1rem; font-weight:700; color:#e2e8f0;">
            {config.COMPANY_NAME}
        </div>
        <div style="font-size:0.78rem; color:#90cdf4;">Customer Support AI</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # System status
    st.markdown('<div class="section-header">System Status</div>', unsafe_allow_html=True)
    if st.session_state.db_ready:
        st.success("✅ AI Engine: Online")
        doc_count = st.session_state.collection.count() if st.session_state.collection else 0
        st.info(f"📊 {doc_count:,} knowledge chunks indexed")
    else:
        st.error("❌ AI Engine: Offline")
        if _error:
            st.caption(f"Error: {_error}")

    st.divider()

    # Knowledge Base docs
    st.markdown('<div class="section-header">Knowledge Base</div>', unsafe_allow_html=True)
    docs_dir = Path(config.DOCS_DIR)
    if docs_dir.exists():
        pdfs = sorted(docs_dir.glob("*.pdf"))
        if pdfs:
            for pdf in pdfs:
                size_mb = pdf.stat().st_size / (1024 * 1024)
                st.markdown(
                    f'<div class="doc-badge">📄 {pdf.name}<br>'
                    f'<span style="color:#63b3ed;">{size_mb:.1f} MB</span></div>',
                    unsafe_allow_html=True,
                )
        else:
            st.caption("No documents found in ./data/docs/")
    else:
        st.caption("./data/docs/ directory not found")

    st.divider()

    # Contact info
    st.markdown('<div class="section-header">Contact Info</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div style="font-size:0.82rem; color:#90cdf4; line-height:1.8;">
        📞 {config.COMPANY_PHONE}<br>
        📧 {config.COMPANY_EMAIL}<br>
        🌐 {config.COMPANY_WEBSITE}
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # Stats
    st.markdown('<div class="section-header">Session Stats</div>', unsafe_allow_html=True)
    col_a, col_b = st.columns(2)
    with col_a:
        st.metric("Messages", len(st.session_state.messages))
    with col_b:
        st.metric("Tickets", st.session_state.tickets_created)

    st.divider()

    # Actions
    st.markdown('<div class="section-header">Actions</div>', unsafe_allow_html=True)
    if st.button("🎫 Create Ticket", use_container_width=True):
        st.session_state.show_ticket_form = not st.session_state.show_ticket_form

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.citations_map = {}
        if st.session_state.engine:
            st.session_state.engine.clear_history()
        st.rerun()

    # Sample questions
    st.divider()
    st.markdown('<div class="section-header">Try These Questions</div>', unsafe_allow_html=True)
    sample_qs = [
        "What is the oil capacity for Toyota Hilux?",
        "How do I file a warranty claim?",
        "What is your return policy?",
        "How do I check my order status?",
        "What are the service intervals for Hilux?",
    ]
    for q in sample_qs:
        if st.button(q, use_container_width=True, key=f"sq_{q[:20]}"):
            st.session_state.messages.append({"role": "user", "content": q})
            st.session_state["_pending_question"] = q
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# MAIN AREA
# ══════════════════════════════════════════════════════════════════════════════

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="header-banner">
    <div style="display:flex; justify-content:space-between; align-items:center;">
        <div>
            <div class="header-title">🚗 {config.COMPANY_NAME}</div>
            <div class="header-sub">AI-Powered Customer Support — Ask me anything about your vehicle!</div>
        </div>
        <div>
            <span class="online-badge">● LIVE</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Error / offline banner ─────────────────────────────────────────────────────
if not st.session_state.db_ready:
    st.error(f"""
    ⚠️ **AI Engine Offline**

    Reason: `{_error}`

    **Setup Steps:**
    1. `pip install -r requirements.txt`
    2. Add your `GEMINI_API_KEY` to `.env`
    3. Run: `python scripts/generate_sample_docs.py`
    4. Add `toyota_hilux_manual.pdf` to `./data/docs/`
    5. Run: `python scripts/ingest.py`
    6. Restart: `streamlit run app.py`
    """)

# ── Ticket Form (collapsible) ─────────────────────────────────────────────────
if st.session_state.show_ticket_form:
    with st.container():
        st.markdown("### 🎫 Create Support Ticket")
        st.markdown('<div class="ticket-form">', unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            t_name  = st.text_input("Your Full Name *", placeholder="e.g., John Smith", key="t_name")
            t_email = st.text_input("Email Address *",  placeholder="e.g., john@example.com", key="t_email")
        with col2:
            t_summary = st.text_input("Issue Summary *", placeholder="Short title for your issue", key="t_summary")

        t_desc = st.text_area(
            "Detailed Description *",
            placeholder="Please describe your issue in detail — include vehicle model, year, symptoms …",
            height=100,
            key="t_desc",
        )

        col_btn1, col_btn2 = st.columns([1, 4])
        with col_btn1:
            submit_ticket = st.button("📤 Submit Ticket", type="primary", use_container_width=True)
        with col_btn2:
            if st.button("✖ Cancel", use_container_width=False):
                st.session_state.show_ticket_form = False
                st.rerun()

        if submit_ticket:
            if not all([t_name, t_email, t_summary, t_desc]):
                st.warning("⚠️ Please fill in all fields.")
            else:
                from src.ticket import TicketSystem
                with st.spinner("Creating ticket …"):
                    ts = TicketSystem()
                    result = ts.create_ticket(t_name, t_email, t_summary, t_desc)

                if result["success"]:
                    st.success(result["message"])
                    st.session_state.tickets_created += 1
                    st.session_state.show_ticket_form = False
                    # Add confirmation to chat
                    ai_msg = (
                        f"I've created a support ticket for you!\n\n"
                        f"**Ticket:** {result.get('ticket_id', 'LOCAL-001')}\n"
                        f"{'**URL:** ' + result['url'] if result.get('url') else ''}\n\n"
                        f"Our team will reach out to **{t_email}** within 24 hours. "
                        f"For urgent matters, call us at **{config.COMPANY_PHONE}**."
                    )
                    st.session_state.messages.append({"role": "assistant", "content": ai_msg})
                    st.rerun()
                else:
                    st.error(result["message"])

        st.markdown("</div>", unsafe_allow_html=True)
    st.divider()


# ── Chat History ───────────────────────────────────────────────────────────────

# Welcome message if no history
if not st.session_state.messages:
    st.markdown(f"""
    <div style="text-align:center; padding: 40px 20px; color: #90cdf4;">
        <div style="font-size: 3rem; margin-bottom: 12px;">👋</div>
        <div style="font-size: 1.2rem; font-weight: 600; color: #e2e8f0;">
            Hello! I'm your AI support assistant.
        </div>
        <div style="font-size: 0.95rem; margin-top: 8px;">
            I can answer questions about your vehicle using our knowledge base,<br>
            or create a support ticket if you need human assistance.
        </div>
    </div>
    """, unsafe_allow_html=True)

# Display messages
for idx, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"], avatar="🧑" if msg["role"] == "user" else "🤖"):
        st.markdown(msg["content"])

        # Show citations for assistant messages
        citations = st.session_state.citations_map.get(idx, [])
        if citations:
            with st.expander(f"📚 Sources ({len(citations)} citation(s))", expanded=False):
                for cite in citations:
                    st.markdown(
                        f'<div class="citation-card">'
                        f'<strong>📄 {cite["source"]}</strong> — Page {cite["page"]}'
                        f'</div>',
                        unsafe_allow_html=True,
                    )


# ── Handle pending question from sidebar buttons ───────────────────────────────
_pending = st.session_state.pop("_pending_question", None)


# ── Chat Input ─────────────────────────────────────────────────────────────────
user_input = st.chat_input(
    "Ask me about your vehicle, parts, warranty, or anything else …",
    disabled=not st.session_state.db_ready,
)

# Unify: from chat input or from sidebar button
question = user_input or _pending

if question and st.session_state.db_ready and st.session_state.engine:
    # Add user message (if from sidebar, already added; avoid duplicate)
    if user_input:
        st.session_state.messages.append({"role": "user", "content": question})

    # Show user bubble immediately
    with st.chat_message("user", avatar="🧑"):
        st.markdown(question)

    # Get AI response
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("🔍 Searching knowledge base …"):
            try:
                response_text, citations = st.session_state.engine.chat(question)
            except Exception as e:
                response_text = (
                    f"I encountered an error while processing your request: `{e}`\n\n"
                    f"Please try again or contact us directly at **{config.COMPANY_PHONE}**."
                )
                citations = []

        st.markdown(response_text)

        # Show citations if any
        if citations:
            with st.expander(f"📚 Sources ({len(citations)} citation(s))", expanded=True):
                for cite in citations:
                    st.markdown(
                        f'<div class="citation-card">'
                        f'<strong>📄 {cite["source"]}</strong> — Page {cite["page"]}'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

    # Save to history
    ai_idx = len(st.session_state.messages)
    st.session_state.messages.append({"role": "assistant", "content": response_text})
    if citations:
        st.session_state.citations_map[ai_idx] = citations

    st.rerun()


# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="text-align:center; padding: 24px 0 8px 0;
            color: rgba(144,205,244,0.5); font-size: 0.78rem;">
    {config.COMPANY_NAME} Customer Support AI •
    Powered by Google Gemini + ChromaDB •
    {config.COMPANY_PHONE}
</div>
""", unsafe_allow_html=True)
