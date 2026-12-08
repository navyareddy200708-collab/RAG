import streamlit as st
import os
import requests

def render(storage, vector_store):
    st.markdown("""
    <div class="page-hero">
        <div class="page-hero-eyebrow">SYSTEM CONFIGURATION</div>
        <div class="page-hero-title">Platform &amp; Engine Settings</div>
        <div class="page-hero-desc">
            Manage language model parameters, embedding providers, semantic retrieval hyperparameters, and persistent vector storage.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Fetch stored configuration values
    current_llm_key   = storage.get_setting("LLM_API_KEY", os.getenv("LLM_API_KEY", ""))
    current_llm_url   = storage.get_setting("LLM_BASE_URL", os.getenv("LLM_BASE_URL", "https://api.openai.com/v1"))
    current_llm_model = storage.get_setting("LLM_MODEL", os.getenv("LLM_MODEL", "gpt-4o-mini"))

    current_emb_key   = storage.get_setting("EMBEDDING_API_KEY", os.getenv("EMBEDDING_API_KEY", ""))
    current_emb_url   = storage.get_setting("EMBEDDING_BASE_URL", os.getenv("EMBEDDING_BASE_URL", "https://api.openai.com/v1"))
    current_emb_model = storage.get_setting("EMBEDDING_MODEL", os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"))

    top_k_val      = int(storage.get_setting("RETRIEVAL_TOP_K", "4"))
    chunk_size_val = int(storage.get_setting("CHUNK_SIZE", "600"))
    overlap_val    = int(storage.get_setting("CHUNK_OVERLAP", "100"))

    # ── SECTION A: LLM CONFIGURATION ────────────────────────
    st.markdown("""
    <div class="sakti-card-header" style="border: 1px solid var(--border-subtle); border-radius: 6px 6px 0 0; background: #F8FAFC;">
        <div class="sakti-card-title">A. Language Model Configuration (LLM)</div>
        <span class="badge badge-copper">OPENAI-COMPATIBLE</span>
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):
        c_llm1, c_llm2 = st.columns(2)
        with c_llm1:
            new_llm_key = st.text_input("LLM API Key", value=current_llm_key, type="password", help="Securely stored locally in metadata database.")
            new_llm_url = st.text_input("LLM Base URL", value=current_llm_url)
        with c_llm2:
            new_llm_model = st.text_input("LLM Model Identifier", value=current_llm_model)
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            if st.button("Test LLM Connection", use_container_width=True):
                if not new_llm_key:
                    st.warning("Please provide an API Key to test connection.")
                else:
                    with st.spinner("Pinging LLM endpoint…"):
                        try:
                            headers = {"Authorization": f"Bearer {new_llm_key}", "Content-Type": "application/json"}
                            payload = {"model": new_llm_model, "messages": [{"role": "user", "content": "ping"}], "max_tokens": 5}
                            resp = requests.post(f"{new_llm_url.rstrip('/')}/chat/completions", headers=headers, json=payload, timeout=8)
                            if resp.status_code == 200:
                                st.success("Connection Successful: LLM endpoint responded with HTTP 200.")
                            else:
                                st.error(f"Endpoint Error: HTTP {resp.status_code} - {resp.text[:140]}")
                        except Exception as e:
                            st.error(f"Connection Failed: {str(e)}")

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # ── SECTION B: EMBEDDING CONFIGURATION ───────────────────
    st.markdown("""
    <div class="sakti-card-header" style="border: 1px solid var(--border-subtle); border-radius: 6px 6px 0 0; background: #F8FAFC;">
        <div class="sakti-card-title">B. Embedding Engine Configuration</div>
        <span class="badge badge-blue">SEMANTIC VECTORS</span>
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):
        c_emb1, c_emb2 = st.columns(2)
        with c_emb1:
            new_emb_key = st.text_input("Embedding API Key (Optional)", value=current_emb_key, type="password")
            new_emb_url = st.text_input("Embedding Base URL", value=current_emb_url)
        with c_emb2:
            new_emb_model = st.text_input("Embedding Model Identifier", value=current_emb_model)
            status_text = "Dense API Embeddings Active" if (current_emb_key and vector_store.used_api) else "Deterministic TF-IDF Vector Space Active (Offline)"
            stat_badge = "badge-green" if (current_emb_key and vector_store.used_api) else "badge-navy"
            st.markdown(f"<div style='margin-top: 32px;'><span class='badge {stat_badge}'>{status_text}</span></div>", unsafe_allow_html=True)

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # ── SECTION C: RETRIEVAL HYPERPARAMETERS ─────────────────
    st.markdown("""
    <div class="sakti-card-header" style="border: 1px solid var(--border-subtle); border-radius: 6px 6px 0 0; background: #F8FAFC;">
        <div class="sakti-card-title">C. Retrieval &amp; Ingestion Hyperparameters</div>
        <span class="badge badge-amber">TUNING</span>
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):
        c_r1, c_r2, c_r3 = st.columns(3)
        with c_r1:
            new_top_k = st.number_input("Retrieved Context Chunks (Top-K)", min_value=1, max_value=10, value=top_k_val)
        with c_r2:
            new_chunk_size = st.number_input("Chunk Window Size (Chars)", min_value=200, max_value=2000, value=chunk_size_val, step=50)
        with c_r3:
            new_overlap = st.number_input("Chunk Overlap (Chars)", min_value=20, max_value=400, value=overlap_val, step=10)

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # ── SECTION D: KNOWLEDGE BASE MAINTENANCE ────────────────
    st.markdown("""
    <div class="sakti-card-header" style="border: 1px solid var(--border-subtle); border-radius: 6px 6px 0 0; background: #F8FAFC;">
        <div class="sakti-card-title">D. Knowledge Base &amp; Storage Maintenance</div>
        <span class="badge badge-navy">TELEMETRY</span>
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):
        stats = storage.get_stats()
        k1, k2, k3, k4 = st.columns(4)
        with k1: st.metric("Total Documents", stats["total_docs"])
        with k2: st.metric("Parsed Pages", stats["total_pages"])
        with k3: st.metric("Vector Chunks", len(vector_store.chunks))
        with k4: st.metric("Category Folders", stats["total_folders"])

        st.markdown("<hr style='margin: 14px 0; border: none; border-top: 1px solid var(--border-subtle);'>", unsafe_allow_html=True)

        if st.button("Purge Vector Index and Rebuild", type="secondary"):
            vector_store.clear()
            st.success("Vector store index cleared successfully.")
            st.rerun()

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # ── ACTIONS ──────────────────────────────────────────────
    c_s1, c_s2, _ = st.columns([1.5, 1.8, 3.5])
    with c_s1:
        if st.button("Save Settings", type="primary", use_container_width=True):
            storage.set_setting("LLM_API_KEY", new_llm_key)
            storage.set_setting("LLM_BASE_URL", new_llm_url)
            storage.set_setting("LLM_MODEL", new_llm_model)
            storage.set_setting("EMBEDDING_API_KEY", new_emb_key)
            storage.set_setting("EMBEDDING_BASE_URL", new_emb_url)
            storage.set_setting("EMBEDDING_MODEL", new_emb_model)
            storage.set_setting("RETRIEVAL_TOP_K", str(new_top_k))
            storage.set_setting("CHUNK_SIZE", str(new_chunk_size))
            storage.set_setting("CHUNK_OVERLAP", str(new_overlap))
            st.success("Configuration successfully persisted.")
            st.rerun()

    with c_s2:
        if st.button("Reset to System Defaults", use_container_width=True):
            storage.set_setting("LLM_BASE_URL", "https://api.openai.com/v1")
            storage.set_setting("LLM_MODEL", "gpt-4o-mini")
            storage.set_setting("RETRIEVAL_TOP_K", "4")
            storage.set_setting("CHUNK_SIZE", "600")
            storage.set_setting("CHUNK_OVERLAP", "100")
            st.success("Settings restored to defaults.")
            st.rerun()
