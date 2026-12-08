import streamlit as st
import os
from config import BASE_DIR
from database.storage import MetadataStorage
from core.vector_store import PersistentVectorStore
from core.embedding_engine import EmbeddingEngine
from core.rag_engine import RAGEngine
from core.agent_workflows import AgentWorkflows

# ── PAGE CONFIGURATION ──────────────────────────────────────
st.set_page_config(
    page_title="IP-SAKTI Sahayak | Regulatory Intelligence System",
    page_icon="IP",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── LOAD STYLESHEET ─────────────────────────────────────────
def load_css():
    css_file = BASE_DIR / "assets" / "styles.css"
    if css_file.exists():
        with open(css_file, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# ── PERSISTENT SINGLETONS ───────────────────────────────────
@st.cache_resource
def get_storage():
    return MetadataStorage()

@st.cache_resource
def get_vector_store():
    return PersistentVectorStore()

storage      = get_storage()
vector_store = get_vector_store()

# ── DYNAMIC ENGINE SETTINGS ─────────────────────────────────
llm_api_key  = storage.get_setting("LLM_API_KEY",       os.getenv("LLM_API_KEY", ""))
llm_base_url = storage.get_setting("LLM_BASE_URL",      os.getenv("LLM_BASE_URL", "https://api.openai.com/v1"))
llm_model    = storage.get_setting("LLM_MODEL",         os.getenv("LLM_MODEL", "gpt-4o-mini"))

emb_api_key  = storage.get_setting("EMBEDDING_API_KEY", os.getenv("EMBEDDING_API_KEY", ""))
emb_base_url = storage.get_setting("EMBEDDING_BASE_URL",os.getenv("EMBEDDING_BASE_URL", "https://api.openai.com/v1"))
emb_model    = storage.get_setting("EMBEDDING_MODEL",   os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"))

embedding_engine = EmbeddingEngine(api_key=emb_api_key, base_url=emb_base_url, model=emb_model)
rag_engine       = RAGEngine(vector_store=vector_store, embedding_engine=embedding_engine,
                              api_key=llm_api_key, base_url=llm_base_url, model=llm_model)
agent_workflows  = AgentWorkflows(rag_engine=rag_engine)

# ── SESSION STATE INITIALIZATION ────────────────────────────
if "active_page" not in st.session_state:
    st.session_state["active_page"] = "Overview"

if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []

# ── TOP BRAND HEADER WITH TELEMETRY ─────────────────────────
docs_count   = len(storage.get_all_documents())
chunks_count = len(vector_store.chunks)
mode_tag     = "API DENSE" if (emb_api_key and vector_store.used_api) else "OFFLINE TF-IDF"

st.markdown(f"""
<div class="sakti-topbar">
    <div class="sakti-brand">
        <div class="sakti-logo">IP</div>
        <div class="sakti-brand-text">
            <span class="sakti-brand-name">IP-SAKTI Sahayak</span>
            <span class="sakti-brand-tag">Regulatory &amp; Statutory Intelligence System</span>
        </div>
    </div>
    <div class="sakti-status-bar">
        <div class="status-chip">CORPUS: {docs_count} DOCS / {chunks_count} CHUNKS</div>
        <div class="status-chip online">
            <span class="pulse-dot"></span>
            SYS: {mode_tag}
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── PROMINENT, HIGH-VISIBILITY NAVIGATION BAR ───────────────
NAV_ITEMS = [
    ("Overview", "Overview"),
    ("Library", "Knowledge Library"),
    ("Upload", "Document Upload"),
    ("Research", "AI Research Assistant"),
    ("Analysis", "Document Analysis"),
    ("Compare", "Document Comparison"),
    ("Workflows", "Agent Workflows"),
    ("Settings", "Settings"),
]

with st.container(border=True):
    nav_cols = st.columns(len(NAV_ITEMS))
    for idx, (label, target) in enumerate(NAV_ITEMS):
        with nav_cols[idx]:
            is_active = (st.session_state["active_page"] == target)
            btn_type = "primary" if is_active else "secondary"
            if st.button(label, key=f"top_nav_{idx}", use_container_width=True, type=btn_type):
                st.session_state["active_page"] = target
                st.rerun()

def navigate_to(page_name: str):
    st.session_state["active_page"] = page_name
    st.rerun()

st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

# ── PAGE ROUTING ────────────────────────────────────────────
current_page = st.session_state["active_page"]

if current_page == "Overview":
    from pages_ui import overview_view
    overview_view.render(storage, on_navigate=navigate_to)

elif current_page == "Knowledge Library":
    from pages_ui import library_view
    library_view.render(storage, vector_store, on_navigate=navigate_to)

elif current_page == "Document Upload":
    from pages_ui import upload_view
    upload_view.render(storage, vector_store, embedding_engine, on_navigate=navigate_to)

elif current_page == "AI Research Assistant":
    from pages_ui import assistant_view
    assistant_view.render(storage, rag_engine, on_navigate=navigate_to)

elif current_page == "Document Analysis":
    from pages_ui import analysis_view
    analysis_view.render(storage, agent_workflows, on_navigate=navigate_to)

elif current_page == "Document Comparison":
    from pages_ui import comparison_view
    comparison_view.render(storage, agent_workflows, on_navigate=navigate_to)

elif current_page == "Agent Workflows":
    from pages_ui import agentic_view
    agentic_view.render(storage, agent_workflows)

elif current_page == "Settings":
    from pages_ui import settings_view
    settings_view.render(storage, vector_store)
