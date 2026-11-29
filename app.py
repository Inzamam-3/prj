"""Internal knowledge assistant demo. Configure enterprise SSO before deployment."""

import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from rag import answer_question, ingest_documents
from telemetry import monthly_cost, record_event

load_dotenv()
st.set_page_config(page_title="AtliQ Knowledge Assistant", page_icon="🔎", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root { --ink:#17251f; --muted:#68776f; --green:#126b50; --line:#e4ebe6; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; color:var(--ink); }
.block-container { max-width:1120px; padding-top:2.1rem; }
h1,h2,h3 { font-family:'Manrope',sans-serif; letter-spacing:-.035em; }
.eyebrow { color:var(--green); font-size:.75rem; font-weight:700; letter-spacing:.12em; text-transform:uppercase; }
.hero { padding:1rem 0 1.4rem; border-bottom:1px solid var(--line); margin-bottom:1.4rem; }
.hero p { color:var(--muted); max-width:680px; }
[data-testid="stSidebar"] { border-right:1px solid var(--line); }
.stButton>button { border-radius:10px; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown('<div class="eyebrow">ATLIQ · INTERNAL</div>', unsafe_allow_html=True)
    st.title("Knowledge assistant")
    st.caption("Search company knowledge with access controls.")
    st.page_link("app.py", label="Assistant", icon="🔎")
    st.page_link("pages/about.py", label="About", icon="ℹ️")
    st.page_link("pages/contact.py", label="Contact", icon="✉️")
    st.divider()
    # Demo only: a UI selector is not authentication. Replace with Entra ID claims in production.
    role = st.selectbox("Demo access profile", ["employee", "finance", "hr", "executive"],
                        help="Demo only. Production role must come from verified Entra ID claims.")
    if st.button("Index / refresh documents", use_container_width=True):
        with st.spinner("Reading and indexing approved documents…"):
            try:
                count = ingest_documents(Path(os.getenv("DATA_DIR", "./data")))
                st.success(f"Indexed {count} document chunks.")
            except Exception as exc:
                st.error(f"Indexing failed: {exc}")
    st.divider()
    spend, tokens = monthly_cost()
    st.metric("Estimated month-to-date spend", f"${spend:.4f}")
    st.caption(f"Tracked input + output tokens: {tokens:,}")
    budget = float(os.getenv("MONTHLY_BUDGET_USD", "25"))
    if budget > 0 and spend >= budget:
        st.warning(f"Budget threshold reached (${budget:.2f}).")

st.markdown('<div class="hero"><div class="eyebrow">SECURE RETRIEVAL · GROQ · CHROMA</div>', unsafe_allow_html=True)
st.title("Ask your company knowledge")
st.markdown("<p>Answers are grounded in documents your access profile is allowed to see. If the approved sources do not contain an answer, the assistant will say so.</p></div>", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []
for item in st.session_state.messages:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])
        if item.get("sources"):
            with st.expander("Sources"):
                for source in item["sources"]:
                    st.caption(source)

question = st.chat_input("Ask about policies, reports, or company processes…")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        try:
            result = answer_question(question, role)
            st.markdown(result["answer"])
            if result["sources"]:
                with st.expander("Sources"):
                    for source in result["sources"]:
                        st.caption(source)
            st.session_state.messages.append({"role": "assistant", **result})
            record_event(role, question, result)
        except Exception as exc:
            st.error(f"The assistant could not answer: {exc}")
